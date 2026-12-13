"""Locate possible time, amendment and savings language in every historical edition."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import re

from whole.library import index, read_entry
from whole.pack import HERE, require

WORDS = {
    "edit": "omit insert substitute renumber repeal replace",
    "transition": "transitional transitory transition savings saving grandfathering",
    "commencement": "commencement commence commences commenced",
    "retrospectivity": "retrospective retrospectively retrospectivity",
    "application": "applicability application applies",
    "expiry": "expiry expires cessation sunset sunsetting",
}
KINDS = {word:group for group, terms in WORDS.items() for word in terms.split()}
TOKEN = re.compile(rb"(?<![a-z0-9_])(?:" + b"|".join(x.encode() for x in KINDS) + rb")(?![a-z0-9_])")
RECEIPT = HERE / "locations.json"


def hits(body):
    raw = body.encode("utf8").lower()
    for m in TOKEN.finditer(raw):
        word = m[0].decode()
        yield KINDS[word], word, m.start(), m.end()


def scan(folder, selected=None):
    digest = sha256()
    counts = {j:Counter() for j in "CN"}
    docs = {j:Counter() for j in "CN"}
    rows = index(folder)
    if selected:
        rows = [r for r in rows if r["id"] == selected]
        require(len(rows) == 1, "unknown edition")
    with (folder/"books.dat").open("rb") as f:
        for n,row in enumerate(rows):
            if (n+1)%5000 == 0:
                print(n+1, "editions", flush=True)
            j = row["jurisdiction"]
            digest.update(row["id"].encode()+b"\n")
            categories = set()
            for kind,word,start,end in hits(read_entry(f, row)):
                counts[j][kind] += 1
                categories.add(kind)
                digest.update(f"{kind} {word} {start} {end}\n".encode())
                if selected:
                    print(kind, word, start, end, sep="\t")
            docs[j].update(categories)
    return dict(editions=len(rows), occurrences=counts, editions_with_hit=docs,
                span_sha256=digest.hexdigest())


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    a = p.add_mutually_exclusive_group()
    a.add_argument("--id")
    a.add_argument("--record", action="store_true")
    opts = p.parse_args()
    result = scan(opts.folder, opts.id)
    if not opts.id:
        if opts.record:
            RECEIPT.write_text(json.dumps(result, sort_keys=True, indent=2)+"\n")
        require(result == json.loads(RECEIPT.read_bytes()), "location or term drift")
        print(json.dumps(result, sort_keys=True))
