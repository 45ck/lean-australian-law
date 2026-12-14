"""Exact-number publication evidence from two mirrored NSW legislative prints.

These receipts supplement the Parliament title/day observations. The source
hosts are FAO and the Law Society of NSW, not the NSW legislation website.
"""
from datetime import date, datetime
import argparse
import json
import re
import subprocess
from urllib.parse import urlsplit

from appointments.check import HERE, digest, normal, require

SOURCES = {
    "sl-2016-0499": "https://faolex.fao.org/docs/pdf/nsw153408.pdf",
    "sl-2020-0122": "https://www.lawsociety.com.au/sites/default/files/2020-04/Children.PDF",
}


def parse(text, record):
    require(record["url"] == SOURCES.get(record["id"]), "publication source authority or identity")
    compact = normal(text)
    kind, year, number = record["id"].split("-")
    require(kind == "sl" and record["title"].endswith(" Regulation " + year),
            "publication target identity")
    require(record["title"] in compact, "publication title identity")
    if record["id"] == "sl-2016-0499":
        expression = (re.escape(record["title"]) + r" \(" + str(int(number)) +
                      r"\)\. LW (\d{1,2})\.(\d{1,2})\.(\d{4})\.")
        matches = list(re.finditer(expression, compact))
        require(len(matches) == 1, "publication number or ambiguous history")
        m = matches[0]
        stamp = date(int(m[3]),int(m[2]),int(m[1])).isoformat()
        require("This Regulation commences on the day on which it is published on the NSW legislation website." in compact,
                "publication commencement clause")
    else:
        from publication.days import publication
        stamp = datetime.strptime(publication(text,record["id"]),"%d %B %Y").date().isoformat()
    require(stamp == record["published"] and stamp[:4] == year,
            "publication date differs")
    a,b = record["passage_span"]
    require(compact[a:b] == record["passage"] and
            digest(compact[a:b].encode()) == record["passage_sha256"],
            "publication passage changed")
    return stamp


def records():
    return json.loads((HERE/"publication_receipts.json").read_bytes())["receipts"]


def checked():
    result = {}
    for r in records():
        require(r["id"] not in result, "duplicate publication receipt")
        raw = (HERE/"text"/r["text_file"]).read_bytes()
        require(digest(raw) == r["text_sha256"], "publication extraction changed")
        result[r["id"]] = parse(raw.decode(),r),r["url"],r["source_kind"]
    return result


def identity_checked():
    """Check the third Parliament number join without claiming a new exact day."""
    r=json.loads((HERE/"regional_identity.json").read_bytes())
    require(r["id"]=="sl-2018-0511", "identity target changed")
    expected="Regional Development Act 2004—Regional Development Regulation 2018 (2018-511)"
    require(r["text"]==expected and digest(r["text"].encode())==r["text_sha256"],
            "identity passage changed")
    source=urlsplit(r["url"])
    require(source.scheme=="https" and source.netloc=="files.parliament.nsw.gov.au" and
            source.path=="/fileapi/ParlFiles/GetArtifact/stat97%20tue%2013%20November%202018.pdf" and
            source.query=="serverRelativeUrl=%2Fhp%2Fhousepaper%2F10605%2Fstat97+tue+13+November+2018.pdf" and
            source.fragment=="page=5", "identity source authority or document")
    from publication.days import checked as existing
    day,url,_=existing()[0][r["id"]]
    require(day==r["existing_publication_day"] and url==r["existing_publication_url"],
            "linked publication observation changed")
    start=date.fromisoformat(r["publication_week_beginning"])
    require(0 <= (date.fromisoformat(day)-start).days < 7, "publication week differs")
    return {r["id"]:r}


def bound(rows,keys):
    """Same tuple contract as appointments.check.bound; extend existing facts."""
    verified = checked()
    out = {}
    for r in records():
        i = r["ordinal"]
        require(i < len(keys) and keys[i] == r["edition"] and
                keys[i].split("/")[-1] == r["id"] and rows[i][1] == "publication",
                "cross-edition publication binding")
        day,url,source = verified[r["id"]]
        out[i] = [("publication",day,source,url)]
    return out


def replay_pdf_cache():
    for r in records():
        path = HERE/".cache"/r["pdf_file"]
        require(digest(path.read_bytes()) == r["pdf_sha256"], "publication PDF changed")
        raw = subprocess.check_output(["pdftotext","-layout",str(path),"-"])
        require(digest(raw) == r["text_sha256"], "publication PDF extraction changed")
    return len(records())


def replay_books(books):
    from whole.library import index, read_entry
    entries = {e["id"]:e for e in index(books)}
    with (books/"books.dat").open("rb") as stream:
        for r in records():
            e = entries[r["edition"]]
            raw = read_entry(stream,e)
            a,b = r["archive_clause_span"]
            require(digest(raw.encode()) == r["archive_sha256"] and
                    e["title"] == r["archive_title"] and raw[a:b] == r["archive_clause"],
                    "publication archive changed")
    return len(records())


def main():
    from pathlib import Path
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--pdf-cache",action="store_true")
    p.add_argument("--books",type=Path)
    p.add_argument("--lean",action="store_true")
    a=p.parse_args()
    result={"publication_copies":len(checked()),"events":checked(),"compilation_dates_assigned":0,
            "additional_primary_identity_crosswalks":len(identity_checked())}
    if a.pdf_cache:
        result["complete_pdf_hashes_replayed"]=replay_pdf_cache()
    if a.books:
        result["archive_editions_replayed"]=replay_books(a.books)
    if a.lean:
        from starts.run import load,lean
        from events.bindings import evaluate
        data,rows,keys=load()
        payload,expected=[],[]
        for i,items in bound(rows,keys).items():
            for obs in ([],items,items+items,items+[("publication","2100-01-01","test","test")]):
                day,_=evaluate(rows[i],obs)
                expected.append(str(day.toordinal()) if day else "?")
                payload.append(" ".join([str(i),"-"]+[f"{i}:{t}:{date.fromisoformat(s).toordinal()}:-" for t,s,_,_ in obs]))
        raw=("\n".join(payload)+"\n").encode()
        output=lean(data,raw)
        require(output.decode().splitlines()==expected,"Lean publication replay differs")
        result.update(lean_queries=len(expected),queries_sha256=digest(raw),results_sha256=digest(output))
    print(json.dumps(result,indent=2,sort_keys=True))


if __name__=="__main__":
    main()
