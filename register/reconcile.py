"""Reconcile the NSW Legislation Twin search index, Parliament assents and OALC."""
import argparse
from collections import Counter
from datetime import date, datetime
from hashlib import sha256
from html import unescape
import json
from pathlib import Path
import re
import subprocess

HERE = Path(__file__).resolve().parent
PARL = "https://www.parliament.nsw.gov.au"
TWIN = "https://legislationtwin.dac.nsw.gov.au/_dash-layout"
COUNTS = "https://cuttheredtape.au/data/nsw.json"
STEM = re.compile(r"(act|epi|sl)-[0-9]{4}-[a-zA-Z0-9.-]+")
YEARS = (2024, 2025, 2026)
GROUPS = ("act", "sl", "epi")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def stamp(value):
    return datetime.strptime(value, "%d %B %Y").date().isoformat()


def twin(document):
    menus, updated = [], set()

    def walk(x):
        if isinstance(x, dict):
            identity = x.get("id")
            if isinstance(identity, dict):
                identity = identity.get("subcomponent")
            if identity in ("choose_unit", "legislation_titles_input", "_legislation_dropdown"):
                menus.append((identity, x["options"]))
            else:
                for child in x.values():
                    walk(child)
        elif isinstance(x, list):
            for child in x:
                walk(child)
        elif isinstance(x, str) and x.startswith("Instruments updated "):
            updated.add(stamp(x.removeprefix("Instruments updated ")))

    walk(document)
    require(len(updated) == 1, "ambiguous instrument update")
    require(len(menus) == 3 and len({k for k, _ in menus}) == 3, "missing menus")
    base = menus[0][1]
    require(all(rows == base for _, rows in menus), "menus disagree")
    ids = [row["value"] for row in base]
    require(len(set(ids)) == len(ids), "duplicate option")
    legal = set()
    for stem in ids:
        if stem.startswith(("Gazette_", "Gaz_")):
            continue
        require(STEM.fullmatch(stem), "unrecognised instrument")
        legal.add(stem)
    require(all(any(v.startswith(x + "-") for v in legal) for x in GROUPS), "missing family")
    return legal, updated.pop(), len(ids) - len(legal)


def cards(markup, year):
    n = int(re.search(r'class="pims-listing__count"[^>]*><strong>([0-9]+)</strong>', markup)[1])
    rows = []
    for rest in markup.split('class="pims-generic-card pims-generic-card--')[1:]:
        entry = rest.split("</a>", 1)[0]
        bill = re.search(r"billId%3D([0-9]+)%26", entry)
        number = re.search(r"<dt>Act number:</dt><dd>\s*(\d+) of (\d{4})\s*</dd>", entry)
        when = re.search(r"Assented on [A-Za-z]{3} (\d+ [A-Za-z]+ \d{4})\s*</dd>", entry)
        require(bill and number and when and int(number[2]) == year, "incomplete assent")
        rows.append((f"act-{year}-{int(number[1]):03d}", stamp(when[1]), bill[1]))
    link = re.findall(r'hx-get="([^"]*start_rank=[^"]*)"', markup)
    require(len(link) <= 1, "ambiguous page link")
    return n, rows, unescape(link[0]) if link else ""


def parliament(read, year):
    url = PARL + f"/parliamentary-business/bills/assented-bills?f.Year%7CactYear={year}"
    rows, total = [], None
    while True:
        n, page, link = cards(read(f"{year}-{len(rows)+1}.html", url).decode(), year)
        if total is None:
            total = n
        require(n == total and page and len(rows)+len(page) <= n, "inconsistent pagination")
        rows.extend(page)
        if not link:
            break
        require(link.startswith("/_design/rest-assets/funnelback/listing-pages-fb?") and
                f"actYear={year}&" in link and re.search(rf"start_rank={len(rows)+1}(&|$)", link),
                "unexpected page link")
        url = PARL + link
    require(len(rows) == total and len({x for x, _, _ in rows}) == total, "incomplete or duplicate Act")
    require(len({k for _, _, k in rows}) == total, "duplicate bill")
    return rows


def history():
    keys = [s.split("/")[1] for f in ("versions.txt", "extra.txt")
            for s in (HERE.parent / "inventory" / f).read_text().splitlines()]
    require(len(keys) == len(set(keys)) == 2216, "historical inventory changed")
    return set(keys)


