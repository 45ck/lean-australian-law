"""Rebuild standalone Lean modules, inspect editions and round-trip a complete archive."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess

from whole.pack import HERE, require

ROOT = HERE.parent


def index(folder):
    report = json.loads((HERE / "books.json").read_bytes())
    data = (folder / "index.json").read_bytes()
    require(sha256(data).hexdigest() == report["index_sha256"], "index integrity")
    return json.loads(data)


def read_entry(f, row):
    f.seek(row["offset"])
    header = "{jurisdiction} {kind} {id} {size}\n".format(**row).encode("ascii")
    require(f.readline(4096) == header, "frame identity or size")
    raw = f.read(row["size"])
    require(sha256(raw).hexdigest() == row["sha256"], "edition digest")
    return raw.decode("utf8")


def replay(path, report, kernel=False):
    # Never trust a zero exit status without the complete expected output and receipt.
    expected = "verified {} {} {}".format(
        *(report["totals"][j]["P"] + report["totals"][j]["S"] for j in "CN"),
        sum(report["totals"][j]["bytes"] for j in "CN"))
    require(path.stat().st_size == report["archive_bytes"], "archive length")
    cmd = ["lake", "env", "lean", "--run", "Books.lean"]
    if kernel:
        cmd.append("--kernel")
    cmd.append(str(path.resolve()))
    with subprocess.Popen(cmd, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.PIPE) as p:
        h = sha256()
        count = 0
        for chunk in iter(lambda: p.stdout.read(2**20), b""):
            h.update(chunk)
            count += len(chunk)
        log = p.stderr.read().decode("utf8")
        require(p.wait() == 0 and expected in log.splitlines(), "Lean reader failed: " + log[:512])
    require(count == report["archive_bytes"] and h.hexdigest() == report["framed_sha256"],
            "round trip altered archive")
    if kernel:
        stamp = f"kernel {report['versions']} wrong-type-rejected"
        require(stamp in log.splitlines(), "missing kernel confirmation")
        print(stamp)
    print(expected, count, h.hexdigest())


def literal(text):
    # Protect the delimiter, literal backslashes and every C0 control code.
    s = json.dumps(text, ensure_ascii=False)
    if "\\u00" not in s and "\\b" not in s and "\\f" not in s:
        return s
    def convert(m):
        value = m[0]
        if value == "\\\\":
            return value
        return "\\x" + ({"\\b":"08", "\\f":"0c"}.get(value, value[-2:]))
    return re.sub(r'\\\\|\\u00[01][0-9a-f]|\\[bf]', convert, s)


def definition(row, text):
    j = {"C":"cth", "N":"nsw"}[row["jurisdiction"]]
    k = {"P":"primary", "S":"secondary"}[row["kind"]]
    return (f"def d{row['offset']} : Document := ⟨⟨.{j}, .{k}, {literal(row['id'])}⟩, "
            f"{literal(text)}⟩\n")


def emit(folder, rows, destination, budget=4000000):
    # Files contain source texts and stay in the caller's local data directory.
    destination.mkdir(parents=True, exist_ok=True)
    modules, lines, members, size = [], [], [], 0

    def flush():
        if not lines:
            return
        name = f"V{len(modules):05}"
        content = "import LexAustralis.Library\nopen LexAustralis.Library\nnamespace LocalLaw\n"
        content += "".join(lines) + "end LocalLaw\n"
        body = content.encode("utf8")
        (destination / (name+".lean")).write_bytes(body)
        modules.append([name, sha256(body).hexdigest(), list(members)])
        lines.clear()
        members.clear()

    with (folder / "books.dat").open("rb") as f:
        for row in rows:
            if size and size + row["size"] > budget:
                flush()
                size = 0
            lines.append(definition(row, read_entry(f, row)))
            members.append([row["id"], "LocalLaw.d" + str(row["offset"])])
            size += row["size"]
        flush()
    manifest = json.dumps(modules, separators=(",", ":")).encode()
    (destination / "modules.json").write_bytes(manifest)
    return {"modules":len(modules), "definitions":sum(len(m[2]) for m in modules),
            "manifest_sha256":sha256(manifest).hexdigest()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--find", help="case-insensitive title or version fragment")
    action.add_argument("--emit", type=Path, help="destination for Lean source modules")
    action.add_argument("--replay", action="store_true")
    action.add_argument("--kernel", action="store_true")
    parser.add_argument("--id", action="append", help="exact edition ID to emit, repeatable")
    opts = parser.parse_args()
    rows = index(opts.folder)
    if opts.id:
        require(opts.emit, "--id requires --emit")
        rows = [r for r in rows if r["id"] in opts.id]
        require(len(rows) == len(opts.id), "unknown or duplicate edition")
    if opts.find:
        for r in rows:
            if opts.find.casefold() in (r["title"]+" "+r["id"]).casefold():
                print(r["id"], r["title"], "LocalLaw.d" + str(r["offset"]))
    elif opts.emit:
        print(json.dumps(emit(opts.folder, rows, opts.emit), indent=2, sort_keys=True))
    elif opts.replay or opts.kernel:
        replay(opts.folder / "books.dat", json.loads((HERE / "books.json").read_bytes()), opts.kernel)
    else:
        parser.error("empty search")


if __name__ == "__main__":
    main()
