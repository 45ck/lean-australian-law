import unittest
from axiom_check import check


class AuditTest(unittest.TestCase):
    def test_allowlist(self):
        result = check("'a' does not depend on any axioms\n'b' depends on axioms: [propext, Quot.sound]", ["a", "b"])
        self.assertEqual(result, {"a": [], "b": ["Quot.sound", "propext"]})

    def test_admitted(self):
        with self.assertRaisesRegex(ValueError, "unapproved"):
            check("'a' depends on axioms: [sorryAx]", ["a"])

    def test_missing(self):
        with self.assertRaisesRegex(ValueError, "incomplete"):
            check("", ["a"])
