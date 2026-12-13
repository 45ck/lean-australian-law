"""Compare archived Register IDs to dated title-list observations without equating their versions."""
from hashlib import sha256
from pathlib import Path
import argparse,json,re
from events.source import Collector, HERE, request, batches
from starts.run import load
from federal.verify import TYPES
from whole.pack import require


def page(data,group,prev,rejected):
    items=data['value']
    require(items and '@odata.nextLink' not in data,'truncated page')
    for row in items:
        key=row["id"]
        require(type(row["isInForce"]) is bool and row["collection"]==group and
                re.fullmatch("[A-Z][0-9]{4}[A-Z][0-9]{5}",key),"unexpected record")
        require(key>prev,"duplicate or out of order")
        if not row["isInForce"]:
            rejected.append(group+" "+key)
        prev=key
    return [r["id"] for r in items if r["isInForce"]]


def collect(c):
    _,_,keys=load()
    compiled = sorted(x.split(":")[1] for x in keys if x.startswith("federal") and x.split(":")[1][5]=="C")
    out={"links":[]}
    for i,group in enumerate(batches(compiled)):
        where="registerId in ("+",".join("'"+x+"'" for x in group)+")"
        data=c.read("link"+str(i),request("Versions",filter=where,select="registerId,titleId",top=len(group)))
        require("@odata.nextLink" not in data, "incomplete response")
        links={k:set() for k in group}
        for r in data["value"]:
            links[r["registerId"]].add(r["titleId"])
        for k, matches in links.items():
            require(len(matches)<=1,"ambiguous compilation")
            out['links'].append(k+" "+next(iter(matches),"-"))
    out["totals"]=[]
    out["rejected"]=[]
    for group in TYPES:
        ids=[]
        offset=0
        total=None
        while total is None or offset<total:
            data=c.read(group+str(offset),request("Titles",
                filter=f"isInForce eq true and collection eq '{group}'",select="id,isInForce,collection",
                orderby="id",top=500,skip=offset,count='true'))
            if total is None:
                total=data["@odata.count"]
            require(total==data["@odata.count"],"list size drift")
            c.receipts[group+str(offset)]["returned"]=len(data["value"])
            ids.extend(page(data,group,ids[-1] if ids else "",out["rejected"]))
            require(len(ids)<=total,"overshoot")
            offset+=500
        out[group]=ids
        out["totals"].append(f"{group} {total}")
    return out


def compare(data,keys):
    archive={x.split(':')[1] for x in keys if x.startswith("federal")}
    links=dict(x.split() for x in data["links"])
    require(set(links)=={x for x in archive if x[5]=='C'} and len(links)==len(data["links"]),"compilation mismatch")
    titles={links.get(x,x) for x in archive} - {"-"}
    seen=set()
    stats={}
    totals=dict(row.split() for row in data["totals"])
    for g in TYPES:
        ids=set(data[g])
        require(ids and sorted(ids)==data[g] and not seen&ids,"overlap or unsorted")
        seen.update(ids)
        stats[g]=dict(reported=int(totals[g]),gap=int(totals[g])-len(ids),listed=len(ids),matched=len(ids&titles),additional=len(ids-titles))
    return dict(archive=len(archive),rejected=data["rejected"],unlinked=list(k for k,t in links.items() if t=="-"),titles=len(titles),matched=len(seen&titles),listed=len(seen),
                additional=len(seen-titles),unmatched=len(titles-seen),by_collection=stats)


def files(data,record):
    hashes={}
    for group,items in data.items():
        for start in range(0,len(items),4000):
            path=HERE/(group+str(start)+".txt")
            raw=("\n".join(items[start:start+4000])+"\n").encode()
            if record:
                path.write_bytes(raw)
            require(path.read_bytes()==raw,"title list differs")
            hashes[path.name]=sha256(raw).hexdigest()
    return hashes


def read():
    meta=json.loads((HERE/"titles.json").read_bytes())
    data={}
    for group in ["links","totals","rejected",*TYPES]:
        paths=sorted([x for x in meta["pages"] if x.startswith(group)],key=lambda s:int(s[len(group):-4]))
        data[group]=[line for path in paths for line in (HERE/path).read_text().splitlines()]
    require(files(data,False)==meta["pages"],"changed index")
    require(compare(data,load()[2])==meta["counts"],"changed results")
    return data,meta


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--cache',type=Path)
    p.add_argument('--fetch',action='store_true')
    p.add_argument('--record',action='store_true')
    a=p.parse_args()
    require(a.cache or not (a.fetch or a.record),"cache required")
    if a.cache:
        c=Collector(a.cache,a.fetch)
        data=collect(c)
        meta=dict(sources=c.receipts,pages=files(data,a.record),counts=compare(data,load()[2]))
        if a.record:
            (HERE/"titles.json").write_text(json.dumps(meta,indent=2,sort_keys=True)+"\n")
        require(read()[1]==meta,"changed observations")
    print(read()[1]["counts"])
