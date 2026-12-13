"""Pack pinned legislation only into framed, random-access text. Never fetch judgments."""
import argparse
from collections import Counter
from hashlib import sha256, file_digest
import json
from pathlib import Path
import re
import subprocess

HERE = Path(__file__).resolve().parent
SOURCES = json.loads((HERE / "inputs.json").read_bytes())


def require(check, reason):
    if not check:
        raise ValueError(reason)


def file_hash(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def check_input(path, item):
    require(path.stat().st_size == item["bytes"] and file_hash(path) == item["sha256"],
            f"untrusted input {path.name}")


def fetch(folder):
    for item in SOURCES:
        dest = folder / (item["name"] + ".parquet")
        if not dest.exists():
            tmp = dest.with_suffix(".part")
            subprocess.run(["curl", "-fsSL", "--retry", "2", "--max-filesize", str(item["bytes"]),
                            "--proto", "=https", item["url"], "-o", str(tmp)], check=True)
            check_input(tmp, item)
            tmp.rename(dest)
        check_input(dest, item)


def encode(row, expected, seen):
    key, territory, source, kind, citation, body = row
    j = "N" if expected == "nsw" else "C"
    expected_source = "nsw_legislation" if j == "N" else "federal_register_of_legislation"
    require(source == expected_source and key.startswith(source + ":"), "source mismatch")
    require(territory == ("new_south_wales" if j == "N" else "commonwealth"), "jurisdiction")
    require(kind in ("primary_legislation", "secondary_legislation"), "unexpected type")
    require(re.fullmatch(r"[a-zA-Z0-9_:./-]+", key), f"bad key {key}")
    require(key not in seen, "duplicate version")
    require(body and body.strip(), f"empty document {key}")
    seen.add(key)
    data = body.encode("utf-8")
    kind_id = "P" if kind == "primary_legislation" else "S"
    header = f"{j} {kind_id} {key} {len(data)}\n".encode("ascii")
    return header, data, dict(id=key, title=citation, jurisdiction=j, kind=kind_id,
                              size=len(data), chars=len(body), sha256=sha256(data).hexdigest())


def pack(folder, write):
    import pyarrow.parquet as pq
    seen = set()
    groups = {}
    digest = sha256()
    position = 0
    excluded = Counter()
    ledger = []
    with (
            folder / "books.tmp").open("wb") as sink:
        for item in SOURCES:
            src = folder / (item["name"] + ".parquet")
            check_input(src, item)
            fields = ["version_id", "jurisdiction", "source", "type", "citation", "text"]
            def stream():
                with pq.ParquetFile(src, pre_buffer=False) as reader:
                    for batch in reader.iter_batches(batch_size=16, columns=fields, use_threads=False):
                        for i in range(batch.num_rows):
                            yield tuple(batch.column(name)[i].as_py() for name in fields)
            for row in stream():
                if row[1] == "norfolk_island" and item["name"] != "nsw":
                    excluded[row[1]] += 1
                    continue
                header, data, meta = encode(row, item["name"], seen)
                ledger.append(dict(offset=position, **meta))
                group = groups.setdefault(meta["jurisdiction"], Counter())
                group[meta["kind"]] += 1
                group["characters"] += meta["chars"]
                group["bytes"] += len(data)
                for part in (header, data):
                    digest.update(part)
                    sink.write(part)
                    position += len(part)
            print(src.name, len(seen), "cumulative documents", flush=True)
    inventory = {("nsw_legislation:" + line) for name in ("versions.txt", "extra.txt")
                 for line in (HERE.parent / "inventory" / name).read_text().splitlines()}
    require({i for i in seen if i.startswith("nsw_legislation:")} == inventory, "NSW mismatch")
    manifest = json.dumps(ledger, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode()
    summary = {"excluded": excluded, "totals": groups, "versions": len(seen), "archive_bytes": position,
               "framed_sha256": digest.hexdigest(), "index_sha256": sha256(manifest).hexdigest()}
    output = json.dumps(summary, sort_keys=True, indent=2) + "\n"
    expected = HERE / "books.json"
    if write:
        expected.write_text(output)
    require(output == expected.read_text(), "new corpus or changed extraction")
    (folder / "books.tmp").replace(folder / "books.dat")
    (folder / "index.json").write_bytes(manifest)
    print(output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--fetch", action="store_true")
    parser.add_argument("--record", action="store_true")
    a = parser.parse_args()
    a.folder.mkdir(exist_ok=True, parents=True)
    if a.fetch:
        fetch(a.folder)
    pack(a.folder, a.record)
