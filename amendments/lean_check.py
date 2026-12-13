"""Replay amended text, including rejected edits and recovery, without publishing legal text."""
import argparse
import json
from pathlib import Path
import re
import subprocess

from amendments import reconstruct as r
from axiom_check import check


def official(cache):
    r.need(r.replay(cache) == json.loads(r.REPORT.read_bytes()), "unexpected reconstruction")
    docs = json.loads(r.LOCK.read_bytes())
    def doc(name):
        return r.normalize(r.load_bytes(cache, name, docs[name]))
    for event in json.loads(r.REPORT.read_bytes()):
        kind = event["operation"]
        yield (kind, r.section(doc(event["before"])),
               r.instruction(doc(event["after"][:4]), kind), r.section(doc(event["after"])))


def simulate(edits):
    # Every prefix of a failed transaction stays rejected until explicit reset.
    wire, expected = [], []
    def trace(rows, error=None):
        wire.append("reset")
        for i, row in enumerate(rows):
            r.need(not any("\n" in x or "\t" in x for x in row), "invalid delimiter")
            wire.append("\t".join(row))
            expected.append("rejected" if error is not None and i >= error else row[-1])
    trace(edits)
    for i, step in enumerate(edits):
        for col in (1, 2, 3):
            broken = list(edits)
            row = list(step)
            row[col] += "!"
            broken[i] = tuple(row)
            trace(broken, i)
    trace(edits)
    data = ("\n".join(wire)+"\n").encode()
    actual = subprocess.check_output(["lake", "env", "lean", "--run", "TextCheck.lean"],
                                     input=data, cwd=r.HERE.parent)
    r.need(actual == ("\n".join(expected)+"\n").encode(), "text or rejection mismatch")
    return {"rows":len(expected), "rejected":expected.count("rejected"),
            "sha256":r.digest(actual)}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--cache", type=Path)
    p.add_argument("--record", action="store_true")
    args = p.parse_args()
    audit = r.HERE.parent / "TextAudit.lean"
    names = re.findall(r"^#print axioms (\S+)$", audit.read_text(), re.M)
    ax = check(subprocess.check_output(["lake", "env", "lean", audit.name], text=True,
                                       cwd=r.HERE.parent), names)
    a, b, c = "15AA X (1) a (2) b", "15AA X (1) a", "15AA Y"
    data = dict(axioms=ax, synthetic=simulate([("insert","",a,a),("amend",a,"(2)",b),
                                              ("replace",b,c,c)]))
    if args.cache:
        data["official"] = simulate(list(official(args.cache)))
    path = r.HERE/"lean.json"
    if args.record:
        r.need(args.cache, "recording requires the official editions")
        path.write_text(json.dumps(data, sort_keys=True, indent=2)+"\n")
    pin = json.loads(path.read_bytes())
    if not args.cache:
        pin.pop("official")
    r.need(data == pin, "Lean text replay drift")
    print(len(ax), "declarations checked", {k:v["rows"] for k,v in data.items() if k != "axioms"})


if __name__ == "__main__":
    main()
