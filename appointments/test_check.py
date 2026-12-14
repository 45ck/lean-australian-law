import copy
from datetime import date
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from appointments import check


class Appointments(unittest.TestCase):
    def setUp(self):
        self.records = json.loads((check.HERE/"receipts.json").read_bytes())["receipts"]
        self.texts = [(check.HERE/"text"/r["text_file"]).read_text() for r in self.records]
        self.r, self.text = copy.deepcopy(self.records[2]), self.texts[2]

    def test_primary_receipts(self):
        self.assertEqual(len(check.observed()),11)
        self.assertEqual({k:v[0] for k,v in check.checked().items()}, {
            "act-1989-190":"1990-10-05", "act-2001-078":"2001-12-01",
            "act-2005-087":"2005-12-16", "act-1995-068":"1996-03-15",
            "act-1996-074":"1999-07-02", "act-1993-094":"1993-12-03",
            "act-1992-080":"1993-02-01", "act-1992-104":"1993-01-11",
            "act-1997-056":"1997-08-11", "act-1996-102":"1996-12-04"})

    def test_exact_act_number(self):
        self.r["id"] = "act-2005-088"
        with self.assertRaisesRegex(ValueError, "heading identity"):
            check.parse(self.text, self.r)

    def test_authority(self):
        self.r["url"] = self.r["url"].replace("gazette.nsw.gov.au", "gazette.nsw.gov.au.example.org")
        with self.assertRaisesRegex(ValueError, "authority"):
            check.parse(self.text, self.r)

    def test_authority_credentials(self):
        self.r["url"] = self.r["url"].replace("https://", "https://attacker@")
        with self.assertRaisesRegex(ValueError, "authority"):
            check.parse(self.text, self.r)

    def test_wrong_gazette_identity(self):
        self.r["gazette"] = 158
        with self.assertRaisesRegex(ValueError, "authority or identity"):
            check.parse(self.text, self.r)

    def test_section_six_is_not_commencement(self):
        with self.assertRaisesRegex(ValueError, "appointment clause"):
            check.parse(self.text.replace("section 2", "section 6"), self.r)

    def test_portion_is_not_whole_act(self):
        with self.assertRaisesRegex(ValueError, "appointment clause"):
            check.parse(self.text.replace("that Act commences", "section 4 of that Act commences"), self.r)

    def test_duplicate_appoint_is_ambiguous(self):
        with self.assertRaisesRegex(ValueError, "ambiguous"):
            check.parse(self.text + "\nappoint 1 January 2100", self.r)

    def test_date_conflict_is_not_silently_selected(self):
        r = copy.deepcopy(self.r)
        r["appointed"] = "2005-12-17"
        text = self.text.replace("appoint 16 December 2005", "appoint 17 December 2005")
        compact = check.normal(text)
        a,b = r["clause_span"]
        r["clause_sha256"] = check.digest(compact[a:b].encode())
        with self.assertRaisesRegex(ValueError, "conflicting appointment"):
            check.resolve([self.r,r], [self.text,text])

    def test_changed_extraction(self):
        with TemporaryDirectory() as tmp:
            p=Path(tmp)
            (p/"text").mkdir()
            (p/"receipts.json").write_text(json.dumps({"receipts":[self.r]}))
            (p/"text"/self.r["text_file"]).write_text(self.text + "changed")
            with self.assertRaisesRegex(ValueError, "extraction changed"):
                check.checked(p)

    def test_span_is_pinned(self):
        self.r["clause_span"][0] += 1
        with self.assertRaisesRegex(ValueError, "span changed"):
            check.parse(self.text, self.r)

    def test_exact_edition_binding(self):
        from starts.run import load
        _,rows,keys=load()
        facts=check.bound(rows,keys)
        self.assertEqual(len(facts),10)
        i=self.r["ordinal"]
        keys[i]=keys[i].replace("2011-07-08", "2011-07-09")
        with self.assertRaisesRegex(ValueError, "cross-edition"):
            check.bound(rows,keys)

    def test_publication_later_requires_review(self):
        self.r["appointed"] = "2005-12-15"
        text = self.text.replace("appoint 16 December 2005", "appoint 15 December 2005")
        with self.assertRaisesRegex(ValueError, "legal adjustment required"):
            check.parse(text, self.r)

    def find(self, ident):
        i = next(i for i,r in enumerate(self.records) if r["id"] == ident)
        return copy.deepcopy(self.records[i]), self.texts[i]

    def test_trove_authority(self):
        r,text = self.find("act-1995-068")
        r["url"] = r["url"].replace("trove.nla.gov.au", "trove.nla.gov.au.example.org")
        with self.assertRaisesRegex(ValueError, "authority"):
            check.parse(text,r)

    def test_trove_article_identity(self):
        r,text = self.find("act-1995-068")
        r["article"] = "231951945"
        with self.assertRaisesRegex(ValueError, "identity"):
            check.parse(text,r)

    def test_image_observation_required(self):
        r,text = self.find("act-1995-068")
        r.pop("image_observation")
        with self.assertRaisesRegex(ValueError, "image observation"):
            check.parse(text,r)

    def test_ocr_edits_are_not_silent(self):
        r,text = self.find("act-1992-080")
        r["ocr_edits"] = []
        with self.assertRaisesRegex(ValueError, "appointment clause"):
            check.parse(text,r)

    def test_ocr_edit_span_pinned(self):
        r,text = self.find("act-1992-080")
        r["ocr_edits"][0]["span"][0] += 1
        with self.assertRaisesRegex(ValueError, "OCR edit span"):
            check.parse(text,r)

    def test_missing_act_number_needs_crosswalk(self):
        r,text = self.find("act-1993-094")
        r.pop("identity_crosswalk")
        with self.assertRaisesRegex(ValueError, "heading identity"):
            check.parse(text,r)

    def test_crosswalk_is_bound_to_exact_act(self):
        r,text = self.find("act-1993-094")
        r["id"] = "act-1993-095"
        with self.assertRaisesRegex(ValueError, "crosswalk authority or identity"):
            check.parse(text,r)

    def test_crosswalk_authority(self):
        r,text = self.find("act-1993-094")
        r["identity_crosswalk"]["url"] = r["identity_crosswalk"]["url"].replace("legislation.nsw.gov.au", "example.org")
        with self.assertRaisesRegex(ValueError, "crosswalk authority"):
            check.parse(text,r)

    def test_wagga_is_held_even_without_label(self):
        r,text = self.find("act-1993-109")
        r.pop("withheld_reason")
        with self.assertRaisesRegex(ValueError, "legal adjustment required"):
            check.parse(text,r)
        self.assertEqual(check.parse(text,r,allow_prepublication=True),"1994-04-22")
        self.assertNotIn(r["id"],check.checked())
        from starts.run import load
        _,rows,keys = load()
        self.assertNotIn(r["ordinal"],check.bound(rows,keys))

    def test_trove_publication_is_not_appointment(self):
        r,text = self.find("act-1993-109")
        r["published"] = r["appointed"]
        with self.assertRaisesRegex(ValueError, "metadata identity"):
            check.parse(text,r)


if __name__ == "__main__":
    unittest.main()
