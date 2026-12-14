"""Run the tutorial's real CLI commands and check their material boundaries.

This is an executable tutorial, not a new legal oracle. Expected outcomes are
the named source examples explained in tutorial.md. Each command runs in a
separate process; no production function is replaced or imported here.
"""
import argparse
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import platform
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[1]
RECORD = ROOT / "docs/examples.json"


def case(name, module, arguments, expected, lean=False):
    return {"name": name, "module": module, "arguments": arguments,
            "expected": expected, "needs_lean": lean}


MOTOR = ["--id", "act-2017-010", "--field", "domain=schedule",
         "--field", "schedule=4", "--field", "clause=2"]
COAL = ["--id", "C2004A00800", "--original", "--as-of", "2002-01-01",
        "--identified", "--otherwise-effective"]
CASES = [
    case("motor_clause2_on_start", "provisions.check",
         MOTOR + ["--original", "--as-of", "2017-12-01"],
         {"candidate_day": "2017-12-01", "commencement_date_reached": True,
          "original_unit_asserted": True}, True),
    case("motor_clause2_before_start", "provisions.check",
         MOTOR + ["--original", "--as-of", "2017-11-30"],
         {"candidate_day": "2017-12-01", "commencement_date_reached": False}, True),
    case("motor_original_not_established", "provisions.check",
         MOTOR + ["--as-of", "2017-12-01"],
         {"candidate_day": None, "commencement_date_reached": None,
          "original_unit_asserted": False}, True),
    case("motor_clause_not_supplied", "provisions.check",
         ["--id", "act-2017-010", "--original", "--field", "domain=schedule",
          "--field", "schedule=4", "--as-of", "2017-12-01"],
         {"candidate_day": None, "commencement_date_reached": None}, True),
    case("privacy_literal_division", "provisions.check",
         ["--id", "act-1998-133", "--original", "--field", "domain=body",
          "--field", "part=4", "--field", "division=1", "--field", "section=34",
          "--as-of", "1999-02-01"],
         {"candidate_day": "1999-02-01", "commencement_date_reached": True,
          "fields.part": "4", "fields.division": "1", "fields.section": "34"}, True),
    case("schedule_retired", "research.history",
         ["NSW/1987-015/Sch1", "2000-01-01", "2000-01-01"],
         {"state": "repealed", "event.id": "retired-schedule",
          "event.kind": "repeal", "event.effective": "1999-12-03"}),
    case("schedule_number_reused", "research.history",
         ["NSW/1987-015/Sch1", "2022-04-13", "2022-04-13"],
         {"state": "version_recorded", "event.id": "new-schedule",
          "event.kind": "insert", "event.effective": "2022-04-13"}),
    case("schedule_beyond_coverage", "research.history",
         ["NSW/1987-015/Sch1", "2023-01-01", "2023-01-01"],
         {"state": "outside_scope", "event": None, "source.through": "2022-12-21"}),
    case("retrospective_event_before_information", "research.history",
         ["C2011A00129/Sch3-Pt1", "2011-02-22", "2011-11-02"],
         {"state": "no_visible_event", "event": None}),
    case("retrospective_event_after_information", "research.history",
         ["C2011A00129/Sch3-Pt1", "2011-02-22", "2011-11-03"],
         {"state": "commencement_recorded", "event.id": "start-5",
          "event.effective": "2011-02-22", "event.known": "2011-11-03"}),
    case("current_version_unregistered", "current.census",
         ["--id", "C1915A00004"],
         {"records.0.titleId": "C1915A00004", "records.0.registerId": None,
          "records.0.start": "1920-10-30T00:00:00", "records.0.isCurrent": True,
          "records.0.isLatest": False, "records.0.hasUnincorporatedAmendments": True,
          "records.0.assessment": "unregistered_current",
          "historical_rectification_and_text_equality": "unverified",
          "legal_operation": "unassessed"}),
    case("pending_version_withholds_predecessor", "current.pending",
         ["--id", "C1915A00004"],
         {"current_text_available": False, "amendment_application": "not_reconstructed",
          "current.registerId": None, "current.start": "1920-10-30T00:00:00",
          "latest_registered.registerId": "C1915A00004",
          "latest_registered.start": "1915-05-01T00:00:00",
          "latest_registered.isCurrent": False,
          "current.reasons.0.affectedByTitle.titleId": "C1920A00038",
          "current.reasons.0.affectedByTitle.provisions": "s 3"}),
    case("court_issue_not_reached", "authority.benchmark",
         ["--issue", "nucoal-copyright", "--as-of", "2015-04-15"],
         {"result": "not_reached", "cite": "[2015] HCA 13",
          "pin": "[52]–[53], [55]", "effective_inputs.live": False,
          "sensitive_to_removal": ["live"],
          "url": "https://www.hcourt.gov.au/sites/default/files/eresources/2015/HCA/13.pdf#page=32"}),
    case("court_decision_after_cutoff", "authority.benchmark",
         ["--issue", "nucoal-copyright", "--as-of", "2015-04-14"],
         {"result": "unknown", "reason": "decision after cutoff"}),
    case("coal_before_validation_evidence", "provisions.check",
         COAL + ["--knowledge-as-of", "2002-04-03"],
         {"candidate_day": None, "commonwealth_scope": False, "nsw_scope": None}, True),
    case("coal_after_validation_evidence", "provisions.check",
         COAL + ["--knowledge-as-of", "2002-04-04"],
         {"candidate_day": "2002-01-01", "commonwealth_scope": None,
          "nsw_scope": None}, True),
]

