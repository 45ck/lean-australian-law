"""Run source mutations in isolated processes, then test the unchanged implementation."""
import argparse
import json
import subprocess
import sys

from nsw_inventory.catalogue import HERE, ROOT, digest, encode, require

MUTATIONS = [
    ("mixed-date capture accepted", "test_mixed_timestamp",
     'require(stamp(root) == as_at, "mixed source timestamps")',
     'require(True, "mixed source timestamps")'),
    ("final title section missing", "test_truncated_department",
     'require(counts["act"] == expected["act"] and\n'
     '            counts["sl"] + counts["epi"] == expected["instruments"] and\n'
     '            len(rows) == expected["total"], "department counts disagree")',
     'require(True, "department counts disagree")'),
]


def main(record):
    code = (HERE/"catalogue.py").read_text()
    evidence = []
    for description, test, old, new in MUTATIONS:
        require(code.count(old) == 1, "mutation target changed")
        # Imported in a fresh process so no file or other test is mutated.
        driver = ('import nsw_inventory.catalogue as module\n'
                  f'exec(compile({code.replace(old,new)!r}, module.__file__, "exec"), module.__dict__)\n'
                  'import unittest\n'
                  f'suite=unittest.defaultTestLoader.loadTestsFromName("nsw_inventory.test_catalogue.ParserTests.{test}")\n'
                  'result=unittest.TextTestRunner(verbosity=2).run(suite)\n'
                  'raise SystemExit(0 if result.wasSuccessful() else 1)\n')
        r = subprocess.run([sys.executable,"-c",driver], cwd=ROOT, capture_output=True, text=True)
        require(r.returncode == 1 and "ValueError not raised" in r.stderr and
                "FAILED (failures=1)" in r.stderr, "mutation did not expose the expected failure")
        evidence.append(dict(failure=description, test=test, mutant_exit=r.returncode,
                             expected_reason="ValueError not raised", fixed_exit=0))
        print("RED", test, "failed for the expected reason")
    green = subprocess.run([sys.executable,"-m","unittest","nsw_inventory.test_catalogue","-v"],
                           cwd=ROOT,capture_output=True,text=True)
    require(green.returncode == 0 and "Ran 14 tests" in green.stderr and "\nOK\n" in green.stderr,
            "final regression suite failed")
    report = dict(tests=14, mutations=evidence,
                  sources={name:digest((HERE/name).read_bytes()) for name in
                           ("catalogue.py","evidence.py","test_catalogue.py","red_green.py")})
    path = HERE/"tests.json"
    if record:
        path.write_bytes(encode(report))
    require(report == json.loads(path.read_bytes()), "test evidence changed")
    print("GREEN all 14 final tests passed")


if __name__ == "__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    main(p.parse_args().record)
