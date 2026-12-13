"""Check NSW Admission Board snapshots and compare Board extracts to full Gazette issues."""
from datetime import datetime
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess

HERE = Path(__file__).resolve().parent
BOARD = HERE.parent / "register"
CACHE = HERE / ".cache"
VERSIONS = {22:"2015-07-17", 23:"2024-08-08", "jul":"2025-07-01", "jan":"2026-01-30", 0:"2026-06-30"}
NOTICES = (27,28,29,30,32,33,35,34,36,37,1,2,3,4,6,7,9,5,8,10,11,12)
MARKER = re.compile(r"^\s*\[NSWGG-(\d+)-(\d+)-(\d+)\]\s+NSW Government Gazette\s+(\d+ \w+ \d+)\s*$", re.M)
FOOTER = re.compile(r"^(?:\d+ Published LW 17 July 2015.*|8 \d+ NSW Admission Board Rules 2015 as in force at|8 August 2024|Published .*CTSD25/1|rule .*: (?:Am |Ins\.)2024.*)$")
LABEL = re.compile(r"^(\d{1,3}(?:[A-K]| *– *\d+|, 57)?)(?: |$)")
SCHEDULE = re.compile(r"^(First|Second|Third|Fourth|Fifth|Sixth) Schedule(?: \(Repealed\))?$")


def need(test, msg):
    if not test:
        raise ValueError(msg)


def hash_text(text):
    return sha256(text.encode()).hexdigest()


def norm(text):
    return " ".join(text.split()).replace("Sub- Committee","Sub-Committee")


def load(fetch=False):
    board = json.loads((BOARD/"agency.json").read_bytes())["board"]
    sources = json.loads((HERE/"sources.json").read_bytes())
    docs = {}
    paths = [(i,board[i],BOARD/".cache"/"board"/f"{i}.pdf") for i in [22,23,24,25,26,0,*NOTICES]]
    paths.extend((key,val,CACHE/(key+".pdf")) for key,val in sources.items())
    for key,record,path in paths:
        if not path.exists() and fetch:
            path.parent.mkdir(parents=True,exist_ok=True)
            need(record["url"].startswith(("https://lpab.nsw.gov.au/","https://gazette.nsw.gov.au/")), "origin")
            data = subprocess.check_output(["curl","-fsSL","--max-time","120",record["url"]])
            need(sha256(data).hexdigest() == record["sha256"], f"changed {key}")
            with path.open("xb") as output:
                output.write(data)
        raw = path.read_bytes()
        need(sha256(raw).hexdigest() == record["sha256"], f"wrong source {key}")
        docs[key] = subprocess.check_output(["pdftotext","-layout","-enc","UTF-8","-","-"],input=raw).decode()
    return docs


def dates_and_pages(text, item):
    pages = [(n,match) for n,page in enumerate(text.split("\f"),1) for match in MARKER.finditer(page)
             if match.groups()[:3] == item]
    need(pages and pages[-1][0]-pages[0][0]+1 == len(pages), "missing or split notice")
    dates = {datetime.strptime(m[4],"%d %B %Y").date().isoformat() for _,m in pages}
    need(len(dates)==1, "inconsistent publication date")
    body = norm(" ".join(MARKER.sub("",text.split("\f")[n-1]) for n,_ in pages))
    return dates.pop(), [n for n,_ in pages], body


def compare_notices(docs):
    out = {}
    for k in NOTICES:
        markers = {m.groups()[:3] for m in MARKER.finditer(docs[k])}
        need(len(markers)==1,f"wrong Board record {k}")
        item = markers.pop()
        issue = "-".join(item[:2])
        board_day, board_pages, board = dates_and_pages(docs[k],item)
        day,pages,body = dates_and_pages(docs[issue],item)
        need(day == board_day and len(pages)==len(board_pages), "publication conflict")
        need(board == body,f"Gazette differs from Board extract {k}")
        out[k] = {"notice":"NSWGG-"+"-".join(item),"published":day,"pages":pages,"text_sha256":hash_text(body)}
    return out


def split(text):
    rows = {}
    active = None
    for n,page in enumerate(text.split("\f"),1):
        for raw in page.splitlines():
            line = norm(raw)
            if not line or FOOTER.fullmatch(line) or re.match(r"^rule .*: (?:Am |Ins\. )2024",line):
                continue
            if line == "Status information":
                return rows
            if line == "Schedules" or re.match(r"^Part (?:[2-9]|1[0-4])[^—.]*$",line):
                active = None
                continue
            label = LABEL.match(line)
            schedule = SCHEDULE.match(line)
            if schedule:
                active = "Sch"+schedule[1]
                need(active not in rows,"duplicate schedule")
                rows[active] = [n,[]]
            elif label and not (active and active.startswith("Sch")):
                key = label[1].replace(" ","")
                if key == "1" or (rows and not line.startswith(("21A of ","2 Unit ","11 shall "))):
                    need(key not in rows, f"duplicate rule {key} on page {n}")
                    active = key
                    rows[key] = [n,[]]
            if active:
                rows[active][1].append(line)
    return rows


def snapshots(docs):
    out = {}
    for key in VERSIONS:
        raw = split(docs[key])
        out[key] = {label:(n,norm(" ".join(lines))) for label,(n,lines) in raw.items()}
    return out
