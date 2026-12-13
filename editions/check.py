"""Keep observed editions, collected text and commencement candidates separate."""
from collections import Counter
from datetime import date, datetime
from hashlib import sha256
import argparse
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
EVENTS = json.loads((HERE.parent/'dates/events.json').read_bytes())
ANCHOR = 96


def need(ok, msg):
    if not ok:
        raise ValueError(msg)


def digest(data):
    return sha256(data.encode()).hexdigest()


def compact(t):
    return re.sub('[^a-z0-9]', '', t.lower())


def locate(text, reference):
    # Three disjoint ranges. At most one unique exact match per range.
    ref = compact(reference)
    law = compact(text)
    selected = []
    for start in range(0,len(ref)-ANCHOR+1,19):
        piece = ref[start:start+ANCHOR]
        at = law.find(piece)
        if at < 0 or law.find(piece,at+1) >= 0:
            continue
        bucket = at*3//len(law)
        if any(b==bucket or abs(a-at)<ANCHOR for b,a,_ in selected):
            continue
        selected.append((bucket,at,digest(piece)))
        if len(selected)==3:
            break
    return [[x,y] for _,x,y in sorted(selected)]


def reference_text(data):
    return ' '.join(data['lines'].values())


def day(t):
    return datetime.strptime(t,'%d %B %Y').date().isoformat()


def candidates(text, event, corrections):
    # Dates stated on the face of the captured instrument. No inference of current effect.
    t = ' '.join(text.split())
    out = []
    partial = 'Schedule 2 commences on the date of assent to this Act.'
    if partial in t and event['event']=='assent':
        out.append(['Schedule 2','assent',event['day'],t.index(partial),len(partial)])
    split = re.search(r'Except as provided by subclause \(2\), this Order commences on (\d+ \w+ \d+) .*?The following provisions commence on \| April 2022— \(a\) Schedule 2, clause 4, \(b\) Schedule 3, \(c\) Schedule 4\[2\]\.',t)
    if split and corrections:
        need(corrections['date']=='2022-04-01','wrong split date')
        out.extend([['Order remainder','stated',day(split[1]),split.start(),len(split[0])],
                    ['Sch 2 cl 4, Sch 3, Sch 4[2]','corrected',corrections['date'],split.start(),len(split[0])]])
    rx = r"This (Plan|Act|Regulation|Order|Notice|Policy|By-law|Proclamation|Code) (?:commences|takes effect) (?:on )?([^.]*)\."
    for m in re.finditer(rx,t):
        who, phrase = m.groups()
        if 'in accordance with clause 3 of Schedule' in phrase:
            continue  # explanatory note, prefer operative clause
        method = None
        if phrase.startswith('the day') and 'it is published' in phrase:
            gazette = 'Gazette' in phrase
            kind = 'gazette_publication' if gazette else 'legislation_website_publication'
            need(event['event']==kind,'wrong publication type')
            stamp,method = event['day'],'publication'
        elif phrase=='the date of assent to this Act':
            need(event['event']=='assent','wrong assent')
            stamp,method = event['day'],'assent'
        else:
            fixed = re.match(r'(?:the (?:day of )?)?(\d{1,2}|\|)(th|"*) (\w+),? (\d{4})\b',phrase)
            if not fixed:
                continue
            n,suffix,month,year = fixed.groups()
            if n=='|' or '"' in suffix:
                if not corrections:
                    continue
                stamp = corrections['date']
                parsed = date.fromisoformat(stamp)
                need(parsed.strftime('%B %Y')==month+' '+year and
                     parsed.day==int(n if n!='|' else '1'), 'OCR correction fails')
                method = 'corrected'
            else:
                stamp,method = day(f'{n} {month} {year}'),'stated'
            if 'whichever is the later' in phrase:
                need(event['event']=='legislation_website_publication','missing publication')
                stamp,method = max(stamp,event['day']),'later'
        out.append([who,method,stamp,m.start(),len(m[0])])
    return out


def verify(rows, comps, texts=None, refs=None):
    need(set(rows)==set(EVENTS),'bad cohort')
    counts=Counter()
    for key,r in rows.items():
        need(EVENTS[key]['upstream_date'] is None and 'compilation' not in r,'date substitution')
        stem = re.sub(r'-0*(\d+)$',r'-\1',key)
        src = r.get('original')
        if src:
            need(src=='https://legislation.nsw.gov.au/view/pdf/asmade/'+stem,'wrong original')
            need(r['anchors'],'empty source match')
            counts['originals']+=1
            counts['anchors']+=len(r['anchors'])
        for url,stamp in comps.get(key,[]):
            need(re.fullmatch(r'https://(?:www\.)?legislation\.nsw\.gov\.au/file/'+stem[3:]+
                              r'(?:(?:-|(?:%20)+)\d{8})?\.pdf',url),'wrong version link '+url)
            date.fromisoformat(stamp)
            counts['external']+=1
        correction=r.get('ocr')
        if correction:
            need(correction['url'] in [src]+[x[0] for x in comps.get(key,[])],'uncited OCR')
            counts['corrected_records']+=1
        counts['with_clause']+=bool(r['rules'])
        counts['clauses']+=len(r['rules'])
        if texts is not None:
            text=texts[key]
            need(digest(text)==EVENTS[key]['text_sha256'],'different source text')
            need(candidates(text,EVENTS[key],correction)==r['rules'],'commencement drift')
            if src:
                norm=compact(text)
                for start,hashval in r['anchors']:
                    need(digest(norm[start:start+ANCHOR])==hashval,'anchor changed')
                if refs:
                    data=json.loads((refs/('web'+key+'.json')).read_bytes())
                    need(data['url']==src and locate(text,reference_text(data))==r['anchors'],'reference drift')
    need(set(comps)<=set(rows),'out-of-scope reference')
    return dict(counts,with_external=len(comps),inputs=len(rows))


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--books',type=Path)
    p.add_argument('--references',type=Path)
    opt=p.parse_args()
    if opt.references and not opt.books:
        p.error('--references requires --books')
    texts=None
    if opt.books:
        from whole.library import index,read_entry
        with (opt.books/'books.dat').open('rb') as f:
            texts={e['id'].split('/')[-1]:read_entry(f,e) for e in index(opt.books)
                   if e['id'].startswith('nsw_legislation:2025-03-10/') and e['id'].split('/')[-1] in EVENTS}
    pin=json.loads((HERE/'results.json').read_bytes())
    result=verify(pin['observations'],pin['external'],texts,opt.references)
    need(result==pin['summary'],'summary drift')
    print(result)