def groups(ids):
    return dict(sorted(Counter(x.split("-")[0] for x in ids).items()))


def compare(current, assents):
    old = history()
    require(len(assents) == len({row[0] for row in assents}) == len({row[2] for row in assents}),
            "duplicate Act or bill")
    years = {}
    for year in YEARS:
        cohort = {row[0] for row in assents if row[0].startswith(f"act-{year}-")}
        require(cohort, "empty assent year")
        years[year] = dict(assented=len(cohort), also_in_twin=len(cohort & current),
                           also_in_historical=len(cohort & old), twin_only=sorted(
                               x for x in current-cohort if x.startswith(f"act-{year}-")))
    return dict(twin=groups(current), historical=groups(old), both=groups(old & current),
                twin_only=groups(current - old), historical_only=groups(old - current),
                parliamentary_assents_by_act_year=years)


def receive(cache, fetch):
    receipts = {}

    def read(name, url):
        path = cache / name
        if fetch:
            raw = subprocess.check_output(["curl", "-fsSL", "--max-time", "60", url])
            path.write_bytes(raw)
        else:
            raw = path.read_bytes()
        receipts[name] = dict(url=url, sha256=sha256(raw).hexdigest(), size=len(raw))
        return raw

    ids, marked, gazettes = twin(json.loads(read("layout", TWIN)))
    rows = sorted(row for year in YEARS for row in parliament(read, year))
    counts = json.loads(read("ctr", COUNTS))["rows"]
    outside = max(counts, key=lambda x: x["as_at"])
    require(outside["total"] == sum(outside[k] for k in ("acts", "statutory_instruments",
                                                         "environmental_planning_instruments")),
            "external count disagreement")
    return ids, rows, dict(instruments_updated=marked, gazette_options_excluded=gazettes,
                           external_counts=outside, inputs=receipts)


def raw_outputs(ids, rows):
    return {"ids.txt": "".join(k+"\n" for k in sorted(ids)).encode(),
            "assents.tsv": ("act_id\tassent\tbill_id\n" +
                            "".join("\t".join(r)+"\n" for r in sorted(rows))).encode()}


def encode(report):
    return (json.dumps(report, sort_keys=True, indent=2) + "\n").encode()


def outputs(ids, rows, receipts):
    out = raw_outputs(ids, rows)
    summary = dict(**receipts, comparison=compare(ids, rows),
                   fingerprints={k: sha256(v).hexdigest() for k, v in out.items()})
    return {**out, "snapshot.json": encode(summary)}


def offline():
    doc = json.loads((HERE / "snapshot.json").read_bytes())
    ids = set((HERE / "ids.txt").read_text().splitlines())
    rows = [tuple(line.split("\t")) for line in (HERE / "assents.tsv").read_text().splitlines()[1:]]
    require(all(STEM.fullmatch(x) for x in ids), "bad Twin ID")
    require(all(re.fullmatch(r"act-[0-9]{4}-[0-9]{3}", k) and b.isdigit() and
                date.fromisoformat(d).isoformat() == d for k, d, b in rows), "bad assent")
    doc.pop("comparison")
    doc.pop("fingerprints")
    return ids, rows, doc


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--replay", type=Path, help="cached source directory")
    mode.add_argument("--capture", type=Path, help="download fresh sources to a new local folder")
    mode.add_argument("--id", help="look up a compact identifier")
    args = parser.parse_args()
    if args.capture:
        folder = args.capture / "inputs"
        folder.mkdir(parents=True, exist_ok=False)
        data = receive(folder, True)
        for name, body in outputs(*data).items():
            with (args.capture / name).open("xb") as stream:
                stream.write(body)
        return
    ids, rows, doc = receive(args.replay, False) if args.replay else offline()
    for name, body in outputs(ids, rows, doc).items():
        require(body == (HERE / name).read_bytes(), f"{name} changed")
    if args.id:
        require(STEM.fullmatch(args.id), "expected a compact identifier")
        entry = next(((d, b) for k, d, b in rows if k == args.id), None)
        print(encode(dict(id=args.id, twin_search_option=args.id in ids, historical=args.id in history(),
                          assent=entry[0] if entry else None, legal_status="unassessed",
                          parliament=PARL + "/parliamentary-business/bills/bill-details?billId=" + entry[1]
                          if entry else None)).decode())
    else:
        print(encode(compare(ids, rows)).decode())


if __name__ == "__main__":
    main()
