"""Find drafting cues on verified bill pages. This tool never applies a legal amendment."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess

from recent import HERE, LOCK, require

RULES = {
    "omit": r"Omit",
    "instead": r"Insert\s+instead",
    "insert": r"Insert(?!\s+instead\b)",
    "renumber": r"Re-?number|Reletter|Re-?designate",
    "substitute": r"Substitute|Replace",
    "relocate": r"Relocate|Transfer(?=\s+(?:section|part|division|schedule))",
    "repeal": r"Repeal|(?i:(?:is|are|stands?)\s+repealed)",
    "start": r"(?i:commences?|(?:taken|deemed)\s+to\s+have\s+commenced)",
    "transition": r"(?i:savings|transitional|transitory|grandfathering)",
    "preserve": r"(?i:continues?\s+(?:in\s+force|to\s+(?:apply|have\s+effect))|as\s+if\s+.+?\s+had\s+not\s+been)",
    "application": r"(?i:appl(?:y|ies)\s+to|does\s+not\s+apply|before\s+(?:the\s+)?commencement|on\s+or\s+after)",
    "validate": r"(?i:validly\s+(?:done|made)|taken\s+to\s+(?:be|have)|deemed\s+to|retrospective(?:ly)?)",
    "end": r"(?i:expires?|ceases?\s+to\s+(?:apply|have\s+effect|be\s+in\s+force))",
}
CUES = re.compile(r"\b(?:" + "|".join(f"(?P<{k}>{v})" for k,v in RULES.items()) + r")\b")
SAMPLE = re.compile(r"\b(?:Omit|Insert|Renumber|Repeal)\b")
OUTPUT = HERE / "operations.json"


def candidates(pages, record):
    for n, page in enumerate(pages, 1):
        for hit in CUES.finditer(page):
            start, stop = hit.span()
            prefix = page[page.rfind("\n", 0, start)+1:start].strip()
            position = "line" if not prefix else ("after_period" if prefix.endswith(".") else "other")
            yield {"id":record["id"], "bill":record["bill"], "page":n,
                   "start":start, "stop":stop, "kind":hit.lastgroup, "position":position,
                   "cue":hit[0], "stage":record["listing_stage"]}


def verified(record, evidence, cache, from_pdf=False):
    bill = record["bill"]
    if from_pdf:
        import fitz
        path = cache / (bill + ".pdf")
        require(sha256(path.read_bytes()).hexdigest() == record["sha256"], "PDF changed")
        with fitz.open(path) as doc:
            pages = [page.get_text() for page in doc]
    else:
        pages = (cache/bill).read_bytes().decode().split("\f")
    raw = "\f".join(pages).encode()
    require(len(pages) == evidence["pages"] and sha256(raw).hexdigest() ==
            evidence["extracted_sha256"], "changed page text")
    return pages


def digest(rows):
    return sha256(json.dumps(rows, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def summarise(entries):
    total, positions = Counter(), Counter()
    records = []
    for record, pages in entries:
        hits = list(candidates(pages, record))
        counts = Counter(hit["kind"] for hit in hits)
        total.update(counts)
        positions.update(hit["position"] for hit in hits)
        records.append([record["bill"], len(pages), len(hits), digest(hits), *[counts[k] for k in RULES]])
    return dict(columns=["bill", "pages", "hits", "hit_sha256", *RULES],
                totals=dict(total), positions=dict(positions), rows=records)


def render(result):
    return (json.dumps(result, sort_keys=True, separators=(",", ":")).replace("],[", "],\n[") + "\n").encode()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, help="cached PDFs from recent.py")
    parser.add_argument("--cached-text", action="store_true", help="verified UTF-8 pages separated by form feed")
    parser.add_argument("--detail", help="Parliament bill ID, or all")
    parser.add_argument("--sample", action="store_true", help="second text reader for every tenth record")
    args = parser.parse_args()
    records = json.loads(LOCK.read_bytes())
    receipts = json.loads((HERE/"pages.json").read_bytes())
    require(len(records) == len(receipts) == len({r["bill"] for r in records}), "wrong cohort")
    expected = json.loads(OUTPUT.read_bytes())
    if args.sample:
        require(not args.cached_text, "sample needs PDF inputs")
        records = records[::10]
    if args.detail and args.detail != "all":
        records = [r for r in records if r["bill"] == args.detail]
        require(records, "no such bill")
    entries = []
    for r in records:
        b = r["bill"]
        pages = verified(r, receipts[b], args.directory, not args.cached_text)
        if args.sample:
            other = subprocess.check_output(["pdftotext", "-layout", str(args.directory/(b+".pdf")), "-"]).decode()
            print(b, "PyMuPDF", dict(Counter(SAMPLE.findall("\n".join(pages)))),
                  "Poppler", dict(Counter(SAMPLE.findall(other))))
        entries.append((r,pages))
    result = summarise(entries)
    if not (args.detail or args.sample):
        require(render(result) == OUTPUT.read_bytes(), "candidate register drift")
        print(sum(result["totals"].values()), "cues in", len(records), "bills")
    else:
        require(result["columns"] == expected["columns"] and
                all(row in expected["rows"] for row in result["rows"]), "candidate detail drift")
        if args.detail:
            for r,pages in entries:
                for hit in candidates(pages, r):
                    print(json.dumps(hit, ensure_ascii=False))


if __name__ == "__main__":
    main()
