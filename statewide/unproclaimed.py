"""Capture PCO's unproclaimed Act headings. Missing editions stay missing."""
import argparse
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
import json
import re
import subprocess

from parliament import BASE, HERE, digest, get, require, text

SEARCH = BASE+"/parliamentary-business/tabled-papers?query=unproclaimed"
DETAIL = BASE+"/parliamentary-business/tabled-papers-details?id={}&ref=20611"
PREFIX = "https://files.parliament.nsw.gov.au/fileapi/ParlFiles/GetArtifact?serverRelativeUrl=%2Ftp%2Ffiles%2F{}%2F"
DATE = r"(\d+ [A-Za-z]+ 2026)"
TAG = r"—\s*(partially|wholly)\s+uncommenced"


def listings(raw):
    valid = []
    pattern = r'tabled-papers-details%3Fid%3D(\d+)%26ref%3D20611[^"]+".*?<h2[^>]*>(.*?)</h2>'
    for number, title in re.findall(pattern,raw.decode(),re.S):
        label = text(title)
        if found := re.fullmatch(r"(?:Unproclaimed legislation|List of legislation unproclaimed 90 days after assent) as at "+DATE,label):
            valid.append((datetime.strptime(found[1],"%d %B %Y").date().isoformat(),number,label))
    require(valid and len({x[0] for x in valid})==len(valid),"missing or duplicate dates")
    return sorted(valid)


def attachment(page, key, label):
    info = json.JSONDecoder().raw_decode(page.decode().split("__PIMS_TABLED_PAPER_DETAIL__=")[1])[0]
    require(str(info["tabledPaperId"])==key and text(info["tabledPaperTitle"])==label,"different report")
    files = info.get("attachments",[])
    if not files:
        return None
    require(len(files)==1,"multiple attachments")
    url = re.search('href="([^"]+)"',files[0])[1]
    require(url.startswith(PREFIX.format(key)) and url.endswith(".pdf"),"unexpected PDF")
    return url


def extract(raw, day, house):
    """Record the start page of each heading. The following words may span several pages."""
    first = re.search(r"Unproclaimed NSW Acts as at "+DATE+r" for tabling in the\s+Legislative\s+(Assembly|Council)",raw)
    require(first and datetime.strptime(first[1], "%d %B %Y").date().isoformat()==day
            and first[2]==house, "report date or chamber")
    pages = raw[first.end():].split("\f")
    entries = {}
    for i,page in enumerate(pages,1):
        stripped = re.sub("NSW Parliamentary Counsel[’']s Office|OFFICIAL|Page +[0-9]+","",page)
        for block in re.split(r"\n[ \t]*\n",stripped):
            item = text(block)
            if not re.search(TAG,item):
                continue
            head = re.match(r"^([A-Z0-9].+? Act (?:19|20)\d\d)"+TAG,item)
            require(head and len(re.findall(TAG,item))==1, "unclear heading "+item[:80])
            name = head[1]
            require(name not in entries,"duplicate Act")
            entries[name]=(head[2][0].upper(),i)
    require(entries and len(entries)==len(re.findall(TAG,raw)), "missed status or heading split across pages")
    return entries


def candidate_bills():
    by_title=defaultdict(set)
    for r in json.loads((HERE.parent/"register/recent.json").read_bytes()):
        label = re.sub(r" Bill \d{4}$"," Act "+r["id"].split("-")[1],r["title"])
        by_title[label].add(r["id"])
    return {label:next(iter(ids)) for label,ids in by_title.items() if len(ids)==1}


def capture(folder, fetch=False):
    pages={}
    def take(name,url):
        raw=get(folder,name,url,fetch)
        pages[name]=digest(raw)
        return raw
    cards=listings(take("tab",SEARCH))
    reports={}
    pins={}
    for when,key,label in cards:
        name="t"+key
        url=attachment(take(name,DETAIL.format(key)),key,label)
        house="Assembly" if label.startswith("List") else "Council"
        info=dict(paper=key,house=house,pdf=url)
        if url is not None:
            pdf=take(name+".pdf",url)
            body=subprocess.check_output(["pdftotext","-layout","-","-"],input=pdf)
            obs=extract(body.decode(),when,house)
            info.update(pdf_sha256=digest(pdf),text_sha256=digest(body),pages=body.count(b"\f"),
                        counts=dict(Counter(v[0] for v in obs.values())))
        else:
            obs=None
        reports[when]=obs
        pins[when]=info
    names=sorted(set().union(*(s for s in reports.values() if s)))
    candidates=candidate_bills()
    lines=["\t".join(["title","candidate",*reports])]
    for title in names:
        flags=["?" if s is None else "-" if title not in s else "%s%d"%s[title] for s in reports.values()]
        lines.append("\t".join([title,candidates.get(title,"-"),*flags]))
    data=("\n".join(lines)+"\n").encode()
    return data,dict(reports=pins, pages=pages, sha256=digest(data))


def validate(data, pin):
    require(digest(data)==pin["sha256"],"status grid drift")
    header,*lines = data.decode().splitlines()
    cols=header.split("\t")[2:]
    require(cols==sorted(pin["reports"]),"date columns")
    rows=[s.split("\t") for s in lines]
    require(len(set(r[0] for r in rows))==len(rows),"duplicate heading")
    candidates=candidate_bills()
    for title, guess,*obs in rows:
        require(guess == candidates.get(title,"-") and len(obs)==len(cols),"changed association or width")
        for d,x in zip(cols,obs):
            row=pin["reports"][d]
            if row["pdf"] is None:
                require(x=="?", "missing document treated as observed")
            else:
                require(x=="-" or (re.fullmatch("[PW][1-9][0-9]*",x) and int(x[1:])<=row["pages"]),"invalid status or page")
    for i,d in enumerate(cols,2):
        count=dict(Counter(r[i][0] for r in rows if r[i][0] in "PW"))
        require(count==pin["reports"][d].get("counts",{}),"report totals")
    changes=0
    for _,_,*obs in rows:
        changes+=sum(a[0] in "PW" and b[0] in "PW" and a[0]!=b[0] for a,b in zip(obs,obs[1:]))
    return dict(distinct_titles=len(rows),assent_candidates=sum(r[1]!="-" for r in rows),
                adjacent_status_changes=changes, observations=sum(x[0] in "PW" for r in rows for x in r[2:]),
                latest=cols[-1],counts=pin["reports"][cols[-1]].get("counts"))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--cache",type=Path)
    p.add_argument("--fetch",action="store_true")
    p.add_argument("--record",action="store_true")
    a=p.parse_args()
    path=HERE/"unproclaimed.tsv"
    lock=HERE/"unproclaimed.json"
    require(a.cache or not (a.fetch or a.record),"set --cache")
    if a.cache:
        data,pin=capture(a.cache,a.fetch)
        validate(data,pin)
        if a.record:
            path.write_bytes(data)
            lock.write_text(json.dumps(pin,indent=2,sort_keys=True)+"\n")
        prior=json.loads(lock.read_bytes())
        if prior["pages"]!=pin["pages"]:
            print("Source page bytes changed. Comparing each report and extract.")
        require(pin["reports"]==prior["reports"] and data==path.read_bytes(),"changed reports")
    print(json.dumps(validate(path.read_bytes(),json.loads(lock.read_bytes())),sort_keys=True))
