"""Compare starts and express repeal boundaries for the same historical edition."""
from argparse import ArgumentParser
from collections import Counter
from datetime import date, timedelta
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import json, re, subprocess

from axiom_check import check
from events.bindings import facts, evaluate
from starts.run import load
from whole.pack import require
from .extract import HERE, extract

LEAN = HERE/'Edge.lean'
LEDGER = HERE/'clauses.tsv'
ONE = timedelta(days=1)


def entries(raw, keys):
    prev = -1
    for line in raw.decode().splitlines():
        i,key,k,day,a,b,h = line.split('\t')
        i = int(i)
        require(prev < i < len(keys) and keys[i].split(':',1)[1] == key, 'edition binding')
        require(0 <= int(a) < int(b) and re.fullmatch('[0-9a-f]{64}',h), 'invalid span')
        require(k in ('start','end','on'), 'bad boundary')
        prev = i
        yield i, key, k, date.fromisoformat(day)


def trial(i,k,d,s,q):
    def ord(day):
        return str(day.toordinal()) if day else '-'
    edge = {'start':d, 'end':d+ONE, 'on':None}[k]
    if not edge or not s:
        label = 'unknown'
    elif s >= edge:
        label = 'conflict'
    elif q < s:
        label = 'earlier'
    elif q <= (d if k=='end' else d-ONE):
        label = 'inside'
    else:
        label = 'later'
    return f'{i} {k} {ord(d)} {ord(s)} {ord(q)}', f'{i} {ord(edge)} {label}'


def execute(lines,model=None):
    (HERE/'.cache').mkdir(exist_ok=True)
    with TemporaryDirectory(dir=HERE/'.cache') as tmp:
        path=LEAN
        if model is not None:
            path=Path(tmp)/'Edge.lean'
            path.write_text(model)
        return subprocess.check_output(['lake','env','lean','--run',str(path)],cwd=HERE.parent,
                                       input=''.join(x+'\n' for x in lines),text=True)


def audit():
    text = LEAN.read_text()
    names = ['Repeal.'+n for n in re.findall(r'^theorem (\w+)',text,re.M)]
    (HERE/'.cache').mkdir(exist_ok=True)
    with TemporaryDirectory(dir=HERE/'.cache') as tmp:
        p = Path(tmp)/'Audit.lean'
        p.write_text(text+''.join('#print axioms '+n+'\n' for n in names))
        return check(subprocess.check_output(['lake','env','lean',str(p)],cwd=HERE.parent,text=True),names)


def main():
    p=ArgumentParser(description=__doc__)
    p.add_argument('--books',type=Path)
    p.add_argument('--record',action='store_true')
    p.add_argument('--query',nargs=2,metavar=('KEY','DAY'))
    args=p.parse_args()
    raw=LEDGER.read_bytes()
    if args.books:
        require(extract(args.books)==raw, 'archive replay failed')
    _,rows,keys=load()
    events=facts(rows,keys)
    cases=[]
    counts=Counter()
    types=Counter()
    joined=[]
    question=None
    for i,key,k,d in entries(raw,keys):
        s,why=evaluate(rows.get(i),events[i])
        types[k]+=1
        counts[why]+=1
        if s and k!='on':
            joined.append(key)
        if args.query and key==args.query[0]:
            question=(key,k,d,s,why,trial(i,k,d,s,date.fromisoformat(args.query[1])))
        # Real joined query, absent input, hypothetical earlier and reversed starts.
        for start in (s,None,d-ONE,d,d+ONE):
            for query in (d-ONE,d,d+ONE):
                cases.append(trial(i,k,d,start,query))
        if s:
            for query in (s-ONE,s,s+ONE):
                cases.append(trial(i,k,d,s,query))
    output=execute([q for q,_ in cases])
    for (question_line,want),got in zip(cases,output.splitlines(),strict=True):
        require(got==want,f'{question_line}: expected {want}, got {got}')
    receipt=dict(archive_records=len(keys),boundaries=dict(types),starts=dict(counts),
                 paired=len(joined),comparisons=len(cases),axioms=audit(),
                 ledger_sha256=sha256(raw).hexdigest(),lean_sha256=sha256(LEAN.read_bytes()).hexdigest(),
                 inputs_sha256=sha256('\n'.join(q for q,_ in cases).encode()).hexdigest(),
                 outputs_sha256=sha256(output.encode()).hexdigest())
    pin=HERE/'receipt.json'
    if args.record:
        pin.write_text(json.dumps(receipt,indent=2,sort_keys=True)+'\n')
    require(receipt==json.loads(pin.read_bytes()),'receipt changed')
    print(dict(types), len(joined),'paired,',len(cases),'comparisons')
    if args.query:
        require(question is not None,'no accepted clause')
        key,k,d,s,why,(line,expected)=question
        answer=execute([line]).strip()
        require(answer==expected,'query disagreement')
        print(key,'start',s,why,'repeal wording',k,d,'conditional position',answer.split()[-1])


if __name__=='__main__':
    main()
