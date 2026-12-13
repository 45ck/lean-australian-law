import json
from unittest import TestCase
from editions.check import HERE, candidates, verify, locate


class Editions(TestCase):
    def test_no_compilation_substitution(self):
        p = json.loads((HERE/'results.json').read_bytes())
        key = next(iter(p['external']))
        p['observations'][key]['compilation'] = p['external'][key][0][1]
        with self.assertRaisesRegex(ValueError,'date substitution'):
            verify(p['observations'],p['external'])

    def test_different_plan_day(self):
        body = ('This Order commences on the day it is published on the NSW legislation website. '
                'This Plan commences on the day of 1 July 2020.')
        rows = candidates(body,dict(day='2020-06-30', event='legislation_website_publication'),None)
        self.assertEqual([(a[0],a[2]) for a in rows],[('Order','2020-06-30'),('Plan','2020-07-01')])

    def test_no_uncorroborated_ocr(self):
        self.assertEqual(candidates('This Plan commences on | July 2020.',{},None),[])

    def test_wrong_publication_basis(self):
        with self.assertRaisesRegex(ValueError,'wrong publication type'):
            candidates('This Order commences on the day it is published in the Gazette.',
                       dict(event='legislation_website_publication'),None)

    def test_repeated_heading(self):
        self.assertEqual(locate('A'*500,'A'*490),[])

    def test_proclamation_open(self):
        self.assertEqual(candidates('This Act commences on a day appointed by proclamation.',{},None),[])
