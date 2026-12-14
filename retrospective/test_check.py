import unittest
from tempfile import TemporaryDirectory
from pathlib import Path
from retrospective.check import compare,all_values,run,LEAN
import subprocess


class Validation(unittest.TestCase):
    def test_validation_reaches_earlier_act_after_assent(self):
        # Section 6 commences at assent but expressly gives past acts earlier validity.
        with TemporaryDirectory() as d:
            source=Path(d)/'PastAct.lean'
            source.write_text(LEAN.read_text().split('def main : IO Unit :=')[0]+
                '\ndef main : IO Unit := IO.println (code (cth assent dissolution (some true) (some true)))\n')
            result=subprocess.check_output(['lake','env','lean','--run',str(source)],
                                            cwd=LEAN.parent.parent,text=True)
        self.assertEqual(result.strip(),'Y')

    def test_future_law_cannot_leak(self):
        with TemporaryDirectory() as d:
            bad=Path(d)/"Bad.lean"
            bad.write_text(LEAN.read_text().split('theorem before_assent')[0].replace("known ≥ assent ∧ atDay","known ≥ 1 ∧ atDay")+
                           "def code :"+LEAN.read_text().split("def code :")[1])
            with self.assertRaisesRegex(ValueError,"row 268 differs: 730851 vs"):
                compare(run(bad))
        self.assertEqual(compare(run()),13292)

    def test_unknown_power(self):
        self.assertIsNone(all_values(True,None,True))
        self.assertFalse(all_values(False,None,True))
