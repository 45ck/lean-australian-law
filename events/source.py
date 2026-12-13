"""Acquire public Federal Register event and version metadata in bounded pages."""
from datetime import datetime
from email.utils import parsedate_to_datetime
from hashlib import sha256
from pathlib import Path
from urllib.parse import urlencode
import argparse, json, subprocess, time

from starts.run import load
from federal.verify import API, keyed
from whole.pack import require

HERE = Path(__file__).resolve().parent


def request(entity, **options):
    return API + entity + "?" + urlencode({"$"+k:v for k,v in options.items()},safe="(),$'")


def batches(ids, size=125):
    for offset in range(0,len(ids),size):
        yield ids[offset:offset+size]


class Collector:
    def __init__(self, folder, fetch=False):
        self.folder, self.fetch, self.receipts = folder, fetch, {}

    def read(self, name, url):
        path = self.folder / name
        headers = path.with_suffix(".headers")
        if self.fetch and not path.exists():
            self.folder.mkdir(exist_ok=True, parents=True)
            time.sleep(2)
            raw = subprocess.check_output(["curl","--proto","=https","-fsS","--max-time","70",
                "--retry","3","--retry-delay","12","-D",str(headers),url])
            json.loads(raw)
            path.write_bytes(raw)
        raw = path.read_bytes()
        stamp = [line[5:].strip() for line in headers.read_text().splitlines()
                 if line.lower().startswith("date:")][-1]
        self.receipts[name] = dict(query=sha256(url.encode()).hexdigest(),
             response=sha256(raw).hexdigest(),when=parsedate_to_datetime(stamp).isoformat())
        print(name, len(raw), stamp, flush=True)
        return json.loads(raw)

    def lookup(self, prefix, ids, versions):
        entity, key, fields = ("Versions","registerId","registerId,titleId") if versions else (
            "Titles","id","id,collection,makingDate,asMadeRegisteredAt")
        result = {}
        for i, group in enumerate(batches(sorted(set(ids)))):
            where = key+" in ("+",".join("'"+x+"'" for x in group)+")"
            data = self.read(prefix+str(i), request(entity,filter=where,select=fields,top=len(group)))
            result.update(keyed(data,group,key))
        return result


def selected():
    _,rows,keys=load()
    return [(i,keys[i].split(':')[1],rule[1]) for i,rule in rows.items()
            if keys[i].startswith('federal') and rule[1] in ('assent','assent1','making')]


def collect(reader):
    refs=selected()
    versions=reader.lookup("comp",[k for i,k,r in refs if k[5]=='C'],True)
    titles={k:versions[k]["titleId"] if k in versions else k for _,k,_ in refs}
    meta=reader.lookup("base",list(titles.values()),False)
    lines=["ordinal\tversion\ttitle\tmade"]
    for i,k,r in refs:
        rec=meta[titles[k]]
        require((rec['collection']=='Act') == r.startswith("assent"),"wrong collection")
        dt=rec['makingDate']
        stamp = datetime.fromisoformat(dt).date().isoformat() if dt else "-"
        lines.append(f"{i}\t{k}\t{titles[k]}\t{stamp}")
    return ("\n".join(lines)+"\n").encode()


def bind(reader, data, stem, record):
    lock = dict(sources=reader.receipts,sha256=sha256(data).hexdigest())
    if record:
        (HERE/(stem+'.tsv')).write_bytes(data)
        (HERE/(stem+'.json')).write_text(json.dumps(lock,sort_keys=True,indent=2)+'\n')
    require((HERE/(stem+'.tsv')).read_bytes()==data, "ledger drift")
    require(json.loads((HERE/(stem+'.json')).read_bytes())==lock,"changed source receipts")


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('cache',type=Path)
    p.add_argument('--fetch',action='store_true')
    p.add_argument('--record',action='store_true')
    a=p.parse_args()
    reader=Collector(a.cache,a.fetch)
    bind(reader,collect(reader),"making",a.record)
