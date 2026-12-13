"""Offline regression tests for the assented bill ledger."""
import unittest
from unittest.mock import patch

from nsw_current import assents as a


class TestAssents(unittest.TestCase):
    def test_duplicate_even_without_date(self):
        one = ("1","G","act-2000-001","2000-04-01")
        two = ("2","P",one[2],"-")
        self.assertEqual(a.select([one,two]), {})

    def test_year_disagreement(self):
        self.assertEqual(a.select([("3","G","act-1999-001","2000-01-01")]), {})

    def test_missing_number(self):
        self.assertEqual(a.select([("4","P","-","2000-01-01")]), {})

    def test_wrong_weekday(self):
        with self.assertRaisesRegex(ValueError, "weekday"):
            a.read_day("Assented on Tue 08 December 1993")

    def test_printed_sources(self):
        rows = a.checked()
        chosen = a.admissions(rows)
        self.assertEqual(chosen[a.TERM][0],"1991-12-17")
        self.assertEqual(chosen[a.TTI][0],"1992-12-08")
        self.assertTrue(chosen[a.TERM][1].endswith("#page=37"))
        self.assertTrue(chosen[a.TTI][1].endswith("#page=3"))
        self.assertNotIn(a.TERM, a.select(rows))
        self.assertNotIn(a.TTI, a.select(rows))

    def test_unverified_replacement(self):
        rows = [r for r in a.checked() if r[0]!="17897"]
        with self.assertRaisesRegex(ValueError,"private listing"):
            a.admissions(rows)

    def test_duplicate_bills(self):
        with self.assertRaisesRegex(ValueError,"duplicate bill ID"):
            a.report([("5","P","-","-")]*2)

    def test_ledger_fingerprint(self):
        read = a.Path.read_bytes
        def changed(file):
            return read(file) + (b"\n" if file.name=="bills2.tsv" else b"")
        with patch.object(a.Path,"read_bytes",changed):
            with self.assertRaisesRegex(ValueError,"ledger changed"):
                a.checked()

    def test_truncated_results(self):
        with self.assertRaisesRegex(ValueError,"truncated"):
            a.parse(b'<p class="pims-listing__count" role="status"><strong>100</strong></p>',1)

    def test_source_alignment(self):
        report = a.report(a.checked())
        self.assertEqual(report["recent_agreements"],258)
        self.assertEqual(report["records"],12275)
        self.assertEqual(report["discovery_union"],report["new_unique_pairs"]+report["prior_union"])

    def test_every_assent_trigger(self):
        from starts.run import load
        _,rules,keys = load()
        candidates = [keys[i].split(":",1)[1].split("/") for i,r in rules.items()
                      if keys[i].startswith("nsw_legislation:") and r[1]=="assent"]
        days = a.verified()
        urls = a.links()
        self.assertEqual(len(candidates),78)
        for version,key in candidates:
            self.assertLessEqual(days[key],version)
            self.assertTrue(urls[key].startswith("https://"))
