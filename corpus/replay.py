"""Replay the generated Commonwealth Ref.ok data, without executing upstream code."""
import argparse
from collections import Counter
from functools import lru_cache
from hashlib import sha256
import json
from pathlib import Path
import re
import sys


HERE = Path(__file__).resolve().parent
TYPES = {"Act": ("act", "act"), "Instr": ("instrument", "li"), "Const": ("constitution", "const")}
NS = r"AuLaw\.(?:Const|(?:Act|Instr)\.[A-Z0-9]+)"
STRING = r'"(?:[^"\\]|\\["\\])*"'
STATUS = r"\.(inForce|repealed|omitted|transferred|renumbered|reserved|vacant|unknown)"
SEC = re.compile(rf"noncomputable def «([^»]+)» : Sec := ⟨({STRING}), {STATUS}, \[(.*)\]⟩")
SUB = re.compile(rf"\(({STRING}), {STATUS}\)(, |$)")
LOC = rf"⟨({NS}\.«[^»]+»), ({STRING}), (none|some [0-9]+)⟩"
REF = re.compile(rf"  ⟨{LOC}, {LOC}⟩([,\]])")
END = "theorem refs_ok : refs.all Ref.ok = true := by decide +kernel"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def unquote(token):
    # gen_lean.py escapes only backslashes and double quotes.
    return json.loads(token) if "\\" in token else token[1:-1]


@lru_cache(maxsize=4096)
def subdivision(token, status):
    # Reuse common immutable entries without losing duplicate paths or their positions.
    return unquote(token), status == "inForce"


def section(line, prefix):
    match = SEC.fullmatch(line)
    require(match, "unsupported Sec declaration")
    key, unit, status, body = match.groups()
    require(unquote(unit) == prefix + key, "section ID disagrees with name")
    subs = []
    offset = 0
    while offset < len(body):
        part = SUB.match(body, offset)
        require(part and (part.end() < len(body) or not part[3]), "unsupported subdivision")
        subs.append(subdivision(part[1], part[2]))
        offset = part.end()
    return key, (status == "inForce", subs)


def read_sections(text, ns, shard):
    _, family, *title = ns.split(".")
    prefix = "/" + "/".join(["au", TYPES[family][1], *title]) + "/"
    lines = text.splitlines()
    require(lines[:6] == ["import AuLaw.Kernel.Basic", "import AuLaw.Kernel.Index", "",
                          "namespace " + ns, "open AuLaw", ""], "unsupported section header")
    i = lines.index("namespace " + shard)
    require(i > 7 and lines[i-1] == "" and lines[-1] == "end " + ns, "bad section boundary")
    names = []
    for line in lines[6:i-1]:
        name, entry = section(line, prefix)
        names.append("«" + name + "»")
        yield ns + "." + names[-1], entry
    require(lines[i+2] == "noncomputable def secs : List Sec := [" + ", ".join(names) + "]",
            "section list omits or reorders a declaration")
    require(not any(": Sec :=" in s for s in lines[i:]), "unexpected extra section")


def read_refs(text, ns, shard):
    lines = text.splitlines()
    scope = ns + ".Refs" + shard[1:]
    i = lines.index("noncomputable def refs : List Ref := [")
    require(lines[i-4:i-1] == ["namespace " + scope, "open AuLaw", ""], "bad reference header")
    require(lines[-3:] == [END, "", "end " + scope], "missing Ref.ok theorem marker")
    require(lines.count(lines[i]) == 1 and i+1 < len(lines)-3, "missing or duplicate reference list")
    for j in range(i+1, len(lines)-3):
        row = REF.fullmatch(lines[j])
        require(row and row[7] == ("]" if j == len(lines)-4 else ","), "unsupported reference")
        require(row[1].startswith(ns + ".«"), "reference source in wrong title")
        yield row.group(1, 2, 3), row.group(4, 5, 6)


