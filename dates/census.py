"""Compare every observation field with the exact-ID join performed independently in Lean."""
import argparse
import csv
from datetime import date
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess

from axiom_check import check
from dates.recover import check as require, DEEMED

ROOT = Path(__file__).resolve().parents[1]
KINDS = {"assent":"assent", "legislation_website_publication":"website",
         "gazette_publication":"gazette", DEEMED:"deemedS10"}


def main(record):
    pdfs = json.loads((ROOT/"dates/events.json").read_bytes())
    path = ROOT/"dates/events.tsv"
    packed = ""
    for key, item in sorted(pdfs.items()):
        require(item["upstream_date"] is None, "invented edition date")
        packed += "\t".join([key, item["locator"], KINDS[item["event"]],
                              date.fromisoformat(item["day"]).isoformat()])+"\n"
    if record:
        path.write_text(packed)
    require(path.read_text() == packed, "stale typed event export")
    history = {}
    for src in ("versions.txt", "extra.txt"):
        for line in (ROOT/"inventory"/src).read_text().splitlines():
            loc, key = line.split("/")
            require(key not in history, "duplicate title")
            history[key] = loc
    twin = set((ROOT/"register/ids.txt").read_text().splitlines())
    with (ROOT/"register/assents.tsv").open() as f:
        parliament = {r["act_id"]:(r["assent"], r["bill_id"]) for r in csv.DictReader(f, delimiter="\t")}
    keys = sorted(twin.union(history, parliament, pdfs))
    expected = []
    for key in keys:
        row = pdfs.get(key, {})
        dates = [row["day"] if row.get("event") == k else "-" for k in KINDS]
        expected.append("\t".join([key, history.get(key, "-"), "listed" if key in twin else "-",
                                    *parliament.get(key, ("-", "-")), *dates]))
    data = subprocess.check_output(["lake", "env", "lean", "--run", "NSWCheck.lean"], cwd=ROOT)
    require(data == ("\n".join(expected)+"\n").encode(), "Lean census disagrees")
    audit = ROOT / "ObservationAudit.lean"
    names = re.findall(r"^#print axioms (\S+)$", audit.read_text(), re.M)
    ax = check(subprocess.check_output(["lake","env","lean",audit.name],cwd=ROOT,text=True), names)
    evidence = dict(rows=len(keys), historical=len(history), menu=len(twin), parliamentary=len(parliament),
                    recovered=len(pdfs), sha256=sha256(data).hexdigest(), axioms=ax)
    proof = ROOT/"dates/census.json"
    if record:
        proof.write_text(json.dumps(evidence, sort_keys=True, indent=2)+"\n")
    require(evidence == json.loads(proof.read_bytes()), "changed census")
    print(len(names), "declarations checked,", len(keys), "exact NSW records agreed")


if __name__ == "__main__":
    opts = argparse.ArgumentParser(description=__doc__)
    opts.add_argument("--record", action="store_true")
    main(opts.parse_args().record)
