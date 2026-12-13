"""Require explicit Lean axiom output for every audited declaration."""
import json
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parent
ALLOWED = {"propext", "Classical.choice", "Quot.sound"}


def check(stdout, names):
    found = {}
    for name, values in re.findall(
            r"'([A-Za-z0-9_.]+)' (?:does not depend on any axioms|depends on axioms: \[([^\]]*)\])",
            stdout):
        if name in found:
            raise ValueError(f"duplicate result for {name}")
        deps = sorted(x.strip() for x in values.split(",") if x.strip())
        if set(deps) - ALLOWED:
            raise ValueError(f"unapproved axiom for {name}: {deps}")
        found[name] = deps
    if set(found) != set(names) or not names or len(names) != len(found):
        raise ValueError(f"incomplete audit: {stdout}")
    return found


if __name__ == "__main__":
    names = re.findall(r"^#print axioms (\S+)$", (ROOT / "Audit.lean").read_text(), re.M)
    report = subprocess.check_output(["lake", "env", "lean", "Audit.lean"], cwd=ROOT, text=True)
    result = json.dumps(check(report, names), indent=2, sort_keys=True) + "\n"
    print(result, end="")
    if result != (ROOT / "evidence/axioms.json").read_text():
        raise SystemExit("axiom dependencies changed")
