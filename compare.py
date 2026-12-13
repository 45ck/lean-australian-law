"""Compare Commonwealth reference candidates without publishing row text."""
import argparse
from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parent
LOCK = ROOT / "sources.lock.json"


def sha(path):
    return sha256(path.read_bytes()).hexdigest()


def check_inputs(root=ROOT):
    lock = json.loads((root / LOCK.name).read_bytes())
    for name, item in lock.items():
        directory = root / "upstream" / name
        head = subprocess.check_output(["git", "-C", directory, "rev-parse", "HEAD"], text=True).strip()
        if head != item["revision"]:
            raise ValueError(f"revision mismatch for {name}")
        for path, digest in item["inputs"].items():
            if sha(directory / path) != digest:
                raise ValueError(f"input drift for {name}/{path}")
    for path, digest in lock["australia-lean"]["vendored"].items():
        remote = "LICENSE" if path == "AuLaw/LICENSE" else path
        if sha(root / path) != digest or sha(root / "upstream/australia-lean" / remote) != digest:
            raise ValueError(f"vendored file mismatch for {path}")
    return lock


def rows(path, id_field):
    seen = set()
    with path.open(encoding="utf-8") as f:
        for line in f:
            row = json.loads(line)
            key = row[id_field]
            if not key or key in seen:
                raise ValueError(f"missing or repeated ID in {path.name}")
            seen.add(key)
            yield row


def aus_location(sid, path):
    if not sid or not sid.startswith("C") or not path:
        return None
    match = re.fullmatch(r"/s/([^/]+)(/.*)?", path)
    if not match:
        return None
    return sid, match[1], (match[2] or "").strip("/")


def au_location(path):
    match = re.fullmatch(r"/au/act/(C[^/]+)/([^/]+)(/.*)?", path or "")
    if not match or match[2].lower().startswith("sch"):
        return None
    return match[1], match[2], (match[3] or "").strip("/")


def pair(row, left):
    if left:
        return tuple(aus_location(row[role + "_series_id"], row[role + "_path"])
                     for role in ("source", "target"))
    return au_location(row["provision_id"]), au_location(row["target_id"])


def narrow(loc, left):
    """Compare unambiguous numbered paths. Keep definitions and other forms out."""
    sid, section, tail = loc
    parts = tail.split("/") if tail else []
    if left:
        if len(parts) % 2 or any(x not in {"ss", "p", "sp"} for x in parts[::2]):
            return None
        parts = parts[1::2]
    if not all(re.fullmatch("[a-zA-Z0-9]+", p) for p in parts):
        return None
    return sid, section, tuple(parts)


def group(records, left):
    buckets = defaultdict(list)
    exclusions = Counter()
    total = 0
    for r in records:
        total += 1
        if r["family"] != ("cross_reference" if left else "reference"):
            exclusions["other_family"] += 1
        elif r["basis"] != "proved":
            exclusions["other_basis"] += 1
        elif left and r["context"] != "operative":
            exclusions["other_context"] += 1
        else:
            src, dst = pair(r, left)
            if src is None or dst is None:
                exclusions["outside_act_section_pair"] += 1
                continue
            if not left and r["title_id"] != src[0]:
                raise ValueError("inconsistent source ID")
            buckets[src[:2] + dst[:2]].append(r)
    return buckets, {"input_rows": total, "excluded": dict(exclusions),
                     "selected_rows": sum(map(len, buckets.values())), "distinct_pairs": len(buckets)}


def classify(a, b):
    if len(a) != 1 or len(b) != 1:
        return "multiple_rows"
    one, two = [tuple(narrow(loc, side) for loc in pair(rec, side))
                for rec, side in [(a[0], True), (b[0], False)]]
    if None in one + two:
        return "path_unparsed"
    return "same_designators" if one == two else "different_designators"


def compare():
    data = check_inputs()
    up = ROOT / "upstream"
    a, sa = group(rows(up / "lean-aus-law/results/proved.jsonl", "fault_id"), True)
    b, sb = group(rows(up / "australia-lean/results/by-family/reference.jsonl", "id"), False)
    common = sorted(a.keys() & b.keys())
    groups = Counter(classify(a[k], b[k]) for k in common)
    stats = {"revisions": {k: v["revision"] for k, v in data.items()},
             "lean-aus-law": sa, "australia-lean": sb,
             "shared_section_pairs": len(common), "classes": dict(groups),
             "one_to_one": len(common) - groups["multiple_rows"],
             "left_only_pairs": len(a) - len(common), "right_only_pairs": len(b) - len(common)}
    return stats, [(k, classify(a[k], b[k]), a[k], b[k]) for k in common]


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--check", action="store_true")
    args = cli.parse_args()
    payload = json.dumps(compare()[0], indent=2, sort_keys=True) + "\n"
    if args.check and payload != (ROOT / "evidence/comparison.json").read_text():
        raise SystemExit("comparison changed")
    print(payload, end="")
