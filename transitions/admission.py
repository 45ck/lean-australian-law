"""Compare each rule with all Boolean completions of the partially known facts."""
from datetime import date
from hashlib import sha256
from itertools import product, zip_longest
import json
from pathlib import Path
import re
import subprocess
import sys

from axiom_check import check

ROOT = Path(__file__).resolve().parents[1]
FACT = (None, False, True)


def consensus(predicate, *args):
    options = [(True, False) if arg is None else [arg] for arg in args]
    outcomes = {predicate(*point) for point in product(*options)}
    return "?" if len(outcomes) > 1 else str(int(outcomes.pop()))


def rows():
    for role, held in product(range(10), FACT):
        continues = consensus(lambda h: role in range(1,9) and h, held)
        duty = consensus(lambda h: role == 0 or role in range(1,9) and h, held)
        yield continues + duty
    for prior,s,p in product(range(5), FACT, FACT):
        yield consensus(lambda x,y: prior != 4 and x and y, s,p)
    for s,p,c,d in product(FACT, FACT, FACT, (None, "1993-04-30", "1993-05-01", "1993-05-02")):
        early = date.fromisoformat(d) < date(1993,5,1) if d else None
        flag = consensus(lambda student, exam, credit, before: student and (exam or credit) and before,
                         s,p,c,early)
        yield flag + ("+" if flag == "1" else "-")
    for s,a,outcome in product(FACT, FACT, "-pduc"):
        yield consensus(bool, s)+(outcome if a else "-")
    for a in FACT:
        yield consensus(bool, a)
        for b in FACT:
            yield consensus(lambda req, got: req and not got, a,b)
            for rest in product(FACT, repeat=4):
                yield consensus(lambda authorised, followed, info, exempt, paid, arranged:
                                all((authorised,followed,info)) and any((exempt,paid,arranged)), a,b,*rest)


def main():
    audit = ROOT/"AdmissionAudit.lean"
    names = re.findall(r"^#print axioms (\S+)$", audit.read_text(), re.M)
    ax = check(subprocess.check_output(["lake","env","lean",audit.name],cwd=ROOT,text=True), names)
    result = subprocess.check_output(["lake","env","lean","--run","AdmissionCheck.lean"],cwd=ROOT)
    for n,(a,b) in enumerate(zip_longest(rows(), result.decode().splitlines()),1):
        if a != b:
            raise ValueError(f"row {n} expected {a}, observed {b}")
    pin = json.loads((ROOT/"register/agency.json").read_bytes())["board"][0]
    report = {"outputs":n, "axioms":ax, "source_pdf_sha256":pin["sha256"],
              "result_sha256":sha256(result).hexdigest()}
    dest = ROOT/"transitions/admission.json"
    if sys.argv[1:] == ["--record"]:
        dest.write_text(json.dumps(report, sort_keys=True, indent=2)+"\n")
    if report != json.loads(dest.read_bytes()):
        raise ValueError("changed Board source or results")
    print(len(ax), "declarations checked,", n, "admission rule outputs agreed")


if __name__ == "__main__":
    main()
