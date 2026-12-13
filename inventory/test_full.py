from hashlib import sha256
import unittest

import full


EXAMPLE = ("nsw_legislation:2024-11-21/act-1987-015", "primary_legislation",
           "new_south_wales", "nsw_legislation")


class Metadata(unittest.TestCase):
    def test_missing_publisher_id(self):
        with self.assertRaisesRegex(ValueError, "missing publisher ID"):
            full.compare({"a": "act"}, {"a": "act"}, ["b"])

    def test_typing_and_scope(self):
        self.assertEqual(full.index([EXAMPLE]), {"2024-11-21/act-1987-015": "act"})
        for col, bad in enumerate(["nsw_legislation:2024-02-31/act-1987-015",
                                   "secondary_legislation", "commonwealth", "nsw_caselaw"]):
            row = list(EXAMPLE)
            row[col] = bad
            with self.assertRaises(ValueError):
                full.index([row])

    def test_duplicates_and_disagreement(self):
        with self.assertRaisesRegex(ValueError, "duplicate"):
            full.index([EXAMPLE, EXAMPLE])
        with self.assertRaisesRegex(ValueError, "disagreement"):
            full.compare({"a":"sl"}, {"a":"epi"}, ["a"])
        self.assertEqual(full.compare({"a":"act", "b":"sl"}, {"b":"sl", "a":"act"}, ["b"]), ["a"])

    def test_bad_slice(self):
        for bad in (b"abc", b"abde"):
            with self.assertRaisesRegex(ValueError, "range digest"):
                full.validate_slice(bad, 1, 4, sha256(b"abcd").hexdigest())

    def test_locked_counts(self):
        import json
        result = json.loads((full.ROOT / "full.json").read_bytes())
        known = set((full.ROOT / "versions.txt").read_text().splitlines())
        addition = (full.ROOT / "extra.txt").read_bytes()
        ids = addition.decode("ascii").splitlines()
        self.assertEqual(sha256(addition).hexdigest(), result["additional_id_sha256"])
        self.assertEqual(ids, sorted(set(ids)))
        self.assertFalse(known.intersection(ids))
        self.assertEqual((len(known), len(ids)), (1855, 361))
        self.assertEqual(len(known.union(ids)), result["mirror_version_ids"])


class MirrorText(unittest.TestCase):
    def setUp(self):
        self.row = dict(version_id=EXAMPLE[0], type=EXAMPLE[1], jurisdiction=EXAMPLE[2], source=EXAMPLE[3],
                        date="2024-11-21", when_scraped="2025-01-01T23:00:00+11:00", text="Part 1\nA",
                        citation="Example (NSW)", mime="text/html",
                        url="https://legislation.nsw.gov.au/view/whole/html/inforce/2024-11-21/act-1987-015")
        self.known = {EXAMPLE[0]: sha256(self.row["text"].encode()).hexdigest()}

    def test_text_drift(self):
        from texts import assess
        data = assess([dict(self.row, text=self.row["text"]+" ")], self.known, set(self.known))
        self.assertEqual(data["viewer_different"], 1)
        self.assertEqual(data["viewer_exact"], 0)

    def test_mirror_only_is_not_confirmation(self):
        from texts import assess
        result = assess([self.row], {}, set(self.known))
        self.assertEqual((result["viewer_exact"], result["mirror_only"]), (0, 1))

    def test_missing_text_or_version(self):
        from texts import assess
        result = assess([dict(self.row, text="")], self.known, set(self.known))
        self.assertEqual(result["metadata_or_empty_text_failures"], 1)
        with self.assertRaisesRegex(ValueError, "missing version"):
            assess([], self.known, set(self.known))

    def test_dated_locator_with_missing_pdf_date(self):
        from texts import assess
        pdf = dict(self.row, date=None, mime="application/pdf")
        result = assess([pdf], {}, set(self.known))
        self.assertEqual(result["strict_viewer_checks_passed"], 0)
        self.assertEqual(result["pdf_date_unknown_with_dated_locator"], 1)
        self.assertEqual(result["documents_with_heading_candidates"], 1)
        inconsistent = dict(pdf, date="2024-11-20")
        self.assertEqual(assess([inconsistent], {}, set(self.known))["metadata_or_empty_text_failures"], 1)
