import unittest

from publication import days


class PublicationTests(unittest.TestCase):
    def test_other_number(self):
        with self.assertRaisesRegex(ValueError,"source number"):
            days.publication("Published LW 16 August 2019 (2019 No 394)", "sl-2019-0393")

    def test_different_amendment(self):
        with self.assertRaisesRegex(ValueError,"unbound"):
            days.publication("2019 No 393. Published LW 16 August 2019 (2019 No 394)", "sl-2019-0393")

    def test_distinct_labels(self):
        with self.assertRaisesRegex(ValueError,"conflicting"):
            days.publication("Published LW 1 July 2010. Published LW 2 July 2010. 2010 No 727", "sl-2010-0727")

    def test_blank_day(self):
        with self.assertRaisesRegex(ValueError,"missing"):
            days.publication("Current on 17 December 2010. 2010 No 727","sl-2010-0727")

    def test_full_ledger(self):
        rows,report = days.checked()
        self.assertEqual(len(rows),159)
        self.assertEqual(report["earlier_than_version"],76)
        self.assertEqual(report["other_ledger_agreements"],10)

    def test_gazette_publication_is_distinct(self):
        self.assertEqual(days.verified()["sl-2013-0128"],"2013-03-28")
        self.assertIn("2013-42.pdf",days.links()["sl-2013-0128"])

    def test_earlier_instrument(self):
        s = b"sl-2019-0393\t16 August 2019\tfooter\thttps://legislation.nsw.gov.au/view/pdf/asmade/sl-2019-393\n"
        with self.assertRaisesRegex(ValueError,"edition"):
            days.parse(s,{"sl-2019-0393":"2019-08-15"})

    def test_valid_marker(self):
        self.assertEqual(days.publication("Published LW 16 August 2019 (2019 No 393)", "sl-2019-0393"),
                         "16 August 2019")
