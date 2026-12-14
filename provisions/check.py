"""Rebuild, execute and audit source-scoped original commencement."""
from argparse import ArgumentParser
from datetime import date
from hashlib import sha256
from itertools import product
import json
import os
from pathlib import Path
import random
import re
import subprocess
from tempfile import TemporaryDirectory

from axiom_check import check as check_axioms
from provisions.model import FIELDS, HERE, load, oracle, render, validate_scope, environment
from starts.run import load as starts_load

ROOT=HERE.parent
NAMES=re.findall(r'^#print axioms (\S+)$',(HERE/'Audit.lean').read_text(),re.M)

def execute(cases, data=None, mutant=False):
    data=load() if data is None else data
    payload=''.join('\t'.join([str(i),'1' if o is True else '0' if o is False else '-',str(q) if q is not None else '-',*(x if x is not None else '-' for x in facts)])+'\n' for i,o,q,facts in cases)
    if mutant or data != load():
        # Mutate the executable generated program in an isolated file; keep tracked code intact.
        with TemporaryDirectory(dir=HERE/'.cache') as tmp:
            path=Path(tmp)/'Mutant.lean'
            runner=(HERE/'Check.lean').read_text().replace('import LexAustralis.ProvisionsData\n','')
            if mutant=='allow-heading':
                core=(ROOT/'LexAustralis/Provisions.lean').read_text().split('\ntheorem no_origin')[0]
                core=core.replace(' ∧ supportedDomain facts = true','')+'\nend LexAustralis.Provisions\n'
                program=core+render(data).replace('import LexAustralis.Provisions\n','')
            elif mutant=='composite-division':
                from copy import deepcopy
                changed=deepcopy(data)
                targets={'act-1998-133','act-1991-053','act-1989-090','act-1995-094'}
                def aliases(node):
                    if isinstance(node,list):
                        if len(node)==2 and node[0]=='and' and len(node[1])==2:
                            a,b=node[1]
                            if len(a)==3 and len(b)==3 and a[:2]==['eq',1] and b[:2]==['eq',2]:
                                return ['eq',2,a[2]+'.'+b[2]]
                        return [aliases(n) for n in node]
                    return node
                for p in changed['profiles']:
                    if p['id'] in targets:
                        for r in p['rules']:r['scope']=aliases(r['scope'])
                program=render(changed)
            else:program=render(data,mutant is True)
            path.write_text(program+'\n'+runner)
            return subprocess.check_output(['lake','env','lean','--run',str(path)],input=payload,text=True,cwd=ROOT).splitlines()
    return subprocess.check_output(['lake','env','lean','--run','provisions/Check.lean'],input=payload,text=True,cwd=ROOT).splitlines()

def expected(profile,o,q,facts):
    result=oracle(profile,facts,o)
    return '?' if result is None else f'{result}:'+('?' if q is None else str(int(q>=result)))

def literals(scope,out=None):
    out={} if out is None else out
    if scope[0]=='eq':out.setdefault(scope[1],set()).add(scope[2])
    elif scope[0]=='not':literals(scope[1],out)
    elif scope[0] in ('and','or'):
        for c in scope[1]:literals(c,out)
    return out

def scenarios(data):
    # Independent deterministic coverage: every field/literal and every pair of field values,
    # plus partial evidence, original provenance states, and calendar-day boundaries.
    rng=random.Random(41723)
    for i,p in enumerate(data['profiles']):
        values={}
        for r in p['rules']:literals(r['scope'],values)
        options={k:sorted(v)+[None,'__other__'] for k,v in values.items()}
        baselines=[['__other__']*len(FIELDS),[None]*len(FIELDS)]
        for base in baselines:
            for domain in ('body','schedule','heading',None):
                facts=base.copy();facts[0]=domain
                for original in (True,False,None):yield i,original,None,facts
        for k,opts in options.items():
            for v in opts:
                facts=['__other__']*len(FIELDS);facts[0]='body';facts[k]=v
                yield i,True,None,facts
        ordered=sorted(options)
        for a in ordered:
            for b in ordered:
                if a>=b:continue
                for x,y in product(options[a],options[b]):
                    facts=['__other__']*len(FIELDS);facts[0]='body';facts[a]=x;facts[b]=y
                    yield i,True,None,facts
        for _ in range(160):
            facts=['__other__']*len(FIELDS)
            for k,opts in options.items():facts[k]=rng.choice(opts)
            for o in (True,False,None):yield i,o,None,facts
        for r in p['rules']:
            if r['day']:
                d=date.fromisoformat(r['day']).toordinal()
                # Known full paths from the fixtures below supply positive boundaries too.
                for q in (d-1,d,d+1):yield i,True,q,environment(domain='body',part='99',division='99',section='99',subsection='99')
    for case in fixtures(data):
        i,facts,day=case
        if day:
            d=date.fromisoformat(day).toordinal()
            for q in (d-1,d,d+1):yield i,True,q,facts
        yield i,True,None,facts
        yield i,None,None,facts
        yield i,False,None,facts

