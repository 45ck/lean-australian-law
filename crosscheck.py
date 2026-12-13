"""Feed the same cases to Lean and Python. Reject missing rows and record-order drift."""
from datetime import date
import json
from pathlib import Path
import subprocess
from nsw.commencement import decide
from nsw.references import audit


def ordinals():
    inputs = json.loads(Path("nsw/commencement.json").read_bytes())["inputs"]
    return [None] + [date.fromisoformat(inputs[j]["date"]).toordinal() + offset
                     for j in ("Cth", "NSW") for offset in (-1, 0, 1)]


def expected():
    rows = []
    snapshot = audit()
    for e in snapshot["edges"]:
        if e["status"] != "present":
            raise ValueError("unresolved edge")
        tag = snapshot["as_of"] if e["jurisdiction"] == "NSW" else "as-made"
        rows.append(f"edge {e['source']} {e['jurisdiction']} {e['title']}@{tag} {e['provision']}")
    for a in ordinals():
        for b in ordinals():
            pair = [None if d is None else date.fromordinal(d).isoformat() for d in (a, b)]
            result = decide("original81", *pair)
            out = date.fromisoformat(result["date"]).toordinal() if "date" in result else "unknown"
            rows.append(f"day {a or 'unknown'} {b or 'unknown'} {out}")
    return rows


if __name__ == "__main__":
    actual = subprocess.check_output(["lake", "env", "lean", "--run", "Crosscheck.lean"], text=True)
    want = expected()
    if actual.splitlines() != want:
        from difflib import unified_diff
        raise SystemExit("\n".join(unified_diff(want, actual.splitlines(), "Python", "Lean")))
    print("Lean and Python agree on", len(want), "rows")
