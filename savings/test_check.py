"""Regression cases for historical NSW tenancy questions."""
from datetime import timedelta
import os
from unittest import TestCase

from .check import DEC, MAY, END, STARTS, SOURCE, oracle, run, notice, rent, compare
from .evidence import UNITS, digest, verify_samples

DAY = timedelta(days=1)


class TenancyTests(TestCase):
    def test_commencement_partition(self):
        self.assertEqual(sorted(n for group in STARTS.values() for n in group),list(range(1,25)))
        self.assertNotEqual(STARTS['20241031'],STARTS['20241213'])

    def test_no_retrojection(self):
        self.assertEqual(rent(DEC-DAY, DEC-DAY,'short',True,False),'-')
        self.assertEqual(notice(MAY-DAY,MAY-DAY,True),'-')
        self.assertEqual(notice(END+DAY,MAY,True),'-')

    def test_fixed_term_boundaries(self):
        self.assertEqual(rent(DEC,DEC-DAY,'short',True,False),'0111')
        self.assertEqual(rent(DEC,DEC,'short',True,False),'1000')
        self.assertEqual(rent(DEC,DEC-DAY,'long',True,False),'1000')
        self.assertEqual(rent(DEC,None,'short',True,None),'????')
        self.assertEqual(rent(DEC,DEC+DAY,'short',True,False),'-')

    def test_notice_scopes(self):
        self.assertEqual(notice(MAY,MAY-DAY,False),'011')
        self.assertEqual(notice(MAY,MAY-DAY,None),'?11')
        self.assertEqual(notice(MAY,MAY,None),'000')
        self.assertEqual(notice(MAY,None,False),'0??')

    def test_silent_change_or_truncation(self):
        lines = [out for key,out in oracle()]
        for modified in (lines[:-1], lines+['x'], ['x']+lines[1:]):
            with self.assertRaises(ValueError):
                compare(modified)

    def test_passage_change(self):
        samples = dict(instruction=UNITS.copy(), consolidation=UNITS.copy(), former42='former')
        units = {u:dict(sha256=digest(u)) for u in UNITS}
        samples['consolidation'][-1] += ' changed'
        with self.assertRaisesRegex(ValueError,'Sch2.36'):
            verify_samples(samples,units)

    def test_saved_fixed_term_requires_amount_or_method(self):
        # Test the actual Lean implementation. A switch permits a reproducible
        # mutation trial without changing the working tree.
        model = SOURCE.read_text()
        if os.environ.get('TENANCY_MUTANT') == 'invert-specification':
            self.assertEqual(model.count('(neg specifiesAmountOrMethod)'),1)
            model = model.replace('(neg specifiesAmountOrMethod)','specifiesAmountOrMethod')
        body = model.split('def main : IO Unit')[0]
        probe = '''open Tenancies
#eval showRow (rent 20241213 (some 20241212) .underTwoYears (some true) (some false))
#eval showRow (rent 20241213 (some 20241212) .underTwoYears (some true) (some true))
'''
        self.assertEqual(run(body+probe).splitlines(),['"0111"','"0110"'])

    def test_query_parsing(self):
        from argparse import Namespace
        from .query import expression, decode, optional_day
        for value in ['2025-02-29', 'invalid', '2025-03-01)']:
            with self.assertRaises(ValueError):
                optional_day(value)
        args = Namespace(name='notice',as_of='2025-05-19',given='?',under84to87='no')
        self.assertEqual(expression(args),'notice 20250519 none (some false)')
        self.assertEqual(decode('notice','"0??"'),
                         dict(oldAct36_1=False, protection36_2=None, oldSection111=None))
        with self.assertRaises(ValueError):
            decode('notice','"00"')
