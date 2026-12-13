from copy import deepcopy
import json
import unittest
from unittest.mock import patch

from dates import recover as r

SAMPLE = dict(version_id="nsw_legislation:2025-03-10/sl-2022-0358",
              source="nsw_legislation", jurisdiction="new_south_wales", date=None,
              url="https://legislation.nsw.gov.au/view/whole/html/inforce/2025-03-10/sl-2022-0358",
              when_scraped="2025-03-09T18:35:00+00:00", mime="application/pdf",
              text="Commences on 1 September 2022. Published LW 1 July 2022")


class EvidenceTests(unittest.TestCase):
    def test_collection_is_not_publication(self):
        _, rec = r.recover(SAMPLE)
        self.assertEqual(rec["day"], "2022-07-01")
        self.assertEqual(rec["locator"], "2025-03-10")
        self.assertIsNone(rec["upstream_date"])
        self.assertEqual(SAMPLE["text"][rec["start"]:][:rec["length"]], "Published LW 1 July 2022")

    def test_ambiguous_missing_invalid(self):
        for body in ("Commences 1 July 2022", "Published LW 31 June 2022",
                     SAMPLE["text"]+" Published LW 1 August 2022", "Assented to 1 July 2022"):
            with self.assertRaises(ValueError):
                r.recover(dict(SAMPLE, text=body))

    def test_wrong_location_or_cohort(self):
        for update in (dict(date="2022-07-01"), dict(when_scraped="2025-03-10T23:00:00+00:00"),
                       dict(mime="text/html"), dict(url="https://example.org")):
            with self.assertRaises(ValueError):
                r.recover(dict(SAMPLE, **update))

    def test_repeated_stamp(self):
        stamp = "Published Gazette No 18 of 16 February 2018"
        self.assertEqual(r.extract("sl-2018-0050", stamp+"\n"+stamp)[:2],
                         ("gazette_publication", "2018-02-16"))

    def test_deeming_requires_specific_parent(self):
        with self.assertRaisesRegex(ValueError, "chain"):
            r.extract(r.REG, r.PARENT.replace("Schedule 3", "Schedule 4"))
        self.assertEqual(r.extract(r.REG, r.PARENT)[:2], (r.DEEMED, "2013-07-01"))
        with self.assertRaisesRegex(ValueError, "explicit date"):
            r.extract("sl-2013-0368", r.PARENT)

    def test_snapshot_and_change(self):
        events = json.loads((r.BASE / "events.json").read_text())
        anchors = json.loads((r.BASE / "official.json").read_text())
        result = r.verify(events, anchors)
        self.assertEqual(sum(result["events"].values()), 70)
        self.assertEqual(result["events"]["assent"], 3)
        self.assertEqual(result["events"][r.DEEMED], 1)
        altered = deepcopy(events)
        altered["act-1993-031"]["day"] = "1993-06-09"
        with self.assertRaisesRegex(ValueError, "comparison mismatch"):
            r.verify(altered, anchors)


def control():
    name = "test_collection_is_not_publication"
    select = r.recover

    def defective(item):
        k, rec = select(item)
        return k, dict(rec, day=rec["locator"])

    with patch.object(r, "recover", defective):
        red = EvidenceTests(name).run()
    if red.errors or len(red.failures) != 1 or not all(
            d in red.failures[0][1] for d in ("2025-03-10", "2022-07-01")):
        raise RuntimeError("wrong or surviving date mutation")
    if not EvidenceTests(name).run().wasSuccessful():
        raise RuntimeError("unmodified date check failed")
    print(name, "rejected the collector date and accepted the labelled publication date")


if __name__ == "__main__":
    control()
