import json
import unittest

import recent as p


class PassedBills(unittest.TestCase):
    row = ("act-2026-075", "2026-11-26", "18949")

    def detail(self, label="Passed by both Houses", target="18949"):
        url = p.BILL + "?serverRelativeUrl=%2Fbill%2Ffiles%2F" + target + "%2Fexample.pdf"
        link = f"<a href='{url}'>{label}</a>"
        return "__PIMS_BILL_DETAIL__=" + json.dumps(dict(
            billId=18949, actYear=2026, actNumber=75, billStatus="Assented",
            dateCanonical=self.row[1], shortTitle="Test", keyDetails={},
            documents={"Text of bill": [link]}))

    def test_stage(self):
        with self.assertRaisesRegex(ValueError, "final bill"):
            p.metadata(self.row, self.detail("As introduced"))
        self.assertEqual(p.metadata(self.row, self.detail())["id"], self.row[0])

    def test_wrong_document(self):
        with self.assertRaisesRegex(ValueError, "unexpected document"):
            p.metadata(self.row, self.detail(target="18950"))
        with self.assertRaisesRegex(ValueError, "assent disagreement"):
            p.metadata(("act-2026-075", "2026-11-25", "18949"), self.detail())

    def test_truncated_pdf(self):
        with self.assertRaisesRegex(ValueError, "PDF boundaries"):
            p.inspect({}, b"%PDF-1.7")

    def test_preserve_second_print(self):
        record = p.metadata(self.row, self.detail("Second Print (pdf, 99 KB)"))
        self.assertEqual(record["listing_stage"], "Second Print")

    def test_linked_edition_counts(self):
        reports = json.loads(p.LOCK.read_bytes())
        pages = json.loads((p.HERE / "pages.json").read_bytes())
        self.assertEqual([(r["id"], r["assent"], r["bill"]) for r in reports],
                         [tuple(x) for x in p.assets()])
        self.assertEqual(len({r["sha256"] for r in reports}), 76)
        self.assertEqual(set(pages), {r["bill"] for r in reports})
        self.assertEqual(sum(p["pages"] for p in pages.values()), 1297)
        self.assertFalse(any(p["empty_pages"] for p in pages.values()))
        self.assertEqual([r["bill"] for r in reports if r["listing_stage"] == "Second Print"], ["18927"])
        self.assertEqual(sorted(k for k in pages if not pages[k]["passed_heading"]), ["18916", "18927"])