def fixtures(data):
    ids={p['id']:i for i,p in enumerate(data['profiles'])}
    table=[
      ('act-2013-040',{'domain':'schedule','schedule':'6.10'},'2013-09-16'),
      ('act-2013-040',{'domain':'body','section':'3'},'2014-02-24'),
      ('act-2015-050',{'domain':'body','part':'11'},'2018-01-01'),
      ('act-2015-050',{'domain':'body','part':'1'},'2016-11-30'),
      ('act-2015-050',{'domain':'schedule','schedule':'1','clause':'15'},'2018-01-01'),
      ('act-2015-050',{'domain':'schedule','schedule':'1','clause':'14'},'2016-11-30'),
      ('act-2015-050',{'domain':'schedule','schedule':'3','clause':'16'},'2018-01-01'),
      ('act-2015-050',{'domain':'body','section':'1'},None),
      ('act-1998-017',{'domain':'body','part':'4'},'1999-07-01'),
      ('act-1998-017',{'domain':'body','part':'3'},'1999-01-01'),
      ('act-2017-010',{'domain':'schedule','schedule':'4','clause':'2'},'2017-12-01'),
      ('act-2017-010',{'domain':'schedule','schedule':'4','clause':'1'},'2017-09-08'),
      ('act-2017-010',{'domain':'schedule','schedule':'4'},None),
      ('act-2017-010',{'domain':'body','part':'1'},'2017-09-08'),
      ('act-2017-010',{'domain':'body','part':'2','division':'2.3'},'2017-09-08'),
      ('act-2017-010',{'domain':'body','part':'3','division':'3.1','section':'3.1'},'2017-12-01'),
      ('act-1999-041',{'domain':'body','part':'3.4','section':'61','subsection':'6'},None),
      ('act-1999-041',{'domain':'body','part':'3.4','section':'61','subsection':'5'},'1999-10-05'),
      ('act-1999-041',{'domain':'body','part':'3.4','section':'61'},None),
      ('act-1999-041',{'domain':'body','part':'2.3'},None),
      ('act-1999-041',{'domain':'body','part':'1.1','section':'1'},'1999-09-13'),
      ('act-1999-041',{'domain':'schedule','schedule':'4.9','item':'1'},'1999-12-01'),
      ('act-1999-041',{'domain':'schedule','schedule':'4.9','item':'2'},'1999-10-05'),
      ('act-1999-041',{'domain':'schedule','schedule':'5','clause':'4','subclause':'3'},'1999-09-13'),
      ('act-1999-041',{'domain':'schedule','schedule':'5','clause':'4','subclause':'2'},'1999-10-05'),
      ('act-1998-133',{'domain':'body','part':'8','section':'73','extent':'PrivacyCommitteeAct1975-ss4-13'},'1999-02-01'),
      ('act-1998-133',{'domain':'body','part':'8','section':'73','extent':'PrivacyCommitteeAct1975-remainder'},'1999-06-01'),
      ('act-1998-133',{'domain':'body','part':'8','section':'73'},None),
      ('act-1998-133',{'domain':'body','part':'3','division':'2','section':'33'},'1999-07-01'),
      ('act-1998-133',{'domain':'body','part':'2','division':'1','section':'8'},'2000-07-01'),
      ('act-1998-133',{'domain':'schedule','schedule':'3.8'},'1999-02-01'),
      ('act-1998-133',{'domain':'schedule','schedule':'3.7'},'1999-06-01'),
      ('act-1998-121',{'domain':'body','section':'4'},'2003-07-01'),
      ('act-1998-121',{'domain':'body','section':'126'},'2003-07-01'),
      ('act-1998-121',{'domain':'body','section':'137'},'2003-07-01'),
      ('act-1998-121',{'domain':'body','section':'5'},None),
    ]
    extra=json.loads((HERE/'staged_fixtures.json').read_text()) if (HERE/'staged_fixtures.json').exists() else []
    table += [(r['id'],r['fields'],r['day']) for r in extra]
    return [(ids[key],environment(**facts),day) for key,facts,day in table]

