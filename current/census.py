"""Observe current Federal Register versions and compare exact edition identities.

An API status flag is source metadata. It is not a conclusion about the operation
of an individual provision. A fresh capture is explicit and never replaces the
historical archive or its earlier title-list receipts.
"""
import argparse
import csv
from datetime import datetime
from collections import Counter
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path
import re

from events.source import Collector, request
from events.titles import read as titles
from starts.run import load
from whole.pack import require

HERE = Path(__file__).resolve().parent
FIELDS = ('titleId', 'registerId', 'start', 'retrospectiveStart', 'end',
          'retrospectiveEnd', 'isCurrent', 'isLatest', 'registeredAt', 'status',
          'hasUnincorporatedAmendments')
BOOLS = ('isCurrent', 'isLatest', 'hasUnincorporatedAmendments')


def validate(row):
    require(set(row) == set(FIELDS), 'version schema changed')
    require(re.fullmatch(r'[A-Z][0-9]{4}[A-Z][0-9]{5}', row['titleId']), 'bad title ID')
    require(row['registerId'] is None or re.fullmatch(r'[A-Z][0-9]{4}[A-Z][0-9]{5}', row['registerId']), 'bad version ID')
    for field in BOOLS:
        require(type(row[field]) is bool, 'non-boolean version flag')
    require(row['status'] in ('InForce', 'Ceased', 'Repealed', 'NeverEffective'), 'unknown status')
    for field in ('start', 'retrospectiveStart', 'end', 'retrospectiveEnd', 'registeredAt'):
        value = row[field]
        require(value is None or isinstance(value, str) and re.fullmatch(r'\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?', value), 'unknown date format')
        if value is not None:
            datetime.fromisoformat(value)
    require(row['start'] is not None and row['retrospectiveStart'] is not None, 'missing version start')


def collect(reader, size=500):
    offset, total, rows, seen = 0, None, [], set()
    while total is None or offset < total:
        page = reader.read(f'versions{offset:06}', request('Versions',
            filter="isCurrent eq true and status eq 'InForce'", select=','.join(FIELDS),
            orderby='titleId', top=size, skip=offset, count='true'))
        require('@odata.nextLink' not in page, 'unexpected continuation')
        count = page['@odata.count']
        require(type(count) is int and count >= 0, 'bad count')
        if total is None:
            total = count
        require(count == total, 'version count changed during capture')
        require(0 < len(page['value']) <= size, 'empty or excessive page')
        for row in page['value']:
            validate(row)
            key = row['titleId']
            require(key not in seen and (not rows or key > rows[-1]['titleId']), 'duplicate or unordered title')
            seen.add(key)
            rows.append(row)
        reader.receipts[f'versions{offset:06}']['returned'] = len(page['value'])
        offset += size
    return rows, total


def encode(rows):
    output = StringIO(newline='')
    writer = csv.writer(output, delimiter='\t', lineterminator='\n')
    writer.writerow(FIELDS)
    for row in rows:
        validate(row)
        writer.writerow('-' if row[k] is None else str(int(row[k])) if k in BOOLS else row[k] for k in FIELDS)
    return output.getvalue().encode()


def decode(raw):
    records = csv.DictReader(StringIO(raw.decode()), delimiter='\t')
    require(tuple(records.fieldnames or ()) == FIELDS, 'changed fields')
    rows = []
    for item in records:
        require(None not in item and None not in item.values(), 'malformed row')
        row = {}
        for k, value in item.items():
            if k in BOOLS:
                require(value in ('0', '1'), 'bad flag')
                row[k] = value == '1'
            else:
                row[k] = None if value == '-' else value
        validate(row)
        rows.append(row)
    return rows


def assessment(row, archived):
    """Classify identifier observations. A matching ID does not check rectification bytes."""
    if not row['isCurrent'] or row['status'] != 'InForce':
        return 'filter_conflict'
    if row['registerId'] is None:
        return 'unregistered_current'
    if row['hasUnincorporatedAmendments']:
        return 'unincorporated_amendments'
    if not row['isLatest']:
        return 'current_not_latest'
    return 'register_id_present' if row['registerId'] in archived else 'register_id_absent'


def compare(rows, total):
    lists, _ = titles()
    groups = {key: group for group in ('Act', 'LegislativeInstrument', 'NotifiableInstrument') for key in lists[group]}
    archived = {x.split(':')[1] for x in load()[2] if x.startswith('federal')}
    known = set(groups)
    ids = [row['titleId'] for row in rows]
    require(ids == sorted(set(ids)), 'duplicate or unordered census')
    positives = {r['titleId'] for r in rows if r['isCurrent'] and r['status'] == 'InForce'}
    counts = {group: Counter() for group in (*sorted(set(groups.values())), 'outside_three_lists')}
    for row in rows:
        counts[groups.get(row['titleId'], 'outside_three_lists')][assessment(row, archived)] += 1
    return dict(reported=total, returned=len(rows), positive=len(positives),
                reported_gap=total-len(rows), listed_title_ids=len(known),
                listed_without_positive_current=sorted(known-positives),
                current_outside_three_lists=len(positives-known),
                outside_ids_sha256=sha256(('\n'.join(sorted(positives-known))+'\n').encode()).hexdigest(),
                assessments={k: dict(sorted(v.items())) for k,v in counts.items()})


def files(rows, record=False):
    hashes = {}
    for start in range(0, len(rows), 400):
        name = f'versions{start:06}.tsv'
        raw = encode(rows[start:start+400])
        if record:
            (HERE/name).write_bytes(raw)
        require((HERE/name).read_bytes() == raw, 'version ledger changed')
        hashes[name] = sha256(raw).hexdigest()
    return hashes


def read():
    meta = json.loads((HERE/'census.json').read_bytes())
    rows = []
    for name, digest in sorted(meta['files'].items()):
        raw = (HERE/name).read_bytes()
        require(sha256(raw).hexdigest() == digest, 'version digest changed')
        rows.extend(decode(raw))
    require(files(rows) == meta['files'], 'partition changed')
    require(compare(rows, meta['counts']['reported']) == meta['counts'], 'version comparison changed')
    return rows, meta


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--cache', type=Path)
    p.add_argument('--fetch', action='store_true')
    p.add_argument('--record', action='store_true')
    p.add_argument('--id', help='exact title or registered version ID')
    a = p.parse_args()
    require(a.cache or not (a.fetch or a.record), 'cache required')
    if a.cache:
        reader = Collector(a.cache, a.fetch)
        rows, total = collect(reader)
        meta = dict(sources=reader.receipts, files=files(rows, a.record), counts=compare(rows,total))
        if a.record:
            (HERE/'census.json').write_text(json.dumps(meta, indent=2, sort_keys=True)+'\n')
        require(read()[1] == meta, 'changed capture')
    rows,meta=read()
    if a.id:
        found=[r for r in rows if a.id in (r['titleId'],r['registerId'])]
        archived={k.split(':')[1] for k in load()[2] if k.startswith('federal')}
        print(json.dumps(dict(records=[dict(r,assessment=assessment(r,archived))for r in found],
              historical_rectification_and_text_equality='unverified',legal_operation='unassessed'),indent=2))
    else:
        result=meta['counts']
        print(json.dumps({k: (len(v) if isinstance(v, list) else v) for k,v in result.items()}, indent=2))
