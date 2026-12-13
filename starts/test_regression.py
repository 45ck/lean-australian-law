"""Exercise the actual Lean command against historic failure cases."""
from datetime import date
import unittest
from starts.run import load, lookup, lean


class Regression(unittest.TestCase):
    def test_late_proclamation(self):
        # First applicable + absent case, base 100, complete, appointment 100, published 101.
        result = lean(b"").decode().splitlines()
        self.assertEqual(result[8*84+4+19+1+3+2],"101")

    def test_title_event(self):
        data,rows,keys=load()
        result=lookup(data,rows,keys,"federal_register_of_legislation:F2019L01021",[],None)
        self.assertEqual(result["candidate_day"],"2019-07-31")

    def test_conflict(self):
        data,rows,keys=load()
        result=lookup(data,rows,keys,"federal_register_of_legislation:C2004A03790",[],None)
        self.assertIsNone(result["candidate_day"])