def validate(data,books=None,captures=False):
    _,rows,keys=starts_load()
    portions={i for i,r in rows.items() if r[1]=='portions'}
    assert len(portions)==298
    seen=set()
    for p in data['profiles']:
        i=p['ordinal'];assert i in portions and i not in seen and keys[i]==p['edition']
        assert p['edition'].endswith('/'+p['id']) or p['edition'].endswith(':'+p['id']);seen.add(i)
        assert list(rows[i][3:5])==p['commencement_span']
        assert p['coverage'] in ('all-original-units','selected-original-units')
        for rule in p['rules']:
            validate_scope(rule['scope'])
            if rule['day'] is not None:date.fromisoformat(rule['day'])
            source=data['sources'][rule['source']]
            if rule['scope']==['true']:
                assert source.get('boundary')=='Original legislation to Amending legislation, contiguous numbered source lines'
                assert len(source['source_lines'])==2 and source['source_lines'][0]<source['source_lines'][1]
            a,b=rule['span'];assert 0<=a<b<=source['captured_characters']
            assert len(rule['anchor'])==b-a
            c,d=rule['scope_span'];assert 0<=c<=a<b<=d<=source['captured_characters']
            assert len(rule['scope_sha256'])==64
    if books:
        from whole.library import index,read_entry
        entries=index(books)
        with (books/'books.dat').open('rb') as f:
            for p in data['profiles']:
                t=read_entry(f,entries[p['ordinal']]);a,b=p['commencement_span']
                assert sha256(t[a:b].encode()).hexdigest()==p['commencement_sha256']
    if captures:
        originals=json.loads((HERE/'.cache/originals.json').read_text())
        extra=json.loads((HERE/'.cache/extra_captures.json').read_text()) if (HERE/'.cache/extra_captures.json').exists() else {}
        for si,s in enumerate(data['sources']):
            if s['capture']=='privacy-continuation.txt':text=(HERE/'.cache'/s['capture']).read_text()
            elif s['url'] in extra:text=extra[s['url']]
            else:
                text=originals[s['url']]['excerpt']
                if 'Original legislation' in text:text=text.rsplit('Original legislation',1)[1].strip()
            assert sha256(text.encode()).hexdigest()==s['captured_sha256']
            for p in data['profiles']:
                for r in p['rules']:
                    if r['source']==si:
                        a,b=r['span'];assert text[a:b]==r['anchor']
                        c,d=r['scope_span'];assert sha256(text[c:d].encode()).hexdigest()==r['scope_sha256']
                        if r['scope']==['true']:
                            from provisions.ingest import uniform_date
                            parsed=uniform_date(text,p['id'])
                            assert parsed and parsed['day']==r['day'] and parsed['span']==r['span']
    ledger=json.loads((HERE/'attempts.json').read_text())
    attempted=[]
    for page in ledger['pages']:
        raw=(HERE/page['file']).read_bytes()
        assert sha256(raw).hexdigest()==page['sha256']
        attempted.extend(json.loads(raw))
    assert len(attempted)==298 and {r['ordinal'] for r in attempted}==portions
    assert all(r['edition']==keys[r['ordinal']] and r['attempts'] for r in attempted)
    return {'baseline_portions':298,'profiles':len(seen),'all_original_partitions':sum(p['coverage']=='all-original-units' for p in data['profiles']),'selected_original_partitions':sum(p['coverage']=='selected-original-units' for p in data['profiles']),'without_profile':len(portions-seen),'rules':sum(len(p['rules']) for p in data['profiles']),'sources':len(data['sources'])}

