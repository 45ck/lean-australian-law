"""Link every unregistered current version to its latest registered predecessor.

These are source-reported amendment dependencies. They are not executed edits.
The predecessor cannot be returned as the current text.
"""
import argparse
from collections import Counter,defaultdict
from hashlib import sha256
import json
from pathlib import Path

from current.census import read as census,FIELDS,validate
from events.source import Collector,request,batches
from whole.pack import require

HERE=Path(__file__).resolve().parent


def pair(records,expected):
    grouped=defaultdict(list)
    for row in records:
        require(row['titleId'] in expected,'unrequested pending title')
        validate({k:row[k]for k in FIELDS})
        grouped[row['titleId']].append(row)
    require(set(grouped)==set(expected),'missing pending title')
    result={}
    for key,rows in sorted(grouped.items()):
        current=[r for r in rows if r['isCurrent']]
        latest=[r for r in rows if r['isLatest']]
        require(len(rows)==2 and len(current)==len(latest)==1,'ambiguous predecessor')
        current,latest=current[0],latest[0]
        require(current['registerId'] is None and not current['isLatest'] and
                latest['registerId'] is not None and not latest['isCurrent'],'unsafe current fallback')
        require({k:current[k]for k in FIELDS}==expected[key],'current version changed during capture')
        require(latest['start']<=current['start'],'predecessor begins later')
        require(isinstance(current['reasons'],list),'missing amendment reasons')
        result[key]=dict(current=current,latest_registered=latest,
                        current_text_available=False,amendment_application='not_reconstructed')
    return result


def build(reader):
    rows,_=census()
    expected={r['titleId']:r for r in rows if r['registerId'] is None}
    records=[]
    for i,group in enumerate(batches(sorted(expected))):
        where='titleId in ('+','.join("'"+x+"'"for x in group)+') and (isCurrent eq true or isLatest eq true)'
        data=reader.read('pending'+str(i),request('Versions',filter=where,
            select=','.join(FIELDS)+',name,reasons',top=500,count='true'))
        require('@odata.nextLink' not in data and len(data['value'])==data['@odata.count'],'pending page truncated')
        records.extend(data['value'])
    return pair(records,expected)


def summary(data):
    reasons=[reason for item in data.values()for reason in item['current']['reasons']]
    origins=set()
    for reason in reasons:
        source=reason.get('affectedByTitle')
        if source:origins.add(source['titleId'])
    return dict(unregistered_current=len(data),latest_predecessors=len(data),
                reasons=len(reasons),reason_types=dict(Counter(r['affect']for r in reasons)),
                distinct_amending_titles=len(origins),current_texts_reconstructed=0)


def files(data,record=False):
    chunks={}
    rows=sorted(data.items())
    for i in range(0,len(rows),20):
        name=f'pending{i:04}.json'
        raw=(json.dumps(dict(rows[i:i+20]),sort_keys=True,indent=2)+'\n').encode()
        if record:(HERE/name).write_bytes(raw)
        require((HERE/name).read_bytes()==raw,'pending ledger changed')
        chunks[name]=sha256(raw).hexdigest()
    return chunks


def read():
    meta=json.loads((HERE/'pending.json').read_bytes())
    data={}
    for name,digest in sorted(meta['files'].items()):
        raw=(HERE/name).read_bytes()
        require(sha256(raw).hexdigest()==digest,'pending source changed')
        chunk=json.loads(raw)
        require(not set(data)&set(chunk),'duplicate pending chunk')
        data.update(chunk)
    expected={r['titleId']:r for r in census()[0] if r['registerId'] is None}
    require(pair([r for item in data.values()for r in (item['current'],item['latest_registered'])],expected)==data,
            'pending reconstruction differs')
    require(files(data)==meta['files'] and summary(data)==meta['counts'],'pending coverage changed')
    return data,meta


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--cache',type=Path)
    p.add_argument('--fetch',action='store_true')
    p.add_argument('--record',action='store_true')
    p.add_argument('--id')
    a=p.parse_args()
    require(a.cache or not(a.record or a.fetch),'cache required')
    if a.cache:
        reader=Collector(a.cache,a.fetch)
        data=build(reader)
        meta=dict(sources=reader.receipts,files=files(data,a.record),counts=summary(data))
        if a.record:(HERE/'pending.json').write_text(json.dumps(meta,sort_keys=True,indent=2)+'\n')
        require(read()[1]==meta,'pending receipts changed')
    data,meta=read()
    print(json.dumps(data.get(a.id) if a.id else meta['counts'],indent=2))