SOURCE_FILES = [
    "docs/examples.py", "lean-toolchain", "lakefile.toml", "axiom_check.py",
    "provisions/check.py", "provisions/model.py", "provisions/routes.py",
    "provisions/test_check.py", "provisions/defect.py",
    "provisions/Check.lean", "provisions/Audit.lean",
    "LexAustralis/Provisions.lean", "LexAustralis/ProvisionsData.lean",
    "retrospective/Coal.lean", "research/history.py", "authority/benchmark.py",
    "current/census.py", "current/pending.py", "events/source.py",
    "events/titles.py", "federal/verify.py", "starts/run.py", "whole/pack.py",
]
DATA_FILES = [
    "provisions/data.json", "provisions/attempts.json", "provisions/evidence.json",
    "provisions/regression.json", "retrospective/results.json",
    "research/changes.json", "authority/graph.json", "authority/issues.json",
    "current/census.json", "current/pending.json", "events/titles.json",
    "starts/coverage.json", "whole/inputs.json",
]


def fingerprints():
    data_paths = DATA_FILES + [str(p.relative_to(ROOT)) for p in
                              sorted((ROOT / "LexAustralis/Catalogue").glob("P*.lean"))]
    return {group: {path: sha256((ROOT / path).read_bytes()).hexdigest()
                    for path in paths}
            for group, paths in (("source", SOURCE_FILES), ("data", data_paths))}


def field(output, path):
    value = output
    for part in path.split("."):
        value = value[int(part)] if isinstance(value, list) else value[part]
    return value


def same_json(actual, expected):
    """Preserve JSON types: integer 1 is not boolean true, nor 0 false."""
    encode = lambda value: json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)
    return encode(actual) == encode(expected)


def assert_boolean_contract(equal):
    invalid = [({"result": 1}, {"result": True}),
               ({"result": 0}, {"result": False}),
               ({"result": [1]}, {"result": [True]}),
               ({"result": [0]}, {"result": [False]})]
    for actual, expected in invalid:
        if equal(actual, expected):
            raise AssertionError("integer output accepted as a JSON boolean")
    for value in (True, False):
        if not equal({"result": value}, {"result": value}):
            raise AssertionError("matching JSON boolean rejected")


