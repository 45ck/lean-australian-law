"""Compare saved NSW in-force tables against this research snapshot."""
from argparse import ArgumentParser
from hashlib import sha256
from html.parser import HTMLParser
import json
import re
from urllib.parse import urlsplit
from pathlib import Path

from reconcile import STEM, groups, history, require, offline

TABLES = {"pubactsif": "act", "pvtactsif": "act", "siif": "sl", "epiif": "epi"}


class Anchors(HTMLParser):
    def __init__(self, family):
        super().__init__()
        self.family = family
        self.ids = set()
        self.links = 0

    def handle_starttag(self, tag, attrs):
        if tag != "a":
            return
        link = urlsplit(dict(attrs).get("href") or "")
        if not re.match(r"/view/(?:html|pdf)/", link.path):
            return
        require(link.netloc in ("", "legislation.nsw.gov.au", "www.legislation.nsw.gov.au"),
                "foreign instrument link")
        stem = link.path.rstrip("/").split("/")[-1]
        require(STEM.fullmatch(stem) and stem.startswith(self.family + "-"), "unexpected identifier")
        self.ids.add(stem)
        self.links += 1


def parse(raw, family):
    reader = Anchors(family)
    reader.feed(raw.decode("utf-8"))
    reader.close()
    require(reader.ids, "missing instrument links")
    return reader.ids, dict(count=len(reader.ids), links=reader.links,
                            sha256=sha256(raw).hexdigest())


def compare_tables(directory):
    digests, candidates = {}, set()
    for table, family in TABLES.items():
        ids, digests[table] = parse((directory / (table + ".html")).read_bytes(), family)
        require(not ids.intersection(candidates), "cross-table overlap needs investigation")
        candidates.update(ids)
    current, _, _ = offline()
    return dict(tables=digests, counts=groups(candidates), table_only=sorted(candidates-current),
                twin_only=sorted(current-candidates), common=len(current & candidates),
                absent_from_historical=sorted(candidates-history()), legal_status="unassessed")


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    print(json.dumps(compare_tables(parser.parse_args().directory), indent=2, sort_keys=True))
