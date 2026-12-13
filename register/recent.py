"""Verify the link from a Parliament assent record to its published bill PDF."""
import argparse
from hashlib import sha256
from html import unescape
import json
from pathlib import Path
import re
import subprocess
from urllib.parse import unquote, urlsplit
from reconcile import HERE, PARL, require, encode

DETAIL = PARL + "/parliamentary-business/bills/bill-details?billId="
BILL = "https://files.parliament.nsw.gov.au/fileapi/ParlFiles/GetArtifact"
LOCK = HERE / "recent.json"


def metadata(row, markup):
    key, day, bill = row
    data = json.JSONDecoder().raw_decode(markup.split("__PIMS_BILL_DETAIL__=", 1)[1])[0]
    require(str(data["billId"]) == bill and data["billStatus"] == "Assented" and
            data["dateCanonical"] == day and
            f'act-{data["actYear"]}-{int(data["actNumber"]):03d}' == key, "assent disagreement")
    links = [s for s in data["documents"]["Text of bill"]
             if "Passed by both Houses" in s]
    stage = "Passed by both Houses"
    if not links:
        stage = "Second Print"
        links = [s for s in data["documents"]["Text of bill"] if ">Second Print (" in s]
    require(len(links) == 1, "missing or ambiguous final bill")
    link = re.search(r"href='([^']+)'", links[0])[1]
    require(link.startswith(BILL + "?serverRelativeUrl=") and
            unquote(urlsplit(link).query).startswith("serverRelativeUrl=/bill/files/" + bill + "/")
            and link.lower().endswith(".pdf"), "unexpected document")
    notice = data["keyDetails"].get("Gazette publication") or ""
    gazette = " ".join(unescape(re.sub(r"<[^>]+>", "", notice)).split()) or None
    return {"id": key, "bill": bill, "assent": day, "title": data["shortTitle"], "listing_stage": stage,
            "pdf": link, "gazette": gazette}


def inspect(row, raw):
    require(raw.startswith(b"%PDF-") and b"%%EOF" in raw[-1024:], "invalid PDF boundaries")
    return dict(row, sha256=sha256(raw).hexdigest(), bytes=len(raw))


def assets():
    return [s.split("\t") for s in (HERE / "assents.tsv").read_text().splitlines()
            if s.startswith("act-2026-")]


def retrieve(directory, fetch=False):
    def get(name, url):
        path = directory / name
        if fetch and not path.exists():
            raw = subprocess.check_output(["curl", "-fsSL", "--max-time", "90", url])
            with path.open("xb") as file:
                file.write(raw)
        return path.read_bytes()
    report = []
    for r in assets():
        b = r[2]
        info = metadata(r, get(b+".html", DETAIL+b).decode())
        report.append(inspect(info, get(b+".pdf", info["pdf"])))
    return report


def extract(directory, bill):
    import fitz
    require(fitz.version[0] == "1.26.6", "requires PyMuPDF 1.26.6")
    with fitz.open(directory / (bill + ".pdf")) as doc:
        pages = [page.get_text() for page in doc]
    return {"pages": len(pages), "characters": sum(map(len, pages)),
            "empty_pages": [i for i, t in enumerate(pages, 1) if not t.strip()],
            "passed_heading": "Passed by both Houses" in " ".join(pages[0].split()),
            "extracted_sha256": sha256("\f".join(pages).encode()).hexdigest()}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path)
    parser.add_argument("--fetch", action="store_true", help="download missing public records")
    parser.add_argument("--text", action="store_true", help="re-extract and compare every page")
    args = parser.parse_args()
    args.cache.mkdir(parents=True, exist_ok=True)
    result = retrieve(args.cache, args.fetch)
    require(encode(result) == LOCK.read_bytes(), "changed bill register")
    if args.text:
        observed = {r["bill"]: extract(args.cache, r["bill"]) for r in result}
        require(encode(observed) == (HERE / "pages.json").read_bytes(), "page extracts changed")
    print(len(result), "published bill PDFs checked against Parliament assent metadata")
