import unittest
from unittest.mock import patch

import parliament as p
import unproclaimed as u


class Index(unittest.TestCase):
    def test_valid_target(self):
        self.assertEqual(p.target("https://legislation.nsw.gov.au/view/pdf/asmade/sl-2026-18"),"sl-2026-0018")
        self.assertEqual(p.target("https://gazette.nsw.gov.au/gazette/2026/4/2026-4_123-gazette.pdf"),
                         "gazette-2026-123")

    def test_malformed_target(self):
        ref="https://legislation.nsw.gov.au/view/pdf/asmade/sl-2026-18"
        for broken in (ref[1:], "label "+ref, ref+"#s4", ref.replace("gov.au","example.org")):
            self.assertEqual(p.target(broken),"unresolved")

    def test_status(self):
        self.assertEqual(p.status("Disallowed"),"D")
        self.assertEqual(p.status(p.NOTICE),"N")
        self.assertEqual(p.status(p.NOTICE+" Tue 17 November 2026"),"N2026-11-17")
        with self.assertRaisesRegex(ValueError,"inconsistent calendar"):
            p.status(p.NOTICE+" Mon 17 November 2026")

    def test_omitted_page(self):
        with patch.object(p,"page",return_value=(2,[1],"")):
            with self.assertRaisesRegex(ValueError,"truncated cohort"):
                p.collect(lambda *a:b"test")

    def test_duplicate_uid(self):
        row=["0"*32,"external","-","-","-","T"]
        with self.assertRaisesRegex(ValueError,"duplicate parliamentary"):
            p.report([row,row])


class Reports(unittest.TestCase):
    HEADER="Unproclaimed NSW Acts as at 10 November 2026 for tabling in the\nLegislative Council\n"
    ROW="Example Act 2004— partially uncommenced\n"

    def test_report_dates(self):
        with self.assertRaisesRegex(ValueError,"date or chamber"):
            u.extract(self.HEADER+self.ROW,"2026-11-11","Council")

    def test_page_changes(self):
        body=self.HEADER+self.ROW+"\fOther Act 2005— wholly uncommenced"
        self.assertEqual(u.extract(body,"2026-11-10","Council"),
                         {"Example Act 2004":("P",1),"Other Act 2005":("W",2)})

    def test_ambiguous_headings(self):
        with self.assertRaisesRegex(ValueError,"duplicate"):
            u.extract(self.HEADER+self.ROW+"\n"+self.ROW,"2026-11-10","Council")

    def test_missing_report(self):
        data=b"title\tcandidate\t2026-10-13\nExample Act 1990\t-\t-\n"
        lock={"sha256":p.digest(data),"reports":{"2026-10-13":{"pdf":None}}}
        with self.assertRaisesRegex(ValueError,"missing document"):
            u.validate(data,lock)
