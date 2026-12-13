import json
import unittest
from .check import HERE, EVENTS, GAS, clauses, compare, outcome, repair


class Scope(unittest.TestCase):
    def test_missing_revocation(self):
        self.assertEqual(outcome(5,30,8,None,None),'?')
        self.assertEqual(outcome(5,30,8,None,True),'N')
        self.assertEqual(outcome(5,30,8,None,False),'Y')

    def test_counting_dispute(self):
        self.assertEqual([outcome(5,30,35,r,False) for r in [0,1,None]], ['N','Y','?'])

    def test_cap(self):
        for d in (0,31,999):
            self.assertEqual(outcome(1,d,20,0,False),'?')
        self.assertEqual(outcome(5,30,36,None,None),'N')
        self.assertEqual(outcome(5,30,4,None,False),'N')

    def test_order_footer(self):
        text='1 Name of Order\n5 Repeal\nA is repealed. FOOT'
        self.assertEqual(clauses(text,'FOOT'),'1 Name of Order 5 Repeal A is repealed.')
        for invalid in [text+text,text.replace('FOOT',''),text.replace('is repealed.', 'is')]:
            with self.assertRaises(ValueError):
                clauses(invalid,'FOOT')

    def test_observed_edits_only(self):
        with self.assertRaises(ValueError):
            repair('Commencement 1 May 2012')

    def test_disjoint(self):
        with self.assertRaises(ValueError):
            compare('a '*14,'b '*14)

    def test_no_date_substitution(self):
        self.assertTrue(all(e['upstream_date'] is None for e in EVENTS.values()))
        pin = json.loads((HERE/'evidence.json').read_bytes())
        self.assertEqual(pin['sources']['checked'],len(EVENTS))
        self.assertNotEqual(EVENTS[GAS]['day'],EVENTS[GAS]['locator'])
        self.assertEqual(pin['duration']['days_after_publication'],1015)
