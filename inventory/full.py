"""Compare NSW legislative metadata from two pinned Parquet encodings."""
import argparse
from collections import Counter
from datetime import date
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parent
PINS = [
    ("OALC-subsets/resolve/06e1a2bb95d54ab3445eefa4e6f2661dedad2fad/nsw_legislation/train-00000-of-00001.parquet", [
        (0, 14036, "2bdfc6a1d4060692fde8645c3685946915d8b373144d02464ea55a8a92d8745a"),
        (29069816, 29082286, "0c8b2b659d67303a5af5080946e1df51770d37998a387ba4105d07249d9bd810"),
        (57911939, 57915035, "64979ce5706d72851c3744eeaf4225109dfaeb7aac2ede126793749730a565e1"),
        (71987512, 71994628, "5ebb8dedc207143a11b6166fe8c5bec713d94b8cd37d8a309c6b33d82c89f8d4")]),
    ("OALC-subsets-zstd6/resolve/2ce6ce50685f056ab1ebf6bccd2b53d9d9a01db3/nsw_legislation.parquet", [
        (0, 16000, "abaf7317b63be061eaa84b4b91083d20bd7d5d3d868b7aa2a705a7984780008e"),
        (113490913, 113518523, "ffdbe93088d7a3a62e3dfb158944ade34dd0b893eff18d067c69b8c8c99ce4aa")])
]
ID = re.compile(r"(asmade|[0-9]{4}-[0-9]{2}-[0-9]{2})/(act|sl|epi)-[a-zA-Z0-9.-]+")


def need(ok, message):
    if not ok:
        raise ValueError(message)


def validate_slice(data, start, end, digest):
    need(len(data) == end-start+1 and sha256(data).hexdigest() == digest, "range digest or size mismatch")


def read(db, source, parts, path, cache):
    url = "https://huggingface.co/datasets/Emm9625/" + source
    with path.open("wb") as f:
        for start, end, digest in parts:
            if cache:
                body = (cache / digest).read_bytes()
            else:
                body = subprocess.check_output(["curl", "-fsSL", "--max-time", "90", "--max-filesize",
                                                str(end-start+1), "-r", f"{start}-{end}", url])
            validate_slice(body, start, end, digest)
            f.seek(start)
            f.write(body)
    return db.execute("select version_id, type, jurisdiction, source from read_parquet(?)",
                      [str(path)]).fetchall()


def index(rows):
    records = {}
    for version, kind, jurisdiction, source in rows:
        need((jurisdiction, source) == ("new_south_wales", "nsw_legislation"), "wrong source")
        need(version.startswith("nsw_legislation:"), "wrong namespace")
        key = version.split(":", 1)[1]
        match = ID.fullmatch(key)
        need(match, "unsupported version")
        stamp, prefix = match.groups()
        if stamp != "asmade":
            date.fromisoformat(stamp)
        need(kind == ("primary_legislation" if prefix == "act" else "secondary_legislation"),
             "type mismatch")
        need(key not in records, "duplicate identifier")
        records[key] = prefix
    return records


def compare(first, second, known):
    need(first == second, "encoding disagreement")
    need(set(known) <= set(first), "missing publisher ID")
    need(len(set(known)) == len(known), "duplicate publisher ID")
    return sorted(set(first) - set(known))


def analyse(cache=None):
    import duckdb
    raw = (ROOT / "versions.txt").read_bytes()
    need(sha256(raw).hexdigest() == "3e8a33713385ef286dfc41f41c0720496e928873c4534fc73d78d4532d99f615",
         "publisher ID list drift")
    known = raw.decode("ascii").splitlines()
    with tempfile.TemporaryDirectory() as tmp, duckdb.connect(config={"threads": 1}) as db:
        a, b = [index(read(db, src, parts, Path(tmp) / f"{i}.parquet", cache))
                for i, (src, parts) in enumerate(PINS)]
    additions = compare(a, b, known)
    counts = Counter(a.values())
    need(counts["act"] == 1418 and counts["sl"] + counts["epi"] == 798, "publisher count mismatch")
    ids = "".join(k + "\n" for k in additions).encode("ascii")
    report = {"viewer_ids_matched": len(known), "mirror_version_ids": len(a),
              "mirror_identifier_prefixes": counts, "additional_ids": len(additions),
              "additional_prefixes": Counter(a[k] for k in additions),
              "mirror_distinct_instruments": len({k.split("/")[1] for k in a}),
              "mirror_disagreements": 0, "additional_id_sha256": sha256(ids).hexdigest(),
              "pinned_bytes": sum(end-start+1 for _, parts in PINS for start, end, _ in parts)}
    return ids, report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, help="offline folder of byte ranges named by digest")
    extra, result = analyse(parser.parse_args().cache)
    need(extra == (ROOT / "extra.txt").read_bytes(), "extra identifiers changed")
    need(result == json.loads((ROOT / "full.json").read_bytes()), "aggregate evidence changed")
    print(json.dumps(result, indent=2, sort_keys=True))
