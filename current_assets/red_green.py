"""Expose loss, corruption and source substitution with isolated verifier mutations."""
import argparse
import json
import subprocess
import sys

from current_assets.pack import HERE, ROOT, digest, encode, require

MUTATIONS = [
    ("test_dropped_last_image_rejected", "missing final image accepted",
     'require(count == len(expected), "imported image count differs")',
     'require(True, "imported image count differs")'),
    ("test_changed_image_rejected", "changed image bytes accepted",
     'require(len(raw) == expected["byteCount"] and digest(raw) == expected["sha256"] and\n'
     '            raw == expected["raw"], "asset bytes changed")',
     'require(True, "asset bytes changed")'),
    ("test_wrong_source_id_rejected", "image assigned to a different edition",
     'require(identity(record) == identity(expected), "asset source identity changed")',
     'require(True, "asset source identity changed")'),
]


def run(record=False):
    code = (HERE/"pack.py").read_text()
    cases = []
    for test,failure,old,new in MUTATIONS:
        require(code.count(old) == 1,"mutation target changed")
        driver = ('import current_assets.pack as module\n'
                  f'exec(compile({code.replace(old,new)!r}, module.__file__, "exec"), module.__dict__)\n'
                  'import unittest\n'
                  f'suite=unittest.defaultTestLoader.loadTestsFromName("current_assets.test_assets.AssetTests.{test}")\n'
                  'result=unittest.TextTestRunner(verbosity=2).run(suite)\n'
                  'raise SystemExit(0 if result.wasSuccessful() else 1)\n')
        result = subprocess.run([sys.executable,"-c",driver],cwd=ROOT,capture_output=True,text=True)
        require(result.returncode == 1 and "ValueError not raised" in result.stderr and
                "FAILED (failures=1)" in result.stderr,"defect did not fail as expected")
        cases.append(dict(test=test,failure=failure,defect="ValueError not raised",fixed="passed"))
        print("RED",test,"failed as expected",flush=True)
    green = subprocess.run([sys.executable,"-m","unittest","current_assets.test_assets","-v"],
                           cwd=ROOT,capture_output=True,text=True)
    require(green.returncode == 0 and "Ran 12 tests" in green.stderr and "\nOK\n" in green.stderr,
            "final asset tests failed: "+green.stderr)
    report = dict(tests=12,cases=cases,
                  sources={name:digest((HERE/name).read_bytes()) for name in
                           ("CapturedAsset.lean","ImportAssets.lean","pack.py","test_assets.py","red_green.py")})
    path = HERE/"tests.json"
    if record:
        path.write_bytes(encode(report))
    require(json.loads(path.read_bytes()) == report,"asset test evidence changed")
    print("GREEN all 12 final tests passed")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    run(p.parse_args().record)
