"""Recognise narrow commencement clauses. Preserve a reason for every abstention."""
import argparse
from collections import Counter, defaultdict
from datetime import date
from hashlib import sha256
import json
from pathlib import Path
import re
from whole.library import index, read_entry
from whole.pack import require

HERE = Path(__file__).resolve().parent
HEAD = re.compile(r"^[ \t]*(?:2\.?|1\.2)[ \t]+commencement[ \t]*\r?$", re.M | re.I)
NEXT = re.compile(r"^[ \t]*(?:(?:2[A-Z]|3\.?|1\.3|Part [2-9]|Division [2-9]|Schedule [0-9]+)\s+[A-Za-z]|Note(?:—|:|\s*\n))", re.M)
MONTHS = "january february march april may june july august september october november december".split()
STAMP = r"[0-9]{1,2} [a-z]+ [0-9]{4}"
FAMILY = r"(?:this (?:act|instrument|regulation|rule|order|determination|policy|proclamation|notice|direction|plan|declaration|code|standard|exemption|by-law)|these (?:rules|regulations|standards|guidelines))"
DIRECT = re.compile(r"("+FAMILY+r") (?:shall commence|commences?) (.+)\.")
TABLE = re.compile(
    r"\(1\) (?:each|any) provision of this (act|instrument) specified in column 1 of the table "
    r"commences, or is taken to have commenced, in accordance with column 2 of the table\. "
    r"any other statement in column 2 has effect according to its terms\. "
    r"commencement information column 1 column 2 column 3 provisions commencement date/details "
    r"1\. the whole of this \1 (.+?)\.(?: ("+STAMP+r"))?")
RELATIVE = {
    "assent": r"(?:on (?:the date of assent(?: to this act)?|the day (?:on which )?(?:it|this act) receives the royal assent)|on (?:the date of )?royal assent)",
    "assent1": r"on the day after (?:the day (?:on which )?)?(?:it|this act) receives the royal assent",
    "registration": r"(?:on|upon) (?:(?:the day (?:on which )?)?(?:it|this instrument) is registered|(?:the date of )?registration)(?: on the federal register of (?:legislation|legislative instruments))?",
    "registration1": r"(?:on|at the start of) the day after (?:(?:the day (?:on which )?)?(?:it|this instrument) is registered|registration)(?: on the federal register of (?:legislation|legislative instruments))?",
    "publication": r"on the day (?:on which )?it is published on the nsw legislation website",
    "making": r"on the day (?:on which )?it is made",
    "appointment": r"on a day to be (?:appointed|fixed) by proclamation",
    "portions": r"on a day or days to be (?:appointed|fixed) by proclamation",
}
REGION = {"assent":"CP NP", "assent1":"CP NP", "registration":"CS", "registration1":"CS",
          "publication":"NS", "appointment":"CP NP", "portions":"CP NP", "making":"CS NS"}


def stamp(s):
    day, month, year = s.split()
    return date(int(year), MONTHS.index(month)+1, int(day)).toordinal()


def translate(sentence, scope):
    s = " ".join(sentence.casefold().split())
    table = TABLE.fullmatch(s) if scope[0] == "C" else None
    direct = DIRECT.fullmatch(s)
    if table:
        subject = "this " + table[1]
        text = "on "+table[2]
        source = "table"
    elif direct:
        subject, text = direct.groups()
        source = "clause"
    else:
        return None
    if (subject == "this act") != (scope[1] == "P"):
        return None
    if table and table[3]:
        try:
            stamp(table[3])
        except ValueError:
            return None
    fixed = re.fullmatch(r"on ("+STAMP+r")( and is required to be published on the nsw legislation website)?", text)
    if fixed:
        if fixed[2] and scope != "NS":
            return None
        try:
            d = stamp(fixed[1])
        except ValueError:
            return None
        if table and table[3] and table[3] != fixed[1]:
            return None
        return source, "fixedPublication" if fixed[2] else "fixed", d
    for kind, pattern in RELATIVE.items():
        if scope in REGION[kind].split() and re.fullmatch(pattern,text):
            return source, kind, 0
    return None


def classify(body, scope):
    # Find start headings anywhere, including after a long contents list.
    # A second substantive candidate prevents a uniqueness claim.
    found = []
    for m in HEAD.finditer(body):
        end = NEXT.search(body, m.end(), m.end()+4000)
        segment = body[m.end():end.start() if end else m.end()+4000]
        clean = segment.strip()
        if not clean:
            continue
        if not end and m.end()+4000 < len(body):
            return "unbounded", None
        found.append((m.start(), m.end()+len(segment.rstrip()), clean))
    if len(found) != 1:
        return "multiple" if found else "no_body", None
    start, end, statement = found[0]
    rule = translate(statement, scope)
    if not rule:
        return "unsupported", None
    return "candidate", (*rule,start,end)


def scan(folder):
    rows = index(folder)
    totals, kinds = defaultdict(Counter), defaultdict(Counter)
    digest = sha256()
    output = []
    evidence = Counter()
    with (folder / "books.dat").open("rb") as f:
        for i,r in enumerate(rows):
            if i % 5000 == 0:
                print(i, flush=True)
            scope = r["jurisdiction"]+r["kind"]
            body = read_entry(f,r)
            status, result = classify(body, scope)
            totals[scope][status] += 1
            digest.update(f"{i} {r['id']} {r['sha256']} {status}\n".encode())
            if result:
                method, kind, d, start, end = result
                kinds[scope][kind] += 1
                fragment = body[start:end].encode()
                digest.update(sha256(fragment).digest())
                assent = 0
                note = 0
                if scope == "CP" and kind in ("assent", "assent1"):
                    marks = re.findall(r"(?mi)^\s*\[assented to ("+STAMP+r")\]\s*$",body[:start])
                    if len(marks) == 1:
                        try:
                            assent = stamp(marks[0].casefold())
                        except ValueError:
                            pass
                    if assent:
                        evidence["assent"] += 1
                        if method == "table":
                            data = TABLE.fullmatch(" ".join(body[body.index("\n",start):end].casefold().split()))
                            if data and data[3]:
                                note = stamp(data[3])
                                evidence["agree" if assent+int(kind=="assent1")==note else "disagree"] += 1
                output.append(f"{i} {method} {kind} {d} {start} {end} {assent} {note}\n")
    data = "".join(output).encode()
    return data, dict(corroboration=evidence, checked=len(rows), candidates=len(output), classifications=totals, rules=kinds,
                      source_audit_sha256=digest.hexdigest(), records_sha256=sha256(data).hexdigest())


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder",type=Path)
    p.add_argument("--record",action="store_true")
    a = p.parse_args()
    data, report = scan(a.folder)
    lines = data.splitlines(keepends=True)
    entries = [(f"entries{i//1500}.txt",b"".join(lines[i:i+1500])) for i in range(0,len(lines),1500)]
    report["pages"] = len(entries)
    for name,content in entries + [("coverage.json",(json.dumps(report,sort_keys=True,indent=2)+"\n").encode())]:
        path = HERE/name
        if a.record:
            path.write_bytes(content)
        require(path.read_bytes()==content,"commencement scan drift")
    print(report)


if __name__=="__main__":
    main()
