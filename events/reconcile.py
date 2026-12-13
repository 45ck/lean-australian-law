"""Check discrepancies between a filtered list, returned values and title records."""
from pathlib import Path
import argparse,json,re
from events.source import HERE,Collector,request
from events.titles import read
from whole.library import index,read_entry
from whole.pack import require

PIN=HERE/"exceptions.json"


def hints(folder, missing):
    data=index(folder)
    result={}
    with (folder/"books.dat").open("rb") as stream:
        for row in data:
            key=row["id"].split(":")[1]
            if key not in missing:
                continue
            text=" ".join(read_entry(stream,row)[:350].split())
            title=row["title"].removesuffix(" (Cth)")
            require(text.startswith(title),"archive title changed")
            match=re.match(r" (?:Act )?No\. (\d+)(?:, | of )(\d{4})\b",text[len(title):])
            require(match is not None,"ambiguous number")
            result[key]=[int(match[2]),int(match[1]),title]
    require(sorted(result)==sorted(missing),"missing heading")
    return result


def resolve(rows,headings,listed):
    by_number={(r['year'],r['number']):r for r in rows}
    require(len(rows)==len(headings)==len(by_number),"duplicate or incomplete title lookup")
    matches={}
    for version,(year,number,title) in headings.items():
        item=by_number.get((year,number))
        require(item and item['name']==title,"wrong Act")
        require(item["isInForce"] is True and item['id'] in listed,"listing status differs")
        matches[version]=item['id']
    require(len(set(matches.values()))==len(matches),"repeated mapping")
    return matches


def replay(cache,headings,lists):
    c=cache
    where="collection eq 'Act' and ("+" or ".join(f"(year eq {yr} and number eq {n})"
        for yr,n,title in sorted(headings.values()))+")"
    data=c.read("identity_sorted",request("Titles",filter=where,select="id,name,year,number,isInForce"))
    matches=resolve(data["value"],headings,lists['Act'])
    ids=",".join("'"+x+"'" for x in sorted(headings))
    probe=c.read("auditversions",request("Versions",filter=f"registerId in ({ids})",select="registerId,titleId"))
    require(probe["value"]==[] and "@odata.nextLink" not in probe,"versions now available")
    [entry]=lists["rejected"]
    _,key=entry.split()
    issue=c.read("auditissue",request("Titles",filter=f"id eq '{key}'",select="id,name,status,isInForce,statusHistory"))
    [row]=issue['value']
    require(row['id']==key and row['isInForce'] is False and row['status']=='Repealed',"status changed")
    return dict(sources=c.receipts,headings=headings,matched=matches,rejected=dict(id=key,
        status=row["status"],from_day=row["statusHistory"][-1]["start"][:10]))


def summary(reconciliation,lists,counts):
    links=dict(s.split() for s in lists['links'])
    matched=reconciliation['matched']
    require(sorted(matched)==counts['unlinked'] and all(links[v]=='-' for v in matched),
            "not an outstanding reference")
    require(set(matched.values())<=set(lists['Act']),"not listed")
    from starts.run import load
    known={links.get(x.split(':')[1],x.split(':')[1]) for x in load()[2] if x.startswith('federal')}
    require(not known.intersection(matched.values()),"already mapped")
    return dict(direct=counts["matched"],supplemental=len(matched),
        after_join=counts["matched"]+len(matched),additional=counts["additional"]-len(matched))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--cache',type=Path)
    p.add_argument('--books',type=Path)
    p.add_argument('--fetch',action='store_true')
    p.add_argument('--record',action='store_true')
    a=p.parse_args()
    lists,meta=read()
    require(not a.record or a.cache and a.books,"require both sources")
    require(a.cache or not a.fetch,"cache required")
    if a.cache:
        heads=hints(a.books,meta["counts"]["unlinked"]) if a.books else json.loads(PIN.read_bytes())['headings']
        result=replay(Collector(a.cache,a.fetch),heads,lists)
        if a.record:
            PIN.write_text(json.dumps(result,sort_keys=True,indent=2)+"\n")
        require(result==json.loads(PIN.read_bytes()),"changed evidence")
    record=json.loads(PIN.read_bytes())
    if a.books:
        require(record['headings']==hints(a.books,meta["counts"]["unlinked"]),"headings changed")
    print(summary(record,lists,meta["counts"]))
