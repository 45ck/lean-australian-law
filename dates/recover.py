"""Recover explicitly labelled events. Keep the upstream null and the collection day separate."""
import argparse
from collections import Counter
from datetime import date, datetime
from hashlib import sha256
import json
from pathlib import Path
import re
from zoneinfo import ZoneInfo

BASE = Path(__file__).resolve().parent
ROOT = BASE.parent
MONTHS = "January February March April May June July August September October November December".split()
DAY = r"([0-9]{1,2}) (" + "|".join(MONTHS) + r") ([0-9]{4})"
MARK = re.compile(r"(Assented to|Published LW|Published (?:in )?Gazette No\.? [0-9]+ of) " + DAY)
PARENT = "Published in Schedule 3 to the Road Transport (Statutory Rules) Act 2013 No 20, page 29"
CLASS = {"Assented to": "assent", "Published LW": "legislation_website_publication"}
REG = "sl-2013-0367"
DEEMED = "deemed_publication_for_subordinate_legislation_act_s10"
HOST = "https://legislation.nsw.gov.au/"


def check(x, why):
    if not x:
        raise ValueError(why)


def encode(x):
    return json.dumps(x, indent=2, sort_keys=True) + "\n"


def extract(instrument, text):
    hits = list(MARK.finditer(text))
    if instrument == REG:
        check(PARENT in text and not hits, "unverified publication chain")
        return DEEMED, "2013-07-01", text.index(PARENT), len(PARENT)
    check(hits, "no explicit date")
    values = {(CLASS.get(m[1], "gazette_publication"),
               date(int(m[4]), MONTHS.index(m[3])+1, int(m[2])).isoformat()) for m in hits}
    check(len(values) == 1, "competing date labels")
    kind, stamp = values.pop()
    check((kind == "assent") == instrument.startswith("act-"), "wrong event class")
    m = hits[0]
    return kind, stamp, m.start(), len(m[0])


def recover(row):
    name = row["version_id"]
    match = re.fullmatch(r"nsw_legislation:(\d{4}-\d{2}-\d{2})/((?:act|sl|epi)-\d{4}-\d+)", name)
    check(match and row["date"] is None and row["mime"] == "application/pdf", "wrong cohort")
    observed = datetime.fromisoformat(row["when_scraped"])
    check(observed.utcoffset() is not None, "missing offset")
    locator, key = match.groups()
    check(row["source"] == "nsw_legislation" and row["jurisdiction"] == "new_south_wales"
          and row["url"] == HOST + "view/whole/html/inforce/" + locator + "/" + key, "wrong source")
    check(observed.astimezone(ZoneInfo("Australia/Sydney")).date().isoformat() == locator,
          "collector date differs from locator")
    body = row["text"]
    kind, stamp, start, length = extract(key, body)
    check(stamp <= locator and stamp[:4] == key.split("-")[1], "unexpected year or order")
    return key, {"event": kind, "day": stamp, "locator": locator, "upstream_date": None,
                 "start": start, "length": length, "text_sha256": sha256(body.encode()).hexdigest()}


def rebuild(src):
    import duckdb
    snapshot = json.loads((ROOT / "inventory/texts.json").read_bytes())
    check(sha256(src.read_bytes()).hexdigest() == snapshot["parquet_sha256"], "changed source")
    with duckdb.connect(config={"threads": 1}) as db:
        cur = db.execute("""SELECT * FROM read_parquet(?) WHERE mime='application/pdf'
                            AND date IS NULL AND version_id NOT LIKE '%:asmade/%'""", [str(src)])
        columns = [c[0] for c in cur.description]
        items = [recover(dict(zip(columns, x))) for x in iter(cur.fetchone, None)]
    records = dict(items)
    check(len(records) == len(items) == snapshot["pdf_date_unknown_with_dated_locator"], "coverage drift")
    return records


def verify(records, official):
    ids = set((ROOT / "inventory/extra.txt").read_text().splitlines())
    check(len(records) == 70 and set(official) == set(records), "unknown or missing instrument")
    for key, rec in records.items():
        check(rec["upstream_date"] is None and f"{rec['locator']}/{key}" in ids, "mislabelled input")
        check(rec["event"] in {*CLASS.values(), "gazette_publication", DEEMED}, "unsupported event")
        check((rec["event"] == DEEMED) == (key == REG), "deeming applied out of scope")
        check(date.fromisoformat(rec["day"]) < date.fromisoformat(rec["locator"]), "collection leakage")
        if key in official:
            evidence = official[key]
            check(evidence["day"] == rec["day"] and evidence["event"] == rec["event"],
                  "official comparison mismatch")
            check(evidence["url"].startswith((HOST, "https://www.parliament.nsw.gov.au/",
                                               "https://publications.water.nsw.gov.au/",
                                               "https://gazette.nsw.gov.au/")), "wrong authority")
    return {"events": dict(Counter(x["event"] for x in records.values())),
            "official_comparisons": len(official), "unassigned_version_dates": len(records)}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--parquet", type=Path)
    args = p.parse_args()
    raw = (BASE / "events.json").read_text()
    if args.parquet:
        check(encode(rebuild(args.parquet)) == raw, "event replay changed")
    print(encode(verify(json.loads(raw), json.loads((BASE / "official.json").read_bytes()))), end="")
