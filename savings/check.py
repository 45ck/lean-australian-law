"""Check the 24 item starts and compare Lean to a completion-based decision table."""
import argparse
from datetime import date
from hashlib import sha256
from itertools import product, zip_longest
import json
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

from axiom_check import check
from .evidence import HERE, replay

SOURCE = HERE/'Tenancies.lean'
F = (None, False, True)
DAYS = tuple(date.fromisoformat(d) for d in (
    '20241030','20241031','20241101','20241212','20241213','20241214',
    '20250402','20250518','20250519','20250520','20250630','20250701',
    '20250702','20250930','20251001'))
STARTS = {'20241031': {5,7,20,21}, '20241213': {8,24}, '20250701': {22},
          '20250519': {1,2,3,4,6,*range(9,20),23}}
DEC = date(2024,12,13)
MAY = date(2025,5,19)
END = date(2025,9,30)


def supervaluate(fn, *facts):
    # Include all Boolean refinements. Return a definite answer only on unanimity.
    cases = product(*[(True,False) if b is None else (b,) for b in facts])
    columns = zip(*(fn(*args) for args in cases))
    return ''.join('1' if all(c) else '0' if not any(c) else '?' for c in columns)


def rent(d, entry, kind, fixed, details):
    if not DEC <= d <= END or (entry and entry > d):
        return '-'
    before = entry < DEC if entry else None
    short = None if kind == 'unknown' else kind == 'short'
    def route(old, under_two, during, specified):
        if under_two and old:
            return False, True, True, during and not specified
        return True, False, False, False
    return supervaluate(route, before, short, fixed, details)


def notice(d, served, old_sections):
    if not MAY <= d <= END or (served and served > d):
        return '-'
    if served is None:
        return '0??' if old_sections is False else '???'
    if served >= MAY:
        return '000'
    return {False:'011', True:'111', None:'?11'}[old_sections]


def oracle():
    for item in range(26):
        hits = [key for key, group in STARTS.items() if item in group]
        if len(hits) != int(1 <= item <= 24):
            raise ValueError('bad schedule partition')
        yield ('item',item), (hits or ['0'])[0]
    for d in DAYS:
        for e in (None, *DAYS):
            for t, a, b in product(('periodic','short','long','unknown'), F, F):
                yield ('rent', d, e, t, a, b), rent(d, e, t, a, b)
            for basis in F:
                yield ('notice', d, e, basis), notice(d, e, basis)
        for consent in F:
            yield ('terms', d, consent), ('11'+{False:'0',True:'1',None:'?'}[consent] if MAY <= d <= END else '-')
    for facts in product(F,repeat=6):
        yield ('merge', *facts), supervaluate(lambda x,*rest: (not x and all(rest),), *facts)


def compare(lines):
    totals = {}
    for pair, actual in zip_longest(oracle(), lines):
        if pair is None:
            raise ValueError('unexpected result')
        key, expected = pair
        if actual != expected:
            raise ValueError(f'{key} expected {expected}, got {actual}')
        k = key[0]
        totals[k] = totals.get(k,0) + 1
    return totals


def run(text, driver=False):
    (HERE/'.cache').mkdir(exist_ok=True)
    with TemporaryDirectory(dir=HERE/'.cache') as tmp:
        src = Path(tmp)/'Run.lean'
        src.write_text(text)
        args = ['lake','env','lean'] + (['--run'] if driver else []) + [str(src)]
        return subprocess.check_output(args,cwd=HERE.parent,text=True)


def verify():
    text = SOURCE.read_text()
    names = ['Tenancies.'+name for name in re.findall(r'^theorem (\w+)',text,re.M)]
    audit = run(text + ''.join('#print axioms '+n+'\n' for n in names))
    axioms = check(audit,names)
    raw = run(text,True)
    totals = compare(raw.splitlines())
    return dict(axioms=axioms, rows=totals, outputs=sum(totals.values()),
                sha256=sha256(raw.encode()).hexdigest(),
                source_sha256=sha256(SOURCE.read_bytes()).hexdigest(),
                passages_sha256=sha256((HERE/'passages.json').read_bytes()).hexdigest())


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--books',type=Path)
    p.add_argument('--samples',type=Path)
    p.add_argument('--record',action='store_true')
    args = p.parse_args()
    replay(args.books, args.samples)
    receipt = verify()
    path = HERE/'receipt.json'
    if args.record:
        path.write_text(json.dumps(receipt,sort_keys=True,indent=2)+'\n')
    if receipt != json.loads(path.read_bytes()):
        raise ValueError('tenancy receipt changed')
    print(receipt['outputs'], 'tenancy outputs agreed,', len(receipt['axioms']), 'proofs audited')
    if args.books:
        print('Archive spans verified')
    if args.samples:
        print('Official passage fingerprints verified')


if __name__ == '__main__':
    main()