def verify(books=None,captures=False):
    data=load();coverage=validate(data,books,captures)
    assert (ROOT/'LexAustralis/ProvisionsData.lean').read_text()==render(data),'generated program drift'
    subprocess.check_call(['lake','build','LexAustralis.ProvisionsData'],cwd=ROOT,stdout=subprocess.DEVNULL)
    cases=list(scenarios(data));actual=execute(cases,data)
    expected_rows=[expected(data['profiles'][i],o,q,f) for i,o,q,f in cases]
    assert len(actual)==len(expected_rows)
    for n,(a,b) in enumerate(zip(actual,expected_rows)):
        assert a==b,f'oracle disagreement at {n}: {cases[n]} expected {b}, got {a}'
    for i,f,day in fixtures(data):
        got=oracle(data['profiles'][i],f,True)
        want=date.fromisoformat(day).toordinal() if day else None
        assert got==want,(data['profiles'][i]['id'],f,day,got)
    audit=subprocess.check_output(['lake','env','lean','provisions/Audit.lean'],cwd=ROOT,text=True)
    axioms=check_axioms(audit,NAMES)
    from provisions.routes import verify as verify_route
    routed=verify_route()
    coverage['delegated_existing_handler']=1
    coverage['without_handler']=coverage['without_profile']-1
    return {'retrospective_route':routed,'coverage':coverage,'comparisons':len(cases),'source_boundary_fixtures':len(fixtures(data)),'result_sha256':sha256(('\n'.join(actual)+'\n').encode()).hexdigest(),'data_sha256':sha256((HERE/'data.json').read_bytes()).hexdigest(),'program_sha256':sha256(render(data).encode()).hexdigest(),'attempts_sha256':sha256((HERE/'attempts.json').read_bytes()).hexdigest(),'axioms':axioms}

def query(args):
    data=load();validate(data)
    if args.id=='C2004A00800':
        from provisions.routes import coal
        day=lambda value: date.fromisoformat(value).toordinal() if value else None
        known=getattr(args,'knowledge_as_of',None)
        status=coal(day(known),day(args.as_of),True if getattr(args,'identified',False) else None,True if getattr(args,'otherwise_effective',False) else None) if args.original else {'candidate_day':None,'commonwealth_scope':None,'nsw_scope':None}
        return {'id':args.id,'handler':'retrospective.Coal.validate','knowledge_as_of':known,'as_of':args.as_of,**status,'limit':'Date route requires original identity, knowledge cut-off, identified proclamation and otherwise-effective evidence. Commonwealth/NSW validation of past acts needs separate past-act and power evidence in retrospective/Coal.lean.'}
    indices={p['id']:i for i,p in enumerate(data['profiles'])}
    i=indices.get(args.id)
    if i is None:return {'id':args.id,'candidate_day':None,'reason':'no source-grounded profile'}
    values={}
    for field in args.field:
        k,v=field.split('=',1)
        if k in values:raise ValueError('duplicate field')
        values[k]=v
    f=environment(**values);q=date.fromisoformat(args.as_of).toordinal() if args.as_of else None
    o=True if args.original else None
    got=execute([(i,o,q,f)],data)[0]
    want=expected(data['profiles'][i],o,q,f)
    assert got==want
    d=None if got=='?' else date.fromordinal(int(got.split(':')[0])).isoformat()
    return {'id':args.id,'edition':data['profiles'][i]['edition'],'original_unit_asserted':args.original,'fields':values,'candidate_day':d,'as_of':args.as_of,'commencement_date_reached':None if d is None or q is None else int(got.split(':')[1])==1,'source_note':data['profiles'][i]['note'],'sources':[data['sources'][n]['url'] for n in sorted({r['source'] for r in data['profiles'][i]['rules']})],'limit':'Conditional on original-unit identity and supplied membership. Current force, amendment provenance, savings and independent legal review remain unassessed.'}

if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--record',action='store_true');p.add_argument('--books',type=Path);p.add_argument('--captures',action='store_true');p.add_argument('--id');p.add_argument('--original',action='store_true');p.add_argument('--field',action='append',default=[]);p.add_argument('--as-of');p.add_argument('--knowledge-as-of');p.add_argument('--identified',action='store_true');p.add_argument('--otherwise-effective',action='store_true');a=p.parse_args()
    if a.id:print(json.dumps(query(a),indent=2))
    else:
        result=verify(a.books,a.captures)
        if a.record:(HERE/'evidence.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
        assert json.loads((HERE/'evidence.json').read_text())==result,'receipt drift'
        print(json.dumps(result,indent=2,sort_keys=True))
