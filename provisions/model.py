"""Narrow source selector language and an independent set-valued truth oracle."""
from datetime import date
from hashlib import sha256
from pathlib import Path
import json

HERE=Path(__file__).resolve().parent
FIELDS=['domain','part','division','section','subsection','schedule','clause','subclause','item','extent','paragraph','chapter']

def load():
    data=json.loads((HERE/'data.json').read_text())
    assert data['fields']==FIELDS
    if data['schema']==2:
        for key in ('profiles','sources'):
            data[key]=[]
            for page in data[key+'_pages']:
                raw=(HERE/page['file']).read_bytes()
                assert sha256(raw).hexdigest()==page['sha256'],'source page drift'
                data[key].extend(json.loads(raw))
    return data

def environment(**values):
    unknown=set(values)-set(FIELDS)
    if unknown:raise ValueError(f'unknown fields: {sorted(unknown)}')
    if values.get('domain') not in (None,'body','schedule','heading'):
        raise ValueError('domain must be body, schedule, or heading')
    return [values.get(k) for k in FIELDS]

def possible(scope, facts):
    """Sets of admissible booleans; no Lean Truth enum or recursive truth tables."""
    op=scope[0]
    if op=='true':return {True}
    if op=='eq':
        known=facts[scope[1]]
        return {False,True} if known is None else {known==scope[2]}
    if op=='not':return {not x for x in possible(scope[1],facts)}
    if op not in ('and','or'):raise ValueError(op)
    results={op=='and'}
    for child in scope[1]:
        other=possible(child,facts)
        results={a and b if op=='and' else a or b for a in results for b in other}
    return results

def oracle(profile,facts,original):
    if original is not True or facts[0] not in ('body','schedule'):return None
    observations=[]
    for rule in profile['rules']:
        truth=possible(rule['scope'],facts)
        if len(truth)!=1:return None
        if True in truth:
            if rule['day'] is None:return None
            observations.append(date.fromisoformat(rule['day']).toordinal())
    unique=set(observations)
    return next(iter(unique)) if len(unique)==1 else None

def validate_scope(scope):
    assert isinstance(scope,list) and scope
    op=scope[0]
    if op=='true':assert len(scope)==1
    elif op=='eq':
        assert len(scope)==3 and type(scope[1]) is int and 0<=scope[1]<len(FIELDS)
        assert isinstance(scope[2],str) and scope[2] and not any(x in scope[2] for x in '\t\n')
    elif op=='not':
        assert len(scope)==2;validate_scope(scope[1])
    else:
        assert op in ('and','or') and len(scope)==2 and scope[1]
        for c in scope[1]:validate_scope(c)

def lean_scope(scope,mutant=False):
    op=scope[0]
    if op=='true':return '.every'
    if op=='eq':return f'(.eq {scope[1]} {json.dumps(scope[2])})'
    if op=='not':return f'(.except {lean_scope(scope[1],mutant)})'
    # Named defect: drop Schedule 4 clause 2 exclusion from the early scope.
    if mutant and scope==['and',[['and',[['eq',0,'schedule'],['eq',5,'4']]],['not',['eq',6,'2']]]]:
        return lean_scope(scope[1][0])
    out=[lean_scope(c,mutant) for c in scope[1]]
    acc=out[-1]
    for item in reversed(out[:-1]):acc=f'(.{"both" if op=="and" else "either"} {item} {acc})'
    return acc

def render(data,mutant=False):
    lines=['import LexAustralis.Provisions','namespace LexAustralis.Provisions','def profiles : Array (List Rule) := #[']
    for profile in data['profiles']:
        entries=[]
        for r in profile['rules']:
            d='none' if r['day'] is None else f'(some {date.fromisoformat(r["day"]).toordinal()})'
            entries.append(f'⟨{lean_scope(r["scope"],mutant)}, {d}⟩')
        lines.append('  -- '+profile['id'])
        lines.append('  ['+', '.join(entries)+'],')
    lines+= [']','end LexAustralis.Provisions','']
    return '\n'.join(lines)


def save(data):
    """Keep each reviewable JSON evidence page below 70,000 bytes."""
    manifest={k:v for k,v in data.items() if k not in ('profiles','sources','profiles_pages','sources_pages')}
    manifest['schema']=2
    for key in ('profiles','sources'):
        chunks=[];chunk=[]
        for row in data[key]:
            trial=chunk+[row]
            if len((json.dumps(trial,indent=2,ensure_ascii=False)+'\n').encode())>70000 and chunk:
                chunks.append(chunk);chunk=[row]
            else:chunk=trial
        if chunk:chunks.append(chunk)
        pages=[]
        for i,rows in enumerate(chunks):
            raw=(json.dumps(rows,indent=2,ensure_ascii=False)+'\n').encode()
            assert len(raw)<80000
            name=f'{key}{i}.json';(HERE/name).write_bytes(raw)
            pages.append({'file':name,'sha256':sha256(raw).hexdigest(),'rows':len(rows)})
        manifest[key+'_pages']=pages
    (HERE/'data.json').write_text(json.dumps(manifest,indent=2,ensure_ascii=False)+'\n')
