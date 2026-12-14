"""Execute expressions in Lean and compare against a separate date calculation."""
from argparse import ArgumentParser
from datetime import date, timedelta
from hashlib import sha256
from itertools import product, zip_longest
import json
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

from axiom_check import check
from whole.pack import require

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
PIN = HERE/"evidence.json"
EVENTS = {"assent","registration","publication","making","appointment"}


def catalogue():
    rows = []
    for path in sorted((ROOT/"LexAustralis/Catalogue").glob("P*.lean"), key=lambda p:int(p.stem[1:])):
        for row in path.read_text().split('"')[1].splitlines():
            key = row.split()[0]
            prefix = {"C":"federal_register_of_legislation:", "N":"nsw_legislation:"}[key[0]]
            rows.append(prefix+key[2:])
    require(len(set(rows)) == len(rows), "duplicate id")
    return rows


def load():
    report = json.loads((HERE/"coverage.json").read_bytes())
    data = b"".join((HERE/f"entries{i}.txt").read_bytes() for i in range(report["pages"]))
    require(sha256(data).hexdigest() == report["records_sha256"], "changed program")
    rows = {}
    for line in data.decode().splitlines():
        i,m,k,d,a,b,r,n = line.split()
        require(int(a)<int(b) and int(i) not in rows, "span or ordinal")
        rows[int(i)] = (m,k,int(d),int(a),int(b),int(r),int(n))
    require(len(rows) == report["candidates"], "program size")
    keys = catalogue()
    require(len(keys) == report["checked"] and min(rows)>=0 and max(rows)<len(keys), "catalogue size")
    return data, rows, keys


def scenarios(rows, count):
    for i in range(count):
        if i not in rows:
            yield f"{i} - {i}:assent:1:-", None
            continue
        m,k,d,a,b,r,n = rows[i]
        fixed = k in ("fixed", "fixedPublication")
        event = "appointment" if k == "portions" else "registration" if fixed else k.rstrip("1")
        part = "8" if k=="portions" else "-"
        base = date.fromordinal(r) if r else date(2024,2,28)
        start = d if fixed else (base + timedelta(days=int(k.endswith("1")))).toordinal()
        if n:
            require(n==start, f"non-operative table date differs for record {i}")
        t = base.toordinal()
        prefix = f"{i} {part}"
        ok = f"{i}:{event}:{t}:{part}"
        other = "assent" if event!="assent" else "registration"
        absent = d if fixed else None
        yield prefix, absent
        yield f"{prefix} {ok}", start
        yield f"{prefix} {ok} {ok}", start
        yield f"{prefix} {ok} {i}:{event}:{t+1}:{part}", absent
        yield f"{prefix} {i}:{other}:{t}:{part}", absent
        yield f"{prefix} {i+1}:{event}:{t}:{part}", absent
        yield f"{prefix} {i}:{event}:{t}:9", absent
        if part != "-":
            yield f"{i} - {ok}", None


def default_oracle():
    for applies, absent in product([None,False,True], repeat=2):
        proved = applies and absent
        for a in (100,200):
            yield None
            for n in (28,0,1):
                yield a+n if proved else None
            for complete in (False, True):
                yield a+28 if proved and complete else None
                for day in (a-1,a,a+1,a+27,a+28,a+29):
                    for pub in (day-1,day,day+1):
                        valid = day in range(a,a+29)
                        result = day if pub <= day else (pub if pub < a+28 else a+28)
                        yield result if valid and proved and complete else None


def lean(data, queries=None, mode="defaults"):
    with TemporaryDirectory() as tmp:
        path = Path(tmp)/"program"
        path.write_bytes(data)
        return subprocess.check_output(["lake","env","lean","--run","StartCheck.lean",
                                        str(path) if queries is not None else mode],
                                       input=queries, cwd=ROOT)


def verify(data, rows, keys):
    queries = list(scenarios(rows,len(keys)))
    checks = []
    for sample, payload in ((queries,"".join(x+"\n" for x,_ in queries).encode()),
                            ([("default",x) for x in default_oracle()],None)):
        output = lean(data,payload)
        for j, pair in enumerate(zip_longest(sample, output.decode().splitlines())):
            left, got = pair
            require(left is not None and got is not None, "row count differs")
            q, expected = left
            require(got == ("?" if expected is None else str(expected)),
                    f"row {j} query {q} expected {expected}, observed {got}")
        checks.append({"rows":len(sample),"sha256":sha256(output).hexdigest()})
    output = lean(data,mode="express")
    expected = []
    for ok,d,p in product([None,False,True],[None,99,100,128,129],[None,98,100,127,128,129,130]):
        expected.append(str(d if d>p else p) if ok and d and p else "?")
    require(output.decode().splitlines()==expected,"express proclamation mismatch")
    checks.append({"rows":len(expected),"sha256":sha256(output).hexdigest()})
    audit = ROOT/"StartAudit.lean"
    names = re.findall(r"^#print axioms (\S+)$", audit.read_text(), re.M)
    ax = check(subprocess.check_output(["lake","env","lean",audit.name],cwd=ROOT,text=True),names)
    return {"axioms":ax, "archive":checks[0],"defaults":checks[1],"express":checks[2],
            "catalogue_sha256":sha256("\n".join(keys).encode()).hexdigest(),
            "program_sha256":sha256(data).hexdigest()}


