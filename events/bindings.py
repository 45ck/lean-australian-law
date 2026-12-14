"""Record-linked facts. Dates never cross an edition boundary without a checked key."""
from collections import Counter, defaultdict
from datetime import date,timedelta
from hashlib import sha256
from pathlib import Path
import json,re
from nsw_current.assents import verified, links
from publication import days
from whole.pack import require

HERE=Path(__file__).resolve().parent
FED=HERE.parent/"federal"


def ledger(folder,filename,receipt,expected,column):
    raw=(folder/filename).read_bytes()
    require(sha256(raw).hexdigest()==json.loads((folder/receipt).read_bytes())["sha256"],"event ledger hash")
    head,*lines=raw.decode().splitlines()
    require(head=="ordinal\tversion\ttitle\t"+column,"event columns")
    for (i,v),line in zip(expected,lines,strict=True):
        ordinal,version,title,stamp=line.split("\t")
        require(str(i)==ordinal and version==v,"cross-edition event")
        require((v[5]=="C" or v==title) and title[0]==v[0] and
                re.fullmatch(r"(?:C\d{4}A|F\d{4}[LN])\d{5}",title),"unexpected title")
        require(date.fromisoformat(stamp).isoformat()==stamp,"invalid date")
        yield i,stamp,"https://www.legislation.gov.au/"+title+"/asmade/details"


def appointed(rows,keys):
    subset={keys[i].split(":")[-1].split("/")[-1]:i for i,r in rows.items() if r[1]=="appointment"}
    lines=(HERE/"appointments.tsv").read_text().splitlines()
    result={}
    for entry in lines[1:]:
        key,day,notice,url=entry.split("\t")
        require(key in subset and subset[key] not in result and notice and
                date.fromisoformat(day).isoformat()==day and
                url.startswith(("https://legislation.nsw.gov.au/","https://www.legislation.gov.au/")),
                "appointment reference mismatch")
        result[subset[key]]=[("appointment",day,"legislative_history",url)]
    return result


def facts(rows,keys):
    from appointments.check import bound
    from appointments.publications import bound as numbered_publications
    result=defaultdict(list)
    assents,sources=verified(),links()
    published=days.checked()[0]
    result.update(appointed(rows,keys))
    for i,observations in bound(rows,keys).items():
        result[i].extend(observations)
    for i,observations in numbered_publications(rows,keys).items():
        result[i].extend(observations)
    for i,(method,k,d,a,b,r,n) in rows.items():
        if k=="publication":
            day,url,method=published[keys[i].split("/")[-1]]
            result[i].append(("publication",day,"NSW_title_year_only" if method=="title" else "NSW_publication",url))
        if r:
            result[i].append(("assent",date.fromordinal(r).isoformat(),"archive",keys[i]))
        if keys[i].startswith("nsw_") and k=="assent":
            key=keys[i].split("/")[-1]
            if key in assents:
                result[i].append(("assent",assents[key],"printed_or_indexed_NSW",sources[key]))
    for folder,filename,receipt,tags,col in [
        (FED,"registrations.tsv","register.json",("registration","registration1"),"registered"),
        (HERE,"making.tsv","making.json",("assent","assent1","making"),"made")]:
        expected=[(i,keys[i].split(":")[1]) for i,row in rows.items() if
                  row[1] in tags and keys[i].startswith('federal')]
        for i,day,url in ledger(folder,filename,receipt,expected,col):
            tag=rows[i][1].rstrip("1")
            result[i].append((tag,day,"Federal_Register_"+col,url))
    return result


def evaluate(row, observations):
    if not row:
        return None,"no_expression"
    _,kind,day,*_=row
    if kind in ("fixed","fixedPublication"):
        return date.fromordinal(day),"fixed"
    if kind=="portions":
        return None,"portion_required"
    dates={date.fromisoformat(day) for tag,day,source,url in observations if tag==kind.rstrip("1")}
    if len(dates)!=1:
        return None,"conflict" if dates else "event_missing"
    return dates.pop()+timedelta(days=kind.endswith("1")),"relative"


def evidence(rows,keys,observations,run):
    queries=[]
    reasons=Counter()
    outcomes=[]
    unresolved=defaultdict(list)
    for i,key in enumerate(keys):
        day,reason=evaluate(rows.get(i),observations.get(i,[]))
        if i in rows and not day:
            unresolved[reason].append(key)
        reasons[reason]+=1
        q=[str(i),"-"]+[f"{i}:{tag}:{date.fromisoformat(stamp).toordinal()}:-"
            for tag,stamp,source,url in observations.get(i,[])]
        queries.append(" ".join(q))
        outcomes.append(str(day.toordinal()) if day else "?")
    data=("\n".join(queries)+"\n").encode()
    out=run(data)
    for i,(got,expected) in enumerate(zip(out.decode().splitlines(),outcomes,strict=True)):
        require(got==expected, f"{keys[i]}: {got} vs {expected}")
    return dict(outcomes=dict(reasons),editions=len(keys),expressions=len(rows),
        with_day=reasons["fixed"]+reasons["relative"],withheld=dict(unresolved),
        sources=dict(Counter(o[2] for obs in observations.values() for o in obs)),
        appointments_sha256=sha256((HERE/"appointments.tsv").read_bytes()).hexdigest(),queries=sha256(data).hexdigest(),results=sha256(out).hexdigest())


if __name__=="__main__":
    from starts.run import load,lean
    import argparse
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    a=p.parse_args()
    data,rows,keys=load()
    result=evidence(rows,keys,facts(rows,keys),lambda payload:lean(data,payload))
    pin=HERE/"outcomes.json"
    if a.record:
        pin.write_text(json.dumps(result,sort_keys=True,indent=2)+"\n")
    require(result==json.loads(pin.read_bytes()),"sourced outcomes changed")
    print({k:v for k,v in result.items() if k!="withheld"})
