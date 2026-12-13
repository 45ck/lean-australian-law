"""NSW publication events for the historical commencement candidates."""
import argparse
from collections import Counter
from datetime import datetime
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess
from urllib.parse import urlsplit

from starts.run import load
from whole.pack import require

HERE = Path(__file__).resolve().parent
LEDGER = HERE/"observations.tsv"
PIN = HERE/"coverage.json"
SITE = "legislation.nsw.gov.au"
HOSTS = {"footer":SITE, "header":SITE, "water":SITE, "table":SITE, "history":SITE,
         "legacy":SITE, "gazette":"gazette.nsw.gov.au", "title":"files.parliament.nsw.gov.au",
         "record":"files.parliament.nsw.gov.au", "copy":"www.ipart.nsw.gov.au"}


def select():
    _,rules,keys = load()
    matches = [keys[i].split(":",1)[1].split("/") for i,r in rules.items()
               if r[1]=="publication" and keys[i].startswith("nsw_legislation:")]
    require(len(matches)==len({k for _,k in matches}), "duplicate trigger key")
    return {k:v for v,k in matches}


def canonical(key):
    family, year, number = key.split("-")
    return f"/view/pdf/asmade/{family}-{year}-{int(number)}"


def publication(text, key):
    """Read the publication label from a local as-made PDF page."""
    raw = " ".join(text.split())
    _,year,n = key.split("-")
    number = year+" No "+str(int(n))
    require(re.search(r"\b"+number+r"\b",raw),"missing source number")
    dates = set(re.findall(r"Published LW (\d{1,2} [A-Za-z]+ \d{4})",raw))
    require(len(dates)==1, "missing or conflicting publication")
    if year!="2010":
        require(f"Published LW {next(iter(dates))} ({number})" in raw,"unbound day")
    return dates.pop()


def parse(data, editions):
    result = {}
    for line in data.decode().splitlines():
        k,raw,kind,url = line.split("\t")
        require(k in editions and k not in result,"unknown or duplicate key")
        u = urlsplit(url)
        require(kind in HOSTS and u.scheme=="https" and u.netloc==HOSTS[kind], "wrong authority")
        if kind in ("footer","header"):
            require(u.path==canonical(k) and not u.query and
                    (not u.fragment or re.fullmatch(r"page=[1-9][0-9]*",u.fragment)), "wrong source")
        if kind=="history":
            require(u.path.endswith("/"+k+"/lh"), "wrong history")
        day = datetime.strptime(raw,"%d %B %Y").date().isoformat()
        require(k.split("-")[1]==day[:4] and day<=editions[k],"inconsistent year or edition")
        result[k] = day, url, kind
    require(result.keys()==editions.keys(),"publication set incomplete")
    return result


def bundle(data):
    editions = select()
    rows = parse(data,editions)
    external = json.loads((HERE.parent/"dates/official.json").read_bytes())
    common = rows.keys() & external.keys()
    require(all(external[k]["event"]=="legislation_website_publication" and
                external[k]["day"]==rows[k][0] for k in common),"separate ledger disagreement")
    summary = dict(events=len(rows),sources=dict(Counter(v[2] for v in rows.values())),
                   ledger_sha256=sha256(data).hexdigest(), other_ledger_agreements=len(common),
                   earlier_than_version=sum(d<editions[k] for k,(d,_,_) in rows.items()))
    return rows,summary


def checked():
    rows,report = bundle(LEDGER.read_bytes())
    require(json.loads(PIN.read_bytes())==report,"evidence changed")
    return rows,report


def verified():
    return {k:d for k,(d,url,kind) in checked()[0].items()}


def links():
    return {k:url for k,(d,url,kind) in checked()[0].items()}


def replay(folder,rows):
    n = 0
    for k,(d,url,kind) in rows.items():
        if kind not in ("header","footer"):
            continue
        page = urlsplit(url).fragment.removeprefix("page=") or "1"
        raw = subprocess.check_output(["pdftotext","-f",page,"-l",page,str(folder/(k+".pdf")),"-"])
        observed = publication(raw.decode(),k)
        require(datetime.strptime(observed,"%d %B %Y").date().isoformat()==d,"wrong publication date "+k)
        n+=1
    return n


if __name__=="__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--pdfs",type=Path)
    p.add_argument("--records",type=Path)
    p.add_argument("--fetch",action="store_true")
    p.add_argument("--id")
    p.add_argument("--record",action="store_true")
    a = p.parse_args()
    if a.record:
        PIN.write_text(json.dumps(bundle(LEDGER.read_bytes())[1],indent=2,sort_keys=True)+"\n")
    rows,report = checked()
    require(a.records or not a.fetch,"specify records directory")
    if a.records:
        pins = json.loads((HERE/"records.json").read_bytes())
        require(set(pins)=={k for k,(_,_,kind) in rows.items() if kind in ("gazette","record","title")},
                "incomplete supplementary evidence")
        for k,sha in pins.items():
            target = a.records/(k+".pdf")
            if a.fetch and not target.exists():
                a.records.mkdir(exist_ok=True,parents=True)
                data = subprocess.check_output(["curl","-fsSL","--proto","=https","--max-time","60",
                                                rows[k][1].split("#")[0]])
                require(sha256(data).hexdigest()==sha,"changed document "+k)
                with target.open("xb") as f:
                    f.write(data)
            require(sha256(target.read_bytes()).hexdigest()==sha,"record mismatch "+k)
        print("Parliament and Gazette links checked",len(pins))
    if a.pdfs:
        print("As-made PDF pages checked",replay(a.pdfs,rows))
    if a.id:
        require(a.id in rows, "no publication observation")
        print(json.dumps(dict(zip(("day","url","source"),rows[a.id]))))
    else:
        print(json.dumps(report,sort_keys=True))
