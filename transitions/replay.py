"""Separate truth tables and event intervals compared with the Lean transition rules."""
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
FACTS = (None, False, True)
MATTERS = ("revival", "earlierOperation", "accrued", "penalty", "proceedings",
           "proofOfPastAct", "savedInterest", "amendmentOrValidation", "earlierSaving")


def oracle(applicable, exception, condition, result):
    # Only an affirmative scope and a known absence of displacement reach the default.
    if applicable is True and exception is False:
        return {False: "outside", None: "unknown", True: result}[condition]
    if applicable and exception:
        return "specific"
    return "outside" if applicable is False else "unknown"


def rows():
    for area, matter in product(("Cth", "NSW"), MATTERS):
        supported = MATTERS if area == "NSW" else MATTERS[:5]
        remedy = "noRevival" if matter == "revival" else "preserved"
        for facts in product(FACTS, repeat=3):
            yield oracle(*facts, remedy if matter in supported else "outside")
    for day, repeal, start in product(range(5), repeat=3):
        old = set(range(repeal, start))
        new = set(range(max(start, repeal), 5))
        for link, override in product(FACTS, repeat=2):
            if day in old:
                yield oracle(link, override, True, "continues")
            elif day in new:
                yield oracle(link, override, True, "replacement")
            else:
                yield "outside"
    for injury, start in product(range(5), repeat=2):
        for other, employer in product(FACTS, repeat=2):
            result = "temporallyCovered"
            if start > injury and employer is not True:
                result = "unknown" if employer is None else "oldEmployerExcluded"
            yield oracle(True, other, True, result)


def patches(events):
    empty = sha256(b"").hexdigest()
    prev = empty
    for event in events:
        old = event["before_sha256"]
        new = event["after_sha256"]
        if prev != old or new == old or date.fromisoformat(event["after"]) <= date.fromisoformat(event["before"]):
            raise ValueError("disconnected amendment")
        line = ("-" if old == empty else old) + " " + new + "\n"
        yield line, new
        yield line, "rejected"  # a stale event cannot be applied again
        prev = new


def main():
    audit = ROOT / "TransitionAudit.lean"
    names = re.findall(r"^#print axioms (\S+)$", audit.read_text(), re.M)
    ax = check(subprocess.check_output(["lake", "env", "lean", audit.name], text=True), names)
    data = list(patches(json.loads((ROOT / "amendments/report.json").read_bytes())))
    want = list(rows()) + [x[1] for x in data]
    actual = subprocess.check_output(["lake", "env", "lean", "--run", "TransitionCheck.lean"],
                                     text=True, input="".join(x[0] for x in data))
    for n, (a, b) in enumerate(zip_longest(want, actual.splitlines())):
        if a != b:
            raise ValueError(f"row {n+1}: expected {a}, got {b}")
    report = dict(checked=len(want), scenarios=len(want)-len(data), patch_steps=len(data),
                  axioms=ax, output_sha256=sha256(actual.encode()).hexdigest())
    path = ROOT / "transitions/evidence.json"
    if sys.argv[1:] == ["--record"]:
        path.write_text(json.dumps(report, sort_keys=True, indent=2)+"\n")
    if report != json.loads(path.read_bytes()):
        raise ValueError("proof dependencies or results changed")
    print(f"{len(names)} declarations checked, {len(want)} outputs agreed")


if __name__ == "__main__":
    main()
