"""Compare partial evidence against a separate Boolean completion model."""
from hashlib import sha256
from itertools import product, zip_longest
import json
import tempfile
from pathlib import Path
import re
from axiom_check import check
import subprocess
import sys

from .data import HERE, need


def readings(bits):
    started, committee, receipt, chair, board, nominees, appointments = bits
    return (started, started and not committee, started and not receipt,
            started and chair and not receipt, started and not board,
            started and nominees and not appointments)


def oracle():
    for facts in product((None, False, True), repeat=7):
        completions = product(*[(False,True) if x is None else [x] for x in facts])
        columns = zip(*(readings(bits) for bits in completions))
        yield "".join("1" if all(col) else "?" if any(col) else "0" for col in columns)


def main():
    source = HERE/"Interim.lean"
    content = source.read_text()
    names = ["BoardInterim."+name for name in re.findall(r"^theorem (\w+)",content,re.M)]
    with tempfile.TemporaryDirectory() as folder:
        audit = Path(folder)/"InterimAudit.lean"
        audit.write_text(content+"".join("#print axioms "+name+"\n" for name in names))
        proof = check(subprocess.check_output(["lake","env","lean",str(audit)],cwd=HERE.parent,text=True),names)
    raw = subprocess.check_output(["lake","env","lean","--run","chronology/Interim.lean"],cwd=HERE.parent)
    for i,(actual,expected) in enumerate(zip_longest(raw.decode().splitlines(),oracle()),1):
        need(actual==expected,f"divergence in row {i} expected {expected}, saw {actual}")
    report = json.loads((HERE/"report.json").read_bytes())
    receipt = dict(axioms=proof,rows=i, fields=i*6, output_sha256=sha256(raw).hexdigest(),
                   notice=report["paired_notices"]["7"]["text_sha256"])
    target = HERE/"interim.json"
    if sys.argv[1:]==["--record"]:
        target.write_text(json.dumps(receipt,indent=2,sort_keys=True)+"\n")
    need(json.loads(target.read_bytes()) == receipt,"interim receipt drift")
    print(i,"interim arrangements agreed in all six fields")


if __name__ == "__main__":
    main()
