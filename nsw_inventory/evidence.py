"""Source findings for specific inventory differences. No inference of current force."""
from datetime import date
import json
from urllib.parse import urlsplit

from nsw_inventory.catalogue import HERE, ROOT, ID, checked, digest, require, Tree

KINDS = {"archive_locator", "source_identified", "related_view", "spent_note", "expiry_note",
         "conditional_effect", "scheduled_repeal", "split_commencement", "distinct_version_commencement",
         "limited_dates", "parliamentary_listing", "agency_repeal"}
HOSTS = {"legislation.nsw.gov.au", "www.parliament.nsw.gov.au", "www.olg.nsw.gov.au",
         "www.ombo.nsw.gov.au"}


def findings():
    raw = (HERE/"evidence.json").read_bytes()
    pin = json.loads((HERE/"evidence_receipt.json").read_bytes())
    require(digest(raw) == pin["evidence_sha256"], "source findings changed")
    doc = json.loads(raw)
    records = doc["records"]
    current, outside, _ = checked()
    require(records.keys() == (outside.keys()-current) | {"act-1993-031", "act-1994-092"},
            "missing difference finding")
    for key, rows in records.items():
        require(bool(ID.fullmatch(key)) and bool(rows), "invalid finding ID")
        for row in rows:
            u = urlsplit(row["url"])
            require(row["kind"] in KINDS and u.scheme == "https" and u.netloc in HOSTS,
                    "invalid finding authority")
            require(row["method"] in {"existing_archive", "indexed_primary", "opened_primary", "direct_primary"},
                    "invalid retrieval method")
            require(bool(row["finding"]), "empty finding")
            for field in ("source_day", "event_day", "other_day"):
                if field in row:
                    require(date.fromisoformat(row[field]).isoformat() == row[field], "invalid evidence date")
            if row["kind"] == "related_view":
                require(row["related_id"] in outside and row["related_id"] != key, "invalid related view")
            if row["kind"] == "archive_locator":
                prefix = "/view/html/inforce/"+row["source_day"]+"/"
                require(u.path == prefix+key, "wrong archive locator")
            if u.netloc == "legislation.nsw.gov.au":
                # Exact slug or the as-made/legacy numeric form must bind the cited ID.
                f,y,n = key.split("-")
                candidates = {key}
                if n.isdecimal():
                    candidates |= {f"{f}-{y}-{int(n)}", f"{f}-{y}-{int(n):03d}"}
                require(u.path.rsplit("/",1)[-1] in candidates, "source ID does not match finding")
    return records


def lookup(key):
    current, outside, _ = checked()
    from nsw_inventory.catalogue import classification
    require(bool(ID.fullmatch(key)), "invalid lookup ID")
    return dict(id=key, membership=classification(key in current, key in outside),
                legal_status="unassessed", external=outside.get(key), findings=findings().get(key, []),
                legislation_url="https://legislation.nsw.gov.au/view/html/inforce/current/"+key)


def replay(folder):
    pins = json.loads((HERE/"evidence_receipt.json").read_bytes())["direct_inputs"]
    source = {}
    for name, pin in pins.items():
        path = folder/name
        if name == "d2026-31" and not path.exists():
            path = ROOT/"statewide/.cache"/name
        raw = path.read_bytes()
        require(digest(raw) == pin["sha256"] and len(raw) == pin["bytes"], "direct source changed")
        source[name] = Tree(raw.decode()).root.text()
    require("Act 2021 repealed the Impounding Act 1993" in source["impounding.html"] and
            "1 November 2022" in source["impounding.html"], "missing Impounding repeal evidence")
    require("On 1 October 2023, the PID Act 1994 was repealed" in source["pid.html"],
            "missing PID repeal evidence")
    require("Surrogacy Regulation 2026" in source["d2026-31"] and
            "15 September 2026" in source["d2026-31"], "missing parliamentary listing")
    print("Three direct source responses replayed. Indexed primary extracts require source inspection.")


if __name__ == "__main__":
    import argparse
    from pathlib import Path
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--id")
    p.add_argument("--cache", type=Path)
    a = p.parse_args()
    rows = findings()
    if a.cache:
        replay(a.cache)
    if a.id:
        print(json.dumps(lookup(a.id), ensure_ascii=False, indent=2))
    else:
        for key, values in sorted(rows.items()):
            print(key, ", ".join(v["kind"] for v in values))
