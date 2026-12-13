import json
import unittest
from amendments.new_south_wales import replay as r


class BoardTests(unittest.TestCase):
    def test_duplicate_price(self):
        actual = r.fix_price("early $5 late $5 other $5", "late", "$5", "$10")
        self.assertEqual(actual, "early $5 late $10 other $5")

    def test_stale_or_ambiguous(self):
        for text in ("late $10", "late $5 late $5"):
            with self.assertRaisesRegex(ValueError, "stale"):
                r.fix_price(text, "late", "$5", "$10")

    def test_wrong_result(self):
        with self.assertRaisesRegex(ValueError, "disagrees"):
            r.receipt("X", "before", "altered", "correct")

    def test_numbering_is_unresolved(self):
        record = r.receipt("67", "previous", "a (4) b", "a b", review=True)
        self.assertEqual(record["status"], "review_numbering")
        with self.assertRaisesRegex(ValueError, "discrepancy"):
            r.receipt("67", "previous", "a (4) b", "a c", review=True)

    def test_receipts(self):
        records = json.loads(r.REPORT.read_bytes())
        self.assertEqual([rec["target"] for rec in records],
                         ["22", "23", "97(8)", "116", "67", "Second Schedule"])
        for rec in records:
            self.assertNotEqual(rec["before_sha256"], rec["patch_result_sha256"])
            self.assertEqual(rec["compilation_sha256"] == rec["patch_result_sha256"],
                             rec["target"] != "67")
        fees = records[-1]
        self.assertEqual(len({fees[key] for key in ("original_substitution_sha256",
                         "first_erratum_sha256", "compilation_sha256")}), 3)
