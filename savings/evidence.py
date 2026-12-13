"""Recheck selected amendment text against the archive and two official extracts."""
from hashlib import sha256
import json
from pathlib import Path
import re

from whole.library import index, read_entry

HERE = Path(__file__).resolve().parent
VERSION = 'nsw_legislation:2024-12-13/act-2010-042'
UNITS = ['s41(1A)', 's41(2)', 'Sch2.32', 'Sch2.33', 'Sch2.34', 'Sch2.35', 'Sch2.36']


def digest(text):
    # Preserve punctuation, case and every word. Normalise whitespace only.
    return sha256(" ".join(text.split()).encode()).hexdigest()


def extract(body):
    def pos(needle, after=0):
        idx = body.index(needle, after)
        if body.find(needle, idx+1) != -1:
            raise ValueError('ambiguous marker ' + needle)
        return idx
    a = pos("\n41 Rent increases\n")
    b = pos("\n42 (Repealed)\n", a)
    rent = body[a:b]
    c = pos("\nPart 10 Provisions consequent on enactment of Residential Tenancies Amendment Act 2024", b)
    d = pos("\nSchedule 3 (Repealed)", c)
    clauses = list(re.finditer(r'^([0-9]+) ', body[c:d], re.M))
    if [int(m[1]) for m in clauses] != list(range(32, 37)):
        raise ValueError('clause numbering')
    spans = [(a + rent.index('(1A)'), a + rent.index('(1B) (Repealed)')),
             (a + rent.index('(2) A residential'), a + rent.index('(3) A rent'))]
    for i, m in enumerate(clauses):
        spans.append((c+m.end(), c+clauses[i+1].start() if i < 4 else d))
    return dict(zip(UNITS, [dict(start=l, end=r, sha256=digest(body[l:r])) for l,r in spans], strict=True))


def verify_samples(samples, units):
    for label in ('instruction', 'consolidation'):
        selected = samples[label]
        if not isinstance(selected, list) or len(selected) != len(UNITS):
            raise ValueError(label + ' sample count')
        for unit, passage in zip(UNITS, selected):
            if units[unit]['sha256'] != digest(passage):
                raise ValueError('wording mismatch ' + label + ' ' + unit)
    return digest(samples['former42'])


def record(folder, samples):
    rows = index(folder)
    [row] = [r for r in rows if r['id'] == VERSION]
    with (folder/'books.dat').open('rb') as stream:
        units = extract(read_entry(stream, row))
    old = verify_samples(samples, units)
    return dict(edition=VERSION, archive_sha256=row['sha256'], units=units, former42_sha256=old)


def replay(books=None, samples=None):
    source = json.loads((HERE/'passages.json').read_bytes())
    if source['edition'] != VERSION or set(source['units']) != set(UNITS):
        raise ValueError('version or units')
    if books:
        [row] = [r for r in index(books) if r['id'] == VERSION]
        with (books/'books.dat').open('rb') as stream:
            units = extract(read_entry(stream, row))
        if row['sha256'] != source['archive_sha256'] or units != source['units']:
            raise ValueError('archive mismatch')
    if samples:
        if verify_samples(json.loads(samples.read_bytes()), source['units']) != source['former42_sha256']:
            raise ValueError('old s42 text mismatch')