def contract_controls():
    try:
        assert_boolean_contract(lambda actual, expected: actual == expected)
    except AssertionError as error:
        red = str(error)
    else:
        raise AssertionError("legacy equality defect escaped the Boolean contract control")
    assert_boolean_contract(same_json)
    return {"name": "json_boolean_type_preserved", "red_implementation": "ordinary Python equality",
            "red_failure": red, "green_implementation": "canonical JSON with allow_nan=False",
            "green_result": "passed", "integer_boolean_pairs_rejected": 4,
            "matching_boolean_pairs_accepted": 2}


def run_example(example):
    argv = [sys.executable, "-m", example["module"], *example["arguments"]]
    completed = subprocess.run(argv, cwd=ROOT, capture_output=True, check=True)
    result = json.loads(completed.stdout)
    selected = {key: field(result, key) for key in example["expected"]}
    if not same_json(selected, example["expected"]):
        raise AssertionError(f"{example['name']}: expected {example['expected']}, observed {selected}")
    return {"name": example["name"], "argv": argv, "needs_lean": example["needs_lean"],
            "exit_code": completed.returncode, "selected": selected,
            "stdout_sha256": sha256(completed.stdout).hexdigest(),
            "stderr_sha256": sha256(completed.stderr).hexdigest()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--record", action="store_true", help="write the reviewed example receipt")
    parser.add_argument("--python-only", action="store_true", help="run the nine examples that do not call Lean")
    args = parser.parse_args()
    if args.record and args.python_only:
        parser.error("--record requires all examples")
    if not args.record and not RECORD.exists():
        parser.error("missing example receipt; review all examples before using --record")
    hashes = fingerprints()
    saved = json.loads(RECORD.read_text()) if RECORD.exists() and not args.record else None
    if saved is not None and saved["hashes"] != hashes:
        raise AssertionError("Example source or data changed. Review the change before recording again.")
    controls = contract_controls()
    if saved is not None and not same_json(saved["output_contract"], controls):
        raise AssertionError("Output contract control changed")
    setup = []
    lean_version = None
    if not args.python_only:
        command = ["lake", "build", "LexAustralis.ProvisionsData"]
        subprocess.run(command, cwd=ROOT, check=True, stdout=subprocess.PIPE)
        setup.append({"argv": command, "exit_code": 0})
        lean_version = subprocess.check_output(["lean", "--version"], cwd=ROOT, text=True).strip()
    selected = [c for c in CASES if not args.python_only or not c["needs_lean"]]
    observed = [run_example(example) for example in selected]
    if fingerprints() != hashes:
        raise AssertionError("Source or data changed while examples were running")
    if saved is not None:
        previous = {row["name"]: row for row in saved["examples"]}
        for row in observed:
            old = previous[row["name"]]
            keys = ("selected", "needs_lean", "exit_code", "stdout_sha256", "stderr_sha256")
            if row["argv"][1:] != old["argv"][1:] or not same_json(
                    {key: row[key] for key in keys}, {key: old[key] for key in keys}):
                raise AssertionError("Recorded command or output changed: " + row["name"])
    receipt = {
        "schema": 1, "observed_at_utc": datetime.now(timezone.utc).isoformat(),
        "environment": {"cwd": str(ROOT), "python_executable": sys.executable,
                        "python_version": platform.python_version(),
                        "system": platform.system(), "machine": platform.machine(),
                        "lean_version": lean_version},
        "scope": "Actual CLI observations for the documented source examples. Not complete legal validation.",
        "hash_note": "Data manifests pin their subordinate pages; each CLI checks those pins. The catalogue files are pinned directly. Hashes identify local inputs, not publisher authenticity.",
        "hashes": hashes, "setup": setup, "output_contract": controls, "examples": observed,
    }
    if args.record:
        RECORD.write_text(json.dumps(receipt, indent=2, ensure_ascii=False, sort_keys=True) + "\n")
    print(json.dumps({"examples": len(observed),
                      "lean_queries": sum(row["needs_lean"] for row in observed),
                      "python_only_queries": sum(not row["needs_lean"] for row in observed),
                      "receipt": "recorded" if args.record else "matched" if saved else "not present",
                      "output_contract": controls,
                      "results": {row["name"]: "passed" for row in observed}}, indent=2))


if __name__ == "__main__":
    main()
