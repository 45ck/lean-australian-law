"""Check original witnesses, OCR differences and conditional duration."""
import argparse
from datetime import date
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import re
import subprocess

from axiom_check import check
from whole.library import index, read_entry

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
GAS = 'sl-2022-0260'
AIR = 'sl-2018-0050'
ISSUES = {
    'sl-2001-0229': ('2001/3/2001-59', 1, 5),
    'sl-2001-0338': ('2001/5/2001-89', 1, 29),
    'sl-2015-0685': ('2015/10/2015-88', 3, 8),
    'sl-2016-0229': ('2016/5/2016-34', 36, 36),
    AIR: ('2018/2/2018-18', 4, 4)
}
EVENTS = json.loads((ROOT/'dates/events.json').read_bytes())
SAMPLE = json.loads((ROOT/'editions/results.json').read_bytes())['observations'][GAS]


def need(ok, message):
    if not ok:
        raise ValueError(message)


def digest(data):
    return sha256(data if isinstance(data, bytes) else data.encode()).hexdigest()


def collapse(t):
    return ' '.join(t.split())


def clauses(t, footer):
    text = collapse(t)
    start = '1 Name of Order'
    need(text.count(start) == 1 and text.count(footer) == 1, 'order boundaries')
    body = text[text.index(start):text.index(footer)].strip()
    need(body.endswith('is repealed.'), 'last clause missing')
    return body


def repair(text):
    # Explicit observed OCR edits only. No fuzzy replacement of dates or amounts.
    words = collapse(text)
    for old, new in [("Excellency's", 'Excellency’s'), ('/nterpretation', 'Interpretation'),
                     ('(a) _ to', '(a) to'), ('(1) | The', '(1) The'), ('(2) | The', '(2) The')]:
        need(words.count(old) == 1, 'OCR marker changed')
        words = words.replace(old, new)
    for i, heading in enumerate(['Name of Proclamation', 'Commencement', 'Definitions',
                                 'Grounds for Proclamation', 'Declaration of essential service',
                                 'Duration of Proclamation'], 1):
        need(words.count(heading) == 1, 'clause marker changed')
        words = words.replace(heading, f'{i} {heading}')
    return words


def compare(archive, witness):
    # Distinct shared 12-word windows. A window ignores punctuation and case.
    def windows(text):
        words = re.findall('[a-z0-9]+', text.lower())
        return {tuple(words[i:i+12]) for i in range(len(words)-11)}
    a, b = windows(archive), windows(witness)
    need(a & b, 'no matching windows')
    return dict(archive=len(a), witness=len(b), shared=len(a & b))


