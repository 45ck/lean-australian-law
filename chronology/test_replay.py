from collections import Counter
import json
import unittest

from chronology.data import HERE, dates_and_pages, split
from chronology.amendments import once
from chronology.replay import check67, compare_amounts, variant
from chronology.interim import oracle


class Chronology(unittest.TestCase):
    def test_only_label_removed(self):
        check67("67 (3) Z (4) Y", "67 (3) Z Y")
        with self.assertRaisesRegex(ValueError, "beyond the label"):
            check67("67 (3) Z (4) Y", "67 (3) Z X")

    def test_duplicated_label(self):
        with self.assertRaises(ValueError):
            check67("67 (4) A (4) B", "67 A B")

    def test_stale_target(self):
        for base in ("X", "A A"):
            with self.assertRaises(ValueError):
                once(base,"A","B")

    def test_publication_conflict(self):
        marker = "\n[NSWGG-2025-1-2] NSW Government Gazette "
        with self.assertRaisesRegex(ValueError,"inconsistent publication"):
            dates_and_pages("text"+marker+"2 May 2025\fnew"+marker+"3 May 2025",("2025","1","2"))

    def test_disjoint_notice(self):
        page = "text\n[NSWGG-2025-1-2] NSW Government Gazette 2 May 2025"
        with self.assertRaisesRegex(ValueError,"split notice"):
            dates_and_pages(page+"\fother\f"+page,("2025","1","2"))

    def test_duplicate_rule(self):
        with self.assertRaisesRegex(ValueError,"duplicate rule"):
            split("1 text\n2 text\n2 more")

    def test_repeated_amount(self):
        differences=compare_amounts(["$1","$2","$1"],["$1","$3","$1"])
        self.assertEqual(differences,[dict(expected_at=2,seen_at=2,expected=["$2"],seen=["$3"])])

    def test_spaces_are_visible(self):
        self.assertEqual(variant("a b","ab"),"spacing")
        self.assertEqual(variant("ab","ab."),"final_point")
        self.assertEqual(variant("ab","ba"),"review")

    def test_ledger_agrees(self):
        rows=[s.split("\t") for s in (HERE/"history.tsv").read_text().splitlines()[1:]]
        self.assertEqual(len(set((r[0],r[1]) for r in rows)),len(rows))
        data=json.loads((HERE/"report.json").read_bytes())
        for day,counts in data["snapshot_counts"].items():
            self.assertEqual(Counter(r[3] for r in rows if r[0]==day),counts)
        self.assertEqual({r[4] for r in rows if r[1]=="67" and r[0].startswith("2026")},
                         {data["rule67"]["compiled"]})

    def test_completion_count(self):
        outputs=list(oracle())
        self.assertEqual(len(outputs),3**7)
        self.assertEqual(outputs[0],"??????")
        self.assertEqual(outputs[-1],"100000")
