"""Map historical edition IDs to the Federal Register's as-made registration dates."""
from datetime import datetime, date
from email.utils import parsedate_to_datetime
from pathlib import Path
from urllib.parse import urlencode
from hashlib import sha256
import argparse
import json
import re
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from starts.run import load
from whole.pack import require

API="https://api.prod.legislation.gov.au/v1/"
TYPES=("Act","LegislativeInstrument","NotifiableInstrument")
LEDGER=HERE/"registrations.tsv"
LOCK=HERE/"register.json"
HEADER="ordinal\tversion\ttitle\tregistered"


def candidates():
    _,rows,keys=load()
    result = [(i,keys[i].split(":")[1]) for i,r in rows.items() if r[1] in ("registration","registration1")]
    require(all(re.fullmatch(r"F\d{4}[LCN]\d{5}",s) for i,s in result),"unsupported edition")
    return result


def query(keys,version=False):
    entity, field, cols = ("Versions","registerId","registerId,titleId,registeredAt") if version else (
        "Titles","id","id,asMadeRegisteredAt,makingDate")
    return API+entity+"?"+urlencode({"$filter":field+" in ("+",".join("'"+s+"'" for s in keys)+")",
                                    "$select":cols,"$top":len(keys)},safe="(),$'")


def in_force(group):
    return API+"Titles?"+urlencode({"$filter":f"isInForce eq true and collection eq '{group}'",
             "$select":"collection,id,isInForce","$top":1,"$count":"true"},safe="$'")


def keyed(payload,want,field):
    data=payload["value"]
    result={x[field]:x for x in data}
    require(len(data)==len(result) and result.keys()==set(want) and "@odata.nextLink" not in payload,
            "incomplete or duplicate response")
    return result


def resolve(edition,mapping):
    if edition[5]!="C":
        return edition
    original=mapping[edition]["titleId"]
    require(re.fullmatch(r"F\d{4}[LN]\d{5}",original),"missing original")
    return original


def registration(title,record):
    require(title==record["id"],"different title")
    raw=record["asMadeRegisteredAt"]
    return datetime.fromisoformat(raw).date().isoformat() if raw else "-"


def acquire(folder,fetch):
    rows=candidates()
    hashes={}
    def read(name,url):
        path=folder/name
        if fetch and not path.exists():
            folder.mkdir(parents=True,exist_ok=True)
            time.sleep(10)
            data=subprocess.check_output(["curl","-fsSL","--proto","=https","--max-time","60",
                                         "-D",str(path)+".headers",url])
            with path.open("xb") as f:
                f.write(data)
        raw=path.read_bytes()
        hashes[name]=dict(sha256=sha256(raw).hexdigest(),query_sha256=sha256(url.encode()).hexdigest())
        return json.loads(raw)
    editions=[s for i,s in rows]
    compiled=[s for s in editions if s[5]=="C"]
    mapping=keyed(read("compiled",query(compiled,True)),compiled,"registerId")
    originals=[v["titleId"] for v in mapping.values()]
    titles=keyed(read("underlying",query(originals)),originals,"id")
    for n in range(0,len(rows),140):
        chunk=editions[n:n+140]
        direct=[s for s in chunk if s[5]!="C"]
        items=keyed(read("t"+str(n),query(chunk)),direct,"id")
        for k,v in items.items():
            require(k not in titles or v==titles[k],"conflicting title metadata")
            titles[k]=v
    differences=sum(1 for t in titles.values() if t["makingDate"] and t["asMadeRegisteredAt"] and
                    t["makingDate"][:10] != t["asMadeRegisteredAt"][:10])
    print(differences,"title records have different making and registration dates")
    lines=[HEADER]
    for i,edition in rows:
        title=resolve(edition,mapping)
        day=registration(title,titles[title])
        if edition in mapping:
            require(day<=mapping[edition]["registeredAt"][:10],"event chronology")
        lines.append(f"{i}\t{edition}\t{title}\t{day}")
    counts={}
    for k in TYPES:
        page=read(k,in_force(k))
        require(len(page["value"])==1 and page["value"][0]["isInForce"] is True
                and page["value"][0]["collection"]==k,"wrong collection")
        header=(folder/(k+".headers")).read_text()
        timestamp=parsedate_to_datetime(re.findall(r"^date: (.*)$",header,re.M|re.I)[-1])
        counts[k]=dict(titles=page["@odata.count"],server_time=timestamp.isoformat())
    data=("\n".join(lines)+"\n").encode()
    return data,dict(sha256=sha256(data).hexdigest(),counts=counts,inputs=hashes)


def check(raw,lock):
    require(sha256(raw).hexdigest()==lock["sha256"],"ledger changed")
    head,*rows=raw.decode().splitlines()
    require(head==HEADER,"columns")
    exact=compiled=0
    for line,(i,key) in zip(rows,candidates(),strict=True):
        ordinal,version,title,day=line.split("\t")
        require(int(ordinal)==i and version==key,"catalogue mismatch")
        require(re.fullmatch(r"F\d{4}[LN]\d{5}",title) and
                (key[5]=="C" or title==key),"title mismatch")
        if day!="-":
            date.fromisoformat(day)
            if key==title:
                exact+=1
            else:
                compiled+=1
    print("Dated",exact,"title records and",compiled,"linked compilations",lock["counts"])


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache",type=Path)
    parser.add_argument("--fetch",action="store_true")
    parser.add_argument("--record",action="store_true")
    a=parser.parse_args()
    require(a.cache or not (a.fetch or a.record),"set --cache")
    if a.cache:
        raw,lock=acquire(a.cache,a.fetch)
        if a.record:
            LEDGER.write_bytes(raw)
            LOCK.write_text(json.dumps(lock,sort_keys=True,indent=2)+"\n")
        old=json.loads(LOCK.read_bytes())
        require(LEDGER.read_bytes()==raw,"different registration data")
        if old!=lock:
            require(a.fetch, "local source evidence changed")
            print("Source receipts or live counts changed. Retaining the archived observation.")
            print("Observed counts",lock["counts"])
    check(LEDGER.read_bytes(),json.loads(LOCK.read_bytes()))
