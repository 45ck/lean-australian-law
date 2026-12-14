"""Failures that would give a researcher an incomplete or mixed-date inventory."""
import unittest

from nsw_inventory.catalogue import (department_page, main_page, source_key, compare,
                                     classification, checked)


PAGE = '''<h2>Titles in force (2)</h2>
<p>As at 12 December 2026, 4:46 AM AEDT.</p>
<details><summary><strong>Acts (1)</strong></summary><ul><li>
<a href="https://legislation.nsw.gov.au/view/html/inforce/current/act-1987-015">Interpretation Act 1987</a>
</li></ul></details>
<details><summary><strong>Statutory instruments (regulations, rules, by-laws, orders) (1)</strong></summary>
<ul><li><a href="https://legislation.nsw.gov.au/view/html/inforce/current/sl-2020-0504">Payment Regulation</a></li></ul></details>'''
EXPECTED = dict(act=1, instruments=1, total=2)
AS_AT = "2026-12-12T04:46+11:00"


class ParserTests(unittest.TestCase):
    def test_complete(self):
        self.assertEqual(len(department_page(PAGE, EXPECTED, AS_AT)), 2)

    def test_truncated_department(self):
        broken = PAGE[:PAGE.index('<details><summary><strong>Statutory')]
        with self.assertRaisesRegex(ValueError, 'department counts disagree'):
            department_page(broken, EXPECTED, AS_AT)

    def test_missing_title(self):
        broken = PAGE.replace('<ul><li><a href="https://legislation.nsw.gov.au/view/html/inforce/current/sl-2020-0504">Payment Regulation</a></li></ul>', '')
        with self.assertRaisesRegex(ValueError, 'truncated title section'):
            department_page(broken, EXPECTED, AS_AT)

    def test_mixed_timestamp(self):
        with self.assertRaisesRegex(ValueError, 'mixed source timestamps'):
            department_page(PAGE.replace('12 December', '13 December'), EXPECTED, AS_AT)

    def test_duplicate_same_department(self):
        broken = PAGE.replace('sl-2020-0504', 'act-1987-015').replace(
            'Statutory instruments (regulations, rules, by-laws, orders)', 'Acts')
        with self.assertRaisesRegex(ValueError, 'duplicate title section'):
            department_page(broken, EXPECTED, AS_AT)

    def test_foreign_link(self):
        with self.assertRaisesRegex(ValueError, 'non-canonical'):
            department_page(PAGE.replace('legislation.nsw.gov.au', 'example.org'), EXPECTED, AS_AT)

    def test_wrong_family(self):
        with self.assertRaisesRegex(ValueError, 'wrong family'):
            department_page(PAGE.replace('sl-2020-0504', 'epi-2020-0504'), EXPECTED, AS_AT)

    def test_opaque_epilogue_id_is_preserved(self):
        self.assertEqual(source_key('https://legislation.nsw.gov.au/view/html/inforce/current/epi-2006-155a'), 'epi-2006-155a')
        self.assertNotEqual(source_key('https://legislation.nsw.gov.au/view/html/inforce/current/epi-2006-0155'), 'epi-2006-155a')

    def test_membership_partition(self):
        r = compare({'act-1987-015', 'sl-2019-0001'}, {'act-1987-015': {}, 'epi-2006-155a': {}})
        self.assertEqual((r['both'], r['twin_only'], r['outside_only'], r['union']), (1, 1, 1, 3))
        self.assertEqual([classification(a,b) for a,b in [(True,True),(True,False),(False,True),(False,False)]], ['B','T','E','-'])

    def test_committed_catalogue(self):
        a, b, r = checked()
        self.assertEqual((len(a),len(b),len(a|b.keys())), (1892,1635,1927))
        self.assertEqual(len(r['new_discovery_ids']), 13)


class QueryTests(unittest.TestCase):
    def test_repeal_finding_is_visible(self):
        from nsw_inventory.evidence import lookup
        r = lookup('act-1994-092')
        self.assertEqual(r['membership'], 'T')
        self.assertEqual(r['findings'][0]['event_day'], '2023-10-01')
        self.assertEqual(r['findings'][0]['kind'], 'agency_repeal')
        self.assertEqual(r['legal_status'], 'unassessed')

    def test_historical_current_heading_not_current_force(self):
        from nsw_inventory.evidence import lookup
        r = lookup('sl-2013-0350')
        self.assertEqual(r['findings'][0]['kind'], 'spent_note')
        self.assertEqual(r['findings'][0]['source_day'], '2025-10-03')
        self.assertEqual(r['legal_status'], 'unassessed')

    def test_related_view_preserves_both_ids(self):
        from nsw_inventory.evidence import lookup
        a, b = lookup('epi-2006-0155'), lookup('epi-2006-155a')
        self.assertEqual(a['membership'], b['membership'])
        self.assertEqual(b['findings'][0]['related_id'], a['id'])
        self.assertNotEqual(a['id'], b['id'])

    def test_unknown_id_has_no_invented_evidence(self):
        from nsw_inventory.evidence import lookup
        r = lookup('act-1800-999')
        self.assertEqual((r['membership'], r['legal_status'], r['findings']), ('-', 'unassessed', []))


if __name__ == '__main__':
    unittest.main()