def lookup(data,rows,keys,edition,events,part):
    require(edition in keys, "unknown edition")
    i = keys.index(edition)
    record = rows.get(i)
    q = [str(i), str(part) if part is not None else "-"]
    require(part is None or part>=0, "invalid provision identifier")
    report = {"edition":edition,"ordinal":i, "inputs":list(events),
              "scope":"Unreviewed date expression only. Legal effect unassessed."}
    for s in events:
        tag,value = s.split("=")
        require(tag in EVENTS, "event name")
        q.append(f"{i}:{tag}:{date.fromisoformat(value).toordinal()}:{q[1] if tag=='appointment' and record and record[1]=='portions' else '-'}")
    from events.bindings import facts
    known = facts(rows,keys).get(i,[])
    report["observations"]=[dict(event=tag,day=day,source=source,link=link)
                            for tag,day,source,link in known]
    if any(source=="NSW_title_year_only" for _,_,source,_ in known):
        corroborating={day for tag,day,source,_ in known if tag=="publication" and
                       source in ("NSW_PCO_copy_FAO","NSW_asmade_copy_Law_Society")}
        weak={day for tag,day,source,_ in known if tag=="publication" and source=="NSW_title_year_only"}
        report["caution"]=("The title/year match is corroborated by a numbered publication copy. "
            "The copy's mirror host is recorded with the source." if weak and weak<=corroborating else
            "Publication matched by title and year only. Check instrument identity.")
        from appointments.publications import identity_checked
        crosswalk=identity_checked().get(edition.split('/')[-1])
        if crosswalk:
            report["identity_crosswalk"]={"source":crosswalk['url'],
                 "finding":"Parliament links this instrument number to the title and publication week.",
                 "limit":"The exact day remains from the earlier publication observation."}
    if record and record[1] in ("appointment","portions"):
        report["appointment_input"]="Supply an established operative appointment day. Raw proclamation dates may require adjustment."
    for tag,day,_,_ in known:
        q.append(f"{i}:{tag}:{date.fromisoformat(day).toordinal()}:-")
    if record:
        m,k,d,a,b,r,n = record
        report.update(method=m, kind=k, character_range=[a,b],express_publication_duty_in_date_clause=k=="fixedPublication")
        if r:
            report["extracted_assent"] = date.fromordinal(r).isoformat()
        if n:
            report["informational_column_3"] = date.fromordinal(n).isoformat()
    else:
        report.update(kind="unsupported")
    out = lean(data,(" ".join(q)+"\n").encode()).decode().strip()
    report["candidate_day"] = None if out=="?" else date.fromordinal(int(out)).isoformat()
    if record and out=="?":
        tag="appointment" if k=="portions" else k.rstrip("1")
        days={f.split(":")[2] for f in q[2:] if f.split(":")[1]==tag}
        report["withheld"]="conflicting evidence" if len(days)>1 else "missing event or scope"
    return report


if __name__=="__main__":
    p=ArgumentParser(description=__doc__)
    mode = p.add_mutually_exclusive_group()
    mode.add_argument("--id")
    mode.add_argument("--record",action="store_true")
    p.add_argument("--event",action="append",default=[])
    p.add_argument("--portion",type=int)
    a=p.parse_args()
    data, rows, keys = load()
    if a.id:
        pin = json.loads(PIN.read_bytes())
        require(sha256("\n".join(keys).encode()).hexdigest()==pin["catalogue_sha256"] and
                sha256(data).hexdigest()==pin["program_sha256"],"unverified catalogue or program")
        print(json.dumps(lookup(data,rows,keys,a.id,a.event,a.portion),indent=2))
    else:
        require(not a.event and a.portion is None, "events require an edition")
        result=verify(data,rows,keys)
        if a.record:
            PIN.write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")
        require(json.loads(PIN.read_bytes())==result,"evidence drift")
        print(len(result["axioms"]),"proofs checked", result["archive"],result["defaults"])