def valid(index, loc, destination):
    name, path, position = loc
    if name not in index:
        return False
    live, subs = index[name]
    if destination and not live:
        return False
    if position == "none":
        return path == '""'
    i = int(position[5:])
    return (i < len(subs) and subs[i][0] == unquote(path)
            and (not destination or subs[i][1]))


def count_entry(counts, kind, entry):
    if entry[0]:
        counts[kind + "_units"] += 1
        counts[kind + "_provisions"] += 1 + len(entry[1])
    else:
        counts[kind + "_units_not_in_force"] += 1


def replay(checkout):
    digest = sha256()

    def read(path):
        raw = path.read_bytes()
        digest.update(path.relative_to(checkout).as_posix().encode() + b"\0" + sha256(raw).digest())
        return raw.decode("utf-8")

    root = checkout / "AuLaw"
    expected = json.loads(read(checkout / "results" / "summary.json"))["model"]
    read(root / "Kernel" / "Basic.lean")
    files = {}
    for family in TYPES:
        for path in (root / family).rglob("*.lean"):
            module = ".".join(path.relative_to(checkout).with_suffix("").parts)
            require(re.fullmatch(NS + r"\.(?:Index|[RS][0-9]+)", module), "unsupported module")
            files[module] = path
    for name, leaf in [("Structure", "Index"), ("Refs", "R")]:
        imports = read(root / (name + ".lean")).splitlines()
        found = {"import " + m for m in files if m.rsplit(".", 1)[1].startswith(leaf)}
        require(found and len(found) == len(imports) and found == set(imports),
                "missing, extra or duplicate module in " + name)

    counts = Counter()
    index = {}
    for module in sorted(files):
        ns, shard = module.rsplit(".", 1)
        kind = TYPES[ns.split(".")[1]][0]
        if shard == "Index":
            title = read(files[module])
            parts = [s[7:] for s in title.splitlines() if s.startswith("import ")]
            require(parts and parts == [ns + ".S" + str(i) for i in range(len(parts))]
                    and all(p in files for p in parts), "unresolved title import")
            counts[kind + "_titles"] += 1
        elif shard.startswith("S"):
            for key, entry in read_sections(read(files[module]), ns, shard):
                require(key not in index, "duplicate section")
                index[key] = entry
                count_entry(counts, kind, entry)

    invalid = Counter()
    for module in sorted(files):
        ns, shard = module.rsplit(".", 1)
        if shard.startswith("R"):
            for src, dst in read_refs(read(files[module]), ns, shard):
                counts["references"] += 1
                a, b = valid(index, src, False), valid(index, dst, True)
                invalid["invalid_sources"] += int(not a)
                invalid["invalid_destinations"] += int(not b)
                invalid["failed_references"] += int(not (a and b))

    fields = [kind + suffix for kind, _ in TYPES.values()
              for suffix in ("_titles", "_units", "_units_not_in_force", "_provisions")]
    mismatch = [key for key in fields if counts[key] != expected[key]]
    if counts["references"] != expected["references_proved"]:
        mismatch.append("references")
    return {"measurements": dict(counts), "all_units": len(index),
            "in_force_units": sum(counts[k + "_units"] for k, _ in TYPES.values()),
            "subdivisions": sum(len(entry[1]) for entry in index.values()),
            "discrepancies": dict(invalid), "summary_mismatches": mismatch,
            "input_sha256": digest.hexdigest()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("checkout", type=Path)
    args = parser.parse_args()
    try:
        result = replay(args.checkout)
        pin = json.loads((HERE / "baseline.json").read_text(encoding="utf-8"))
        result["matches_pinned_input"] = result["input_sha256"] == pin["input_sha256"]
    except (OSError, ValueError, KeyError, IndexError, TypeError) as err:
        print(f"Corpus replay rejected input ({type(err).__name__}): {err}", file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2, sort_keys=True))
    return int(bool(result["summary_mismatches"] or result["discrepancies"]["failed_references"]
                    or not result["matches_pinned_input"]))


if __name__ == "__main__":
    sys.exit(main())
