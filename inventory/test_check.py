import unittest
from check import LABELS, page_rows, validate


def synthetic():
    return dict(version_id="nsw_legislation:2021-07-01/act-2011-035", date="2021-07-01 00:00:00",
                url="https://legislation.nsw.gov.au/view/whole/html/inforce/2021-07-01/act-2011-035",
                when_scraped="2024-09-01T00:00:01+10:00", citation="Example 2011 (NSW)",
                type="primary_legislation", source="nsw_legislation", jurisdiction="new_south_wales",
                mime="text/html", text="Sample")


class Inventory(unittest.TestCase):
    def test_version_url_mismatch(self):
        row = synthetic()
        row["url"] = row["url"].replace("2021-07-01", "current")
        with self.assertRaisesRegex(ValueError, "version URL mismatch"):
            validate(row)

    def test_date_disagreement(self):
        with self.assertRaisesRegex(ValueError, "date mismatch"):
            validate(dict(synthetic(), date="2021-06-30"))

    def test_classification(self):
        self.assertEqual(validate(synthetic())[:3], ("2021-07-01", "act-2011-035", "act"))
        for key, val in [("type", "decision"), ("source", "nsw_caselaw"), ("text", ""),
                         ("jurisdiction", "commonwealth"), ("when_scraped", "2024-09-01")]:
            with self.subTest(key=key), self.assertRaises(ValueError):
                validate(dict(synthetic(), **{key: val}))

    def test_as_made(self):
        row = synthetic()
        for key in ("url", "version_id"):
            row[key] = row[key].replace("2021-07-01", "asmade")
        with self.assertRaises(ValueError):
            validate(row)
        self.assertEqual(validate(dict(row, date=None))[0], "asmade")

    def test_truncated_page(self):
        items = [{"row_idx": i, "row": synthetic(), "truncated_cells": []} for i in range(55)]
        page = dict(partial=True, num_rows_total=1855, rows=items)
        self.assertEqual(len(list(page_rows(page, 1800))), 55)
        items[-1]["truncated_cells"] = ["text"]
        with self.assertRaisesRegex(ValueError, "truncated"):
            list(page_rows(page, 1800))
        items.pop()
        with self.assertRaisesRegex(ValueError, "incomplete"):
            list(page_rows(page, 1800))

    def test_heading_candidates_exclude_running_prose(self):
        self.assertEqual(LABELS.findall("\nPart 1 Opening\nsee Schedule 8 above\n Division 2A"),
                         ["Part", "Division"])
