"""Accept one unqualified date only inside a closed original-legislation block."""
from datetime import date
import re


def uniform_date(text, instrument):
    match=re.fullmatch(r'act-(\d{4})-(\d+)',instrument)
    if not match:return None
    start=text.find('Original legislation')
    stop=text.find('Amending legislation',start+1)
    if start<0 or stop<0 or stop<=start:return None
    original=text[start:stop]
    year,number=match.groups()
    if not re.search(r'Act\s+'+year+r'\s+No\s+0*'+str(int(number))+r'\b',original):return None
    if len(re.findall(r'\bDate of commencement\b',original))!=1:return None
    event=re.search(r'\bDate of commencement,\s*(\d{1,2}\.\d{1,2}\.\d{4}),\s*sec\s+\d',original)
    if not event:return None
    if re.search(r'\b(?:except(?:ed)?|remainder|uncommenced)\b',original[event.start():],re.I):return None
    d,m,y=map(int,event[1].split('.'))
    try:day=date(y,m,d).isoformat()
    except ValueError:return None
    a,b=event.span(1)
    return {'day':day,'anchor':event[1],'span':[start+a,start+b],'scope_span':[start+event.start(),stop]}
