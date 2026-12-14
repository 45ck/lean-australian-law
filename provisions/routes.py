"""Reuse the existing retrospective Coal model without weakening its gates."""
from datetime import date
from hashlib import sha256
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from provisions.model import HERE

ROOT=HERE.parent
SOURCE=ROOT/'retrospective/Coal.lean'

def evidence(value):
    return 'some true' if value is True else 'some false' if value is False else 'none'

def coal(known,at_day,identified=None,otherwise_effective=None,past=None,commonwealth_power=None,nsw_applies=None,nsw_power=None):
    if known is None or at_day is None:
        return {'candidate_day':None,'commonwealth_scope':None,'nsw_scope':None}
    source=SOURCE.read_text().split('\nopen Coal\ndef main')[0]
    pin=json.loads((ROOT/'retrospective/results.json').read_text())
    assert sha256(SOURCE.read_bytes()).hexdigest()==pin['lean'],'unverified retrospective source'
    e=lambda x:'('+evidence(x)+')'
    source+='\ndef main : IO Unit := do\n'
    source+=f'  IO.println (Coal.dayCode (Coal.validate {known} {at_day} {e(identified)} {e(otherwise_effective)}))\n'
    source+=f'  IO.println (Coal.code (Coal.cth {known} {at_day} {e(past)} {e(commonwealth_power)}))\n'
    source+=f'  IO.println (Coal.code (Coal.nsw {e(nsw_applies)} {e(past)} {e(nsw_power)}))\n'
    with TemporaryDirectory(dir=HERE/'.cache') as tmp:
        p=Path(tmp)/'CoalRoute.lean';p.write_text(source)
        result=subprocess.check_output(['lake','env','lean','--run',str(p)],cwd=ROOT,text=True).splitlines()
    assert len(result)==3
    code={'?':None,'Y':True,'N':False}
    return {'candidate_day':None if result[0]=='?' else date.fromordinal(int(result[0])).isoformat(),'commonwealth_scope':code[result[1]],'nsw_scope':code[result[2]]}

def verify():
    output=subprocess.check_output(['python3','-m','retrospective.check'],cwd=ROOT,text=True)
    before=date(2002,4,3).toordinal();assent=date(2002,4,4).toordinal();effective=date(2002,1,1).toordinal()
    assert coal(before,effective,True,True)['candidate_day'] is None
    assert coal(assent,effective,True,True)['candidate_day']=='2002-01-01'
    assert coal(assent,effective,True,True)['commonwealth_scope'] is None
    assert coal(assent,effective,True,True,True,True)['commonwealth_scope'] is True
    assert coal(assent,assent,True,True,True,None,None,None)['commonwealth_scope'] is None
    assert coal(assent,assent,True,True,True,False,True,False)['commonwealth_scope'] is False
    return {'id':'C2004A00800','ordinal':765,'handler':'retrospective.Coal.validate','source_sha256':sha256(SOURCE.read_bytes()).hexdigest(),'receipt_sha256':sha256((ROOT/'retrospective/results.json').read_bytes()).hexdigest(),'replay':output.strip(),'adapter_checks':6}
