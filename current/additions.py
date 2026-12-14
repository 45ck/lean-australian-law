"""Reconcile extra current-version IDs with a separate Title lookup.

The earlier and later observations are not an atomic snapshot. New registrations
and status/index changes must not be confused with the earlier eight-row gap.
"""
import argparse
from hashlib import sha256
import json
from pathlib import Path

from current.census import read as census
from events.source import Collector,request
from events.titles import read as titles
from whole.pack import require

HERE=Path(__file__).resolve().parent
FIELDS='id,name,collection,isInForce,status,makingDate,asMadeRegisteredAt,hasCommencedUnincorporatedAmendments'


def candidates():
    rows,_=census()
    lists,_=titles()
    known={key for group in ('Act','LegislativeInstrument','NotifiableInstrument')for key in lists[group]}
    outside=sorted(r['titleId']for r in rows if r['isCurrent'] and r['status']=='InForce' and r['titleId'] not in known)
    # ID shape only chooses records for lookup. Returned collection must establish
    # membership. Other kinds remain in the separate all-version census.
    return [key for key in outside
            if key[0]=='F' and key[5] in 'BLN' or key[0]=='C' and key[5]=='A']


def build(reader):
    keys=candidates()
    url=request('Titles',filter='id in ('+','.join("'"+x+"'"for x in keys)+')',
                select=FIELDS,top=500,count='true')
    data=reader.read('outside_candidate_titles',url)
    rows=data['value']
    require('@odata.nextLink' not in data and data['@odata.count']==len(rows)==len(keys),
            'incomplete supplemental title lookup')
    require(sorted(r['id']for r in rows)==keys,'extra or missing title')
    for row in rows:
        require(row['collection'] in ('Act','LegislativeInstrument','NotifiableInstrument') and
                row['isInForce'] is True and row['status']=='InForce','supplemental status conflict')
    return dict(rows=sorted(rows,key=lambda r:r['id']),sources=reader.receipts,
                census_sha256=sha256((HERE/'census.json').read_bytes()).hexdigest())


def read():
    pin=json.loads((HERE/'additions.json').read_bytes())
    require(pin['census_sha256']==sha256((HERE/'census.json').read_bytes()).hexdigest(),'census changed')
    require(sorted(r['id']for r in pin['rows'])==candidates(),'supplemental IDs changed')
    return pin


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--cache',type=Path)
    p.add_argument('--record',action='store_true')
    p.add_argument('--fetch',action='store_true')
    a=p.parse_args()
    require(a.cache or not(a.fetch or a.record),'cache required')
    if a.cache:
        result=build(Collector(a.cache,a.fetch))
        if a.record:(HERE/'additions.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
        require(read()==result,'supplemental source changed')
    print(read())
