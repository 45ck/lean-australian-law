"""Compare the compiled Lean expression and temporal interpreter against Python."""
from datetime import timedelta
import hashlib
import itertools
import json
import re
import subprocess
import sys

from authority.benchmark import classify
from axiom_check import check
from research.history import HERE, day, load, select, digest

ROOT = HERE.parent


def routing():
    for row in itertools.product(range(4), repeat=5):
        live, a, i, e, o = row
        yes = bool((a & 1) and ((i & 1) or (e & o & 1)))
        no = bool((a & 2) or ((i & 2) and ((e | o) & 2)))
        sign = int(yes) + 2 * int(no)
        value = ["unknown", "inconsistent", "not_established", "contested"][sign]
        verdict = ["unknown", value, "not_reached", "contested"][live]
        if 3 not in row:
            clean = [None, True, False]
            independent = classify(*(clean[x] for x in row))
            if verdict != independent:
                raise ValueError((row, verdict, independent))
        exception = (a & (i >> 1) & 1) | ((a | (i << 1)) & 2)
        yield f"{''.join(map(str, row))} {verdict} {exception} {e | o}"


def edges(events, field):
    return sorted({(day(e[field]) + timedelta(days=x)).isoformat()
                   for e in events for x in (-1, 0, 1)})


def dates(data):
    events = data["events"]
    keys = sorted({x["key"] for x in events}) + ["absent"]
    versions = {e["id"]: (0 if e["kind"] == "repeal" else n)
                for n, e in enumerate(events, 1)}
    lines, answers = [], []
    for e in sorted(events, key=lambda x: x["effective"]):
        lines.append((keys.index(e["key"]), day(e["effective"]).toordinal(),
                      day(e["known"]).toordinal(), versions[e["id"]]))
    for k, d, a in itertools.product(keys, edges(events, "effective"), edges(events, "known")):
        lines.append((keys.index(k), day(d).toordinal(), day(a).toordinal()))
        v = select(events, k, d, a)
        answers.append(str(versions[v["id"]]) if v else "?")
    return "".join(" ".join(map(str, row)) + "\n" for row in lines), answers


def main():
    audit = ROOT / "ResearchAudit.lean"
    names = re.findall(r"^#print axioms (\S+)$", audit.read_text(), re.M)
    result = subprocess.check_output(["lake", "env", "lean", audit.name], cwd=ROOT, text=True)
    ax = check(result, names)
    ledger = load()
    payload, answers = dates(ledger)
    want = list(routing()) + answers
    got = subprocess.check_output(["lake", "env", "lean", "--run", "ResearchCheck.lean"],
                                  input=payload, cwd=ROOT, text=True).splitlines()
    for n, (x, y) in enumerate(itertools.zip_longest(want, got)):
        if x != y:
            raise SystemExit(f"mismatch at output row {n+1}: expected {x!r}, got {y!r}")
    report = dict(axioms=ax, ledger_sha256=digest(ledger), temporal_queries=len(answers),
                  four_value_rows=len(got)-len(answers), three_value_oracle_rows=3**5,
                  output_sha256=hashlib.sha256(("\n".join(got)+"\n").encode()).hexdigest())
    record = json.dumps(report, indent=2, sort_keys=True) + "\n"
    path = HERE / "evidence.json"
    if sys.argv[1:] == ["--record"]:
        path.write_text(record)
    if path.read_text() != record:
        raise SystemExit("evidence changed")
    print(f"Checked {len(ax)} declarations and {len(got)} output rows")


if __name__ == "__main__":
    main()
