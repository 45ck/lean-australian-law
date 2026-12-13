"""Identify complete lines only. Keep bare 'on' distinct from explicit day edges."""
from datetime import date
from hashlib import sha256
from pathlib import Path
import re

from whole.library import index, read_entry

HERE = Path(__file__).resolve().parent
MONTHS = 'January February March April May June July August September October November December'.split()
PATTERN = re.compile(
    r'^[ \t]*(?:\([1-9][0-9]*\)[ \t]+)?'
    r'(This (?:[Ii]nstrument|Act|Regulation|[Dd]etermination|[Oo]rder) is repealed '
    r'(?:at the (start|end) of (?:the day (?:that is )?)?|(on) )'
    r'([1-9][0-9]?) ([A-Z][a-z]+) ([1-9][0-9]{3})\.)[ \t]*$', re.M)


def parse(body):
    if 'is repealed' not in body:
        return []
    matches = []
    for m in PATTERN.finditer(body):
        try:
            d = date(int(m[6]), MONTHS.index(m[5])+1, int(m[4]))
        except ValueError:
            continue
        matches.append((m[2] or m[3], d.isoformat(), *m.span(1), sha256(m[1].encode()).hexdigest()))
    return matches


def extract(folder, inspect=None):
    rows = []
    with (folder/'books.dat').open('rb') as f:
        for i, item in enumerate(index(folder)):
            body = read_entry(f, item)
            for row in parse(body):
                if inspect:
                    inspect(i,item,body,row)
                rows.append((i,item['id'].split(':',1)[1], *row))
    return ''.join('\t'.join(map(str,r))+'\n' for r in rows).encode()


if __name__ == '__main__':
    import sys
    (HERE/'clauses.tsv').write_bytes(extract(Path(sys.argv[1])))
