import unittest
from tempfile import TemporaryDirectory
from pathlib import Path
from retrospective.check import compare,all_values,run,LEAN


class Validation(unittest.TestCase):
    def test_future_law_cannot_leak(self):
        with TemporaryDirectory() as d:
            bad=Path(d)/"Bad.lean"
            bad.write_text(LEAN.read_text().split('theorem before_assent')[0].replace("known ≥ assent ∧ atDay","known ≥ 1 ∧ atDay")+
                           "def code :"+LEAN.read_text().split("def code :")[1])
            with self.assertRaisesRegex(ValueError,"row 268 differs: 730851 vs"):
                compare(run(bad))
        self.assertEqual(compare(run()),4544)

    def test_unknown_power(self):
        self.assertIsNone(all_values(True,None,True))
        self.assertFalse(all_values(False,None,True))
