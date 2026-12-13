import copy
import json
import tempfile
import unittest
from pathlib import Path

from research.history import load, receipt, verify

NSW = "NSW/1987-015/Sch1"
CTH = "C1901A00002/s15AA"
RETRO = "C2011A00129/Sch3-Pt1"


class History(unittest.TestCase):
    def setUp(self):
        self.data = load()

    def query(self, k, d, a=None):
        return receipt(self.data, k, d, a or d)

    def test_schedule_reuse(self):
        for day, expected in (("1987-08-31", None), ("1987-09-01", "original-schedule"),
                              ("1999-12-02", "original-schedule"), ("1999-12-03", "retired-schedule"),
                              ("2022-04-12", "retired-schedule"), ("2022-04-13", "new-schedule")):
            self.assertEqual((self.query(NSW, day)["event"] or {}).get("id"), expected, day)

    def test_no_resurrection(self):
        self.assertEqual(self.query(NSW, "2004-02-29")["state"], "repealed")

    def test_no_hindsight(self):
        self.assertEqual(self.query(RETRO, "2011-02-22", "2011-11-02")["state"], "no_visible_event")
        self.assertEqual(self.query(RETRO, "2011-02-22", "2011-11-03")["state"], "commencement_recorded")
        self.assertEqual(self.query(RETRO, "2011-02-21", "2011-11-03")["state"], "no_visible_event")

    def test_amendment_boundary(self):
        for d, edition in (("1981-06-12", "1981"), ("1984-06-11", "1981"),
                           ("1984-06-12", "1984"), ("2011-12-26", "1984"), ("2011-12-27", "2011")):
            self.assertEqual(self.query(CTH, d)["event"]["id"], "purpose-" + edition)

    def test_scope(self):
        for k, d in ((NSW, "2022-12-22"), ("NSW/1987-015/Sch2", "2022-04-14"),
                     ("VIC/1987-015/Sch1", "2000-01-01")):
            self.assertEqual(self.query(k, d)["state"], "outside_scope")
        with self.assertRaises(ValueError):
            self.query(CTH, "2001-02-29")

    def test_tampering_and_invalidation(self):
        p = copy.deepcopy(self.query(NSW, "2022-12-21"))
        self.assertTrue(verify(self.data, p))
        for k in p:
            self.assertFalse(verify(self.data, dict(p, **{k: "2001-02-02"})))
        self.data["events"][0]["span"] += " edited"
        self.assertFalse(verify(self.data, p))

    def test_invalid_history(self):
        with tempfile.TemporaryDirectory() as tmp:
            f = Path(tmp) / "case.json"
            for change in ({"span": ""}, {"kind": "repeal"}, {"id": "new-schedule"},
                           {"effective": "1999-12-03"}, {"known": "1998-02-29"}):
                data = copy.deepcopy(self.data)
                data["events"][0].update(change)
                f.write_text(json.dumps(data))
                with self.assertRaises(ValueError):
                    load(f)
