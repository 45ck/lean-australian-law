"""Run the metadata-only checks even without the optional source cache."""
from collections import Counter
from datetime import date
from hashlib import sha256
import json
from pathlib import Path
import unittest

HERE = Path(__file__).resolve().parent


class Snapshot(unittest.TestCase):
    def test_exact_inventory(self):
        data = (HERE / "versions.txt").read_bytes()
        self.assertEqual(sha256(data).hexdigest(),
                         "3e8a33713385ef286dfc41f41c0720496e928873c4534fc73d78d4532d99f615")
        report = json.loads((HERE / "report.json").read_bytes())
        rows = data.decode("ascii").splitlines()
        self.assertEqual(rows, sorted(set(rows)))
        self.assertEqual(len(rows), report["rows_checked"])
        identifiers = set()
        classes = Counter()
        dates = Counter()
        for row in rows:
            version, stem = row.split("/")
            identifiers.add(stem)
            classes[stem.split("-")[0]] += 1
            if version == "asmade":
                dates["as_made"] += 1
            else:
                self.assertLessEqual(date.fromisoformat(version), date.fromisoformat(report["observed_through"]))
                dates["dated"] += 1
        self.assertEqual(len(identifiers), report["distinct_instruments"])
        self.assertEqual(classes, report["identifier_prefixes"])
        self.assertEqual(dates, report["version_kind"])
        for group, count in (("primary", classes["act"]), ("secondary", classes["sl"] + classes["epi"])):
            self.assertEqual(count + report["outside_viewer"][group], report["publisher_counts"][group])
