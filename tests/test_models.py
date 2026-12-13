from datetime import date
import itertools
import json
from pathlib import Path
import tempfile
import unittest
from compare import group, classify, rows, pair
from nsw.commencement import decide, run
from crosscheck import ordinals


class Tests(unittest.TestCase):
    def test_history(self):
        historical = json.loads(Path("nsw/commencement.json").read_bytes())["history"]
        for p in ("original81", "originalSchedule1"):
            self.assertEqual(run()[p]["date"], historical[p])

    def test_reused_number_is_distinct(self):
        self.assertEqual(run()["replacementSchedule1"], {"status": "outside_scope"})

    def test_missing_is_unknown(self):
        for a, b in [(None, "1987-09-01"), ("1987-09-01", None), (None, None)]:
            self.assertEqual(decide("original81", a, b), {"status": "unknown"})

    def test_ordering_and_equality(self):
        for a, b in itertools.product(ordinals()[1:], repeat=2):
            dt = lambda x: date.fromordinal(x).isoformat()
            self.assertEqual(decide("original81", dt(a), dt(b))["date"], dt(max(a,b)))

    def test_bad_date(self):
        with self.assertRaises(ValueError):
            decide("original81", "1987-02-30", "1987-09-01")

    def test_pair_precision(self):
        a = dict(source_series_id="C1", source_path="/s/1/ss/4", target_series_id="C2", target_path="/s/4")
        b = dict(provision_id="/au/act/C1/1/4", target_id="/au/act/C2/4")
        self.assertEqual(classify([a], [b]), "same_designators")
        self.assertEqual(classify([a, a], [b]), "multiple_rows")
        a["source_path"] = "/s/1/ss/2"
        self.assertEqual(classify([a], [b]), "different_designators")
        a["source_path"] = "/s/1/def/rate"
        self.assertEqual(classify([a], [b]), "path_unparsed")
        b["provision_id"] = "/au/act/C1/sch1/4"
        self.assertIsNone(pair(b, False)[0])

    def test_isolate_transitions(self):
        a = dict(family="cross_reference", basis="proved", context="transitional",
                 source_series_id="C1", source_path="/s/2", target_series_id="C2", target_path="/s/1")
        self.assertEqual(group([a], True)[1]["selected_rows"], 0)

    def test_duplicate_id_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "rows"
            f.write_text('{"id":"a"}\n' * 2)
            with self.assertRaisesRegex(ValueError, "repeated"):
                list(rows(f, "id"))
