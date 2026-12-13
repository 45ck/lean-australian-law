"""Read only the NSW legislation rows exposed in the OALC partial viewer."""
import argparse
from collections import Counter
from datetime import date, datetime
from hashlib import sha256
import json
from pathlib import Path
import re
import sys
from urllib.request import urlopen

HERE = Path(__file__).resolve().parent
REV = "ef45e3fec41a960919a31149eee6dab9aa39f725"
URL = ("https://datasets-server.huggingface.co/filter?dataset=isaacus%2Fopen-australian-legal-corpus"
       "&config=corpus&split=corpus&where=%22source%22%3D%27nsw_legislation%27")
TOTAL = 1855
CATEGORIES = {"act": "primary_legislation", "sl": "secondary_legislation", "epi": "secondary_legislation"}
LABELS = re.compile(r"\n[ \t]*(Part|Division|Schedule|Chapter)[ \t]+[0-9]+[A-Z]*\b")


def need(ok, problem):
    if not ok:
        raise ValueError(problem)


def validate(row):
    need(row["source"] == "nsw_legislation" and row["jurisdiction"] == "new_south_wales",
         "unexpected source or jurisdiction")
    match = re.fullmatch(r"nsw_legislation:(asmade|[0-9]{4}-[0-9]{2}-[0-9]{2})/((act|sl|epi)-[a-zA-Z0-9.-]+)",
                         row["version_id"])
    need(match, "unknown version format")
    version, instrument, code = match.groups()
    need(row["type"] == CATEGORIES[code], "instrument type mismatch")
    expected = "https://legislation.nsw.gov.au/view/whole/html/inforce/" + version + "/" + instrument
    need(row["url"] == expected, "version URL mismatch")
    observed = datetime.fromisoformat(row["when_scraped"])
    need(observed.tzinfo is not None, "missing observation timezone")
    if version == "asmade":
        need(row["date"] is None, "unexpected as-made date")
    else:
        need(row["date"] in (version, version + " 00:00:00"), "date mismatch")
        date.fromisoformat(version)
    need(row["citation"].endswith(" (NSW)"), "jurisdiction label mismatch")
    need(row["mime"] in ("text/html", "application/pdf"), "unknown source format")
    need(isinstance(row["text"], str) and row["text"].strip(), "empty text")
    return version, instrument, code, observed.date()


def page_rows(page, n):
    need(page["partial"] is True and page["num_rows_total"] == TOTAL, "viewer universe changed")
    need(len(page["rows"]) == min(100, TOTAL-n), "incomplete page")
    for record in page["rows"]:
        need(record["truncated_cells"] == [], "truncated field")
        yield record["row_idx"], record["row"]


def read_page(path, n, fetch):
    if fetch and not path.exists():
        url = URL + f"&offset={n}&length=100"
        with urlopen(url, timeout=120) as res:
            need(res.headers.get("X-Revision") == REV, "source revision changed")
            raw = res.read()
        list(page_rows(json.loads(raw), n))
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(raw)
    return path.read_bytes()


def run(cache, fetch=False):
    previous = -1
    versions, instruments = set(), set()
    years, types, modes, formats, labels = Counter(), Counter(), Counter(), Counter(), Counter()
    observation_dates = set()
    with_label = future = 0
    body = sha256()
    for n in range(0, TOTAL, 100):
        raw = read_page(cache / f"{n:04d}.json", n, fetch)
        body.update(sha256(raw).digest())
        for i, row in page_rows(json.loads(raw), n):
            need(i > previous, "repeated or unordered source row")
            previous = i
            version, instrument, code, observed = validate(row)
            need(row["version_id"] not in versions, "duplicate version")
            versions.add(row["version_id"])
            instruments.add(instrument)
            observation_dates.add(observed.isoformat())
            types[code] += 1
            formats[row["mime"]] += 1
            modes["as_made" if version == "asmade" else "dated"] += 1
            if version != "asmade":
                years[version[:4]] += 1
                future += int(date.fromisoformat(version) > observed)
            found = LABELS.findall("\n" + row["text"])
            with_label += int(bool(found))
            labels.update(found)
    return {"revision": REV, "partial_viewer": True, "viewer_rows": TOTAL, "rows_checked": len(versions),
            "distinct_instruments": len(instruments), "formats": formats, "version_kind": modes,
            "identifier_prefixes": types, "observed_from": min(observation_dates),
            "observed_through": max(observation_dates), "dated_year_range": [min(years), max(years)],
            "dated_after_observation": future, "documents_with_heading_candidates": with_label,
            "heading_candidates": labels, "page_commitment_sha256": body.hexdigest(),
            "publisher_counts": {"primary": 1418, "secondary": 798},
            "outside_viewer": {"primary": 1418-types["act"], "secondary": 798-types["sl"]-types["epi"]}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fetch", action="store_true", help="download missing pages to the local cache")
    parser.add_argument("--cache", type=Path, default=HERE / ".cache")
    args = parser.parse_args()
    try:
        result = run(args.cache, args.fetch)
        print(json.dumps(result, indent=2, sort_keys=True))
        expected = json.loads((HERE / "report.json").read_bytes())
        if result != expected:
            print("Snapshot changed. Review the input revision and aggregate results.", file=sys.stderr)
            return 1
    except (ValueError, OSError, KeyError, TypeError, AttributeError) as exc:
        print("Inventory stopped:", exc, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
