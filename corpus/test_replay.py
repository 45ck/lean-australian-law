from collections import Counter
from itertools import product
import unittest

from replay import END, count_entry, read_refs, section, valid


NAME = "AuLaw.Act.C1.«7»"
ROW = '  ⟨⟨AuLaw.Act.C1.«7», "", none⟩, ⟨AuLaw.Act.C1.«7», "1/a", some 0⟩⟩]'
TEXT = """import AuLaw.Kernel.Basic
import AuLaw.Act.C1.S0

namespace AuLaw.Act.C1.Refs0
open AuLaw

/-- Sample -/
noncomputable def refs : List Ref := [
""" + ROW + "\n" + END + "\n\nend AuLaw.Act.C1.Refs0\n"


class ReferenceReplay(unittest.TestCase):
    def setUp(self):
        self.index = {NAME: (True, [("1/a", True), ("1/a", False), ("2", True)])}

    def test_repealed_target_at_exact_position(self):
        loc = NAME, '"1/a"', "some 1"
        self.assertTrue(valid(self.index, loc, False))
        self.assertFalse(valid(self.index, loc, True))

    def test_inactive_unit_excluded_from_live_summary(self):
        counts = Counter()
        count_entry(counts, "act", (True, [("a", True)]))
        count_entry(counts, "act", (False, [("b", True)]))
        self.assertEqual(counts["act_units"], 1)
        self.assertEqual(counts["act_provisions"], 2)
        self.assertEqual(counts["act_units_not_in_force"], 1)

    def test_inactive_unit_and_empty_path(self):
        self.index[NAME] = (False, [("1/a", True)])
        self.assertTrue(valid(self.index, (NAME, '""', 'none'), False))
        self.assertFalse(valid(self.index, (NAME, '""', 'none'), True))
        self.assertFalse(valid(self.index, (NAME, '"1/a"', 'some 0'), True))

    def test_bad_pointer_or_missing_unit(self):
        for loc in [(NAME, '"1/a"', "some 2"), (NAME, '"1/a"', "some 3"),
                    (NAME, '"1/a"', "none"), ("missing", '""', "none")]:
            self.assertFalse(valid(self.index, loc, False))

    def test_positions_against_enumerated_places(self):
        # A set of legal (path, position) pairs provides a second implementation.
        for live, first, second in product((False, True), repeat=3):
            subs = [("a", first), ("a", second), ("b", True)]
            existing = {("", None)} | {(p, i) for i, (p, _) in enumerate(subs)}
            active = {("", None)} | {(p, i) for i, (p, ok) in enumerate(subs) if ok}
            if not live:
                active.clear()
            for path, i in product(("", "a", "b", "missing"), (None, 0, 1, 2, 3)):
                loc = NAME, f'"{path}"', "none" if i is None else f"some {i}"
                for dst, oracle in [(False, existing), (True, active)]:
                    self.assertEqual(valid({NAME: (live, subs)}, loc, dst), (path, i) in oracle)

    def test_reference_list(self):
        [(src, dst)] = read_refs(TEXT, "AuLaw.Act.C1", "R0")
        self.assertTrue(valid(self.index, src, False))
        self.assertTrue(valid(self.index, dst, True))

    def test_malformed_records_do_not_disappear(self):
        for text in [TEXT.replace(ROW, ""), TEXT.replace("some 0", "some -1"),
                     TEXT.replace("some 0", "some 0 extra"), TEXT.replace(END, ""),
                     TEXT.replace(ROW, ROW + "\n" + ROW)]:
            with self.assertRaises(ValueError):
                list(read_refs(text, "AuLaw.Act.C1", "R0"))

    def test_section_escaping_and_unknown_encodings(self):
        line = r'noncomputable def «7» : Sec := ⟨"/au/act/C1/7", .inForce, [("a\", b", .repealed)]⟩'
        self.assertEqual(section(line, "/au/act/C1/"), ("7", (True, [('a", b', False)])))
        for bad in [line.replace(".repealed", ".bad"), line.replace("7»", "8»"),
                    line.replace(")]", "), ]"), line.replace('a\\"', 'a\\q')]:
            with self.assertRaises(ValueError):
                section(bad, "/au/act/C1/")


if __name__ == "__main__":
    unittest.main()