def replay(books, cache, fetch, pins, references=None):
    with (books/'books.dat').open('rb') as stream:
        texts = {e['id'].split('/')[-1]: read_entry(stream, e) for e in index(books)
                 if e['id'].startswith('nsw_legislation:2025-03-10/') and e['id'].split('/')[-1] in EVENTS}
    need(set(texts) == set(EVENTS) and len(texts) == 70, 'cohort')
    for key, value in texts.items():
        need(EVENTS[key]['upstream_date'] is None and digest(value) == EVENTS[key]['text_sha256'], key)
    rows = {}
    if fetch:
        cache.mkdir(parents=True, exist_ok=True)
    for key, (issue, start, end) in ISSUES.items():
        url = f'https://gazette.nsw.gov.au/gazette/{issue}.pdf'
        pdf = cache / (issue.split('/')[-1] + '.pdf')
        if fetch and not pdf.exists():
            data = subprocess.check_output(['curl','-fsSL','--max-time','90',url])
            need(digest(data) == pins[key]['pdf_sha256'], 'changed Gazette download')
            pdf.write_bytes(data)
        h = digest(pdf.read_bytes())
        if pins:
            need(h == pins[key]['pdf_sha256'], 'different Gazette')
        raw = subprocess.check_output(['pdftotext','-layout','-f',str(start),'-l',str(end),str(pdf),'-'])
        source = collapse(raw.decode())
        if key == AIR:
            source = clauses(source, '[n2018-485]')
            need(clauses(texts[key], 'Published Gazette') == source, 'order text changed')
        rows[key] = dict(url=url, pages=[start,end], pdf_sha256=h,
                         witness_sha256=digest(source), windows=compare(texts[key], source))
    gas = repair(texts[GAS])
    # Full first and second page transcription compared after whitespace collapse.
    optional = cache / (GAS+'.txt')
    if optional.exists():
        need(collapse(optional.read_text()) == gas, 'as-made transcription differs')
    need('continues in force for 30 days from the day on which it commences, unless sooner revoked.' in gas,
         'duration changed')
    result = dict(checked=len(texts), gazettes=rows, asmade_sha256=digest(gas), asmade_url=SAMPLE['original'])
    if references:
        observations = json.loads((ROOT/'editions/results.json').read_bytes())['observations']
        complete = {}
        for key, obs in observations.items():
            if not obs.get('original'):
                continue
            ref = json.loads((references/('web'+key+'.json')).read_bytes())
            need(ref['url']==obs['original'] and ref['key']==key, 'wrong as-made record')
            if len(ref['lines']) != ref['total']:
                continue
            need(list(map(int,ref['lines'])) == list(range(ref['total'])), 'line sequence')
            source = collapse(' '.join(ref['lines'].values()))
            if key == GAS:
                need(source == gas, 'as-made transcription differs')
            complete[key] = dict(url=ref['url'], lines=ref['total'], sha256=digest(source),
                                 windows=compare(texts[key],source))
        result['complete_line_sets'] = complete
    return result


def outcome(start, days, query, reading, revoked):
    if days not in range(1,31):
        return '?'
    # Evaluate all completions of the disputed assumptions.
    answers = {query in range(start, start + days + extra) and not rev
               for extra in ([0,1] if reading is None else [reading])
               for rev in ([True,False] if revoked is None else [revoked])}
    return 'Y' if answers == {True} else 'N' if answers == {False} else '?'


def prove():
    stamp = EVENTS[GAS]
    need(stamp['event']=='legislation_website_publication' and stamp['upstream_date'] is None, 'wrong event')
    need(SAMPLE['rules'][0][:3] == ['Proclamation','publication',stamp['day']], 'wrong start')
    s, c = [date.fromisoformat(stamp[k]).toordinal() for k in ('day','locator')]
    cmd = ['lake','env','lean','--run','provenance/Duration.lean',str(s),str(c)]
    result = subprocess.check_output(cmd, text=True, cwd=ROOT)
    names = re.findall(r'^#print axioms (\S+)$', (HERE/'Duration.lean').read_text(), re.M)
    ax = check(result,names)
    pts = product(range(32),[*range(s-1,s+33),c],[0,1,None],[None,False,True])
    expected = [f'{d}\t{q}\t{outcome(s,d,q,r,v)}' for d,q,r,v in pts]
    need(expected == [x for x in result.splitlines() if '\t' in x], 'duration disagreement')
    need(outcome(s,30,c,None,None)=='N', 'collector date treated as live')
    return dict(axioms=ax, queries=len(expected), days_after_publication=c-s,
                results_sha256=digest('\n'.join(expected)))


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--books', type=Path)
    p.add_argument('--cache', type=Path, default=HERE/'.cache')
    p.add_argument('--references', type=Path)
    p.add_argument('--fetch', action='store_true')
    args = p.parse_args()
    if (args.fetch or args.references) and not args.books:
        p.error('--fetch and --references require --books')
    receipt = json.loads((HERE/'evidence.json').read_bytes())
    if args.books:
        if not args.references:
            receipt['sources'].pop('complete_line_sets')
        need(replay(args.books,args.cache,args.fetch,receipt['sources']['gazettes'],args.references) == receipt['sources'],
             'source comparison drift')
        print('70 archived texts and 5 Gazette comparisons checked')
    proof = prove()
    need(proof == receipt['duration'], 'proof drift')
    print(len(proof['axioms']), 'declarations checked,', proof['queries'], 'duration queries agreed')
