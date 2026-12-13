"""Require named regression tests to reject one fault each in disposable copies."""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
CASES = [
    ("nsw/commencement.py", "b > a", "b < a", "tests", "test_history"),
    ("nsw/commencement.py", '"original81", "originalSchedule1"):', '"original81", "originalSchedule1", "replacementSchedule1"):', "tests", "test_reused_number_is_distinct"),
    ("nsw/references.py", 'target["pages"].get(number) if known', '(target["pages"].get(number) or nsw["pages"].get(number)) if known', "nsw", "test_no_local_fallback_for_missing_commonwealth_target"),
    ("compare.py", 'elif left and r["context"] != "operative":', 'elif False:', "tests", "test_isolate_transitions"),
    ("corpus/replay.py", 'and (not destination or subs[i][1])', 'and True', "corpus", "test_repealed_target_at_exact_position"),
]


def run():
    with tempfile.TemporaryDirectory() as d:
        tmp = Path(d)
        for folder in ("tests", "nsw", "corpus"):
            shutil.copytree(ROOT / folder, tmp / folder, ignore=shutil.ignore_patterns("__pycache__"))
        for path in ("compare.py", "crosscheck.py", "axiom_check.py"):
            shutil.copyfile(ROOT / path, tmp / path)
        for file, before, after, suite, test in CASES:
            path = tmp / file
            original = path.read_text()
            if original.count(before) != 1:
                raise ValueError(f"ambiguous mutation for {file}")
            for broken in (True, False):
                path.write_text(original.replace(before, after) if broken else original)
                r = subprocess.run([sys.executable, "-B", "-m", "unittest", "discover", "-s",
                                    suite, "-k", test, "-v"], cwd=d, capture_output=True, text=True)
                outcome = "FAIL: " + test if broken else "OK"
                if (r.returncode != int(broken) or outcome not in r.stderr
                        or "Ran 1 test" not in r.stderr or "ERROR:" in r.stderr):
                    raise RuntimeError(r.stderr)
            print(f"{test}: rejected mutant, passed original")


if __name__ == "__main__":
    run()
