"""Reject stale editions, source conflicts and incomplete enumerations."""
import copy
import unittest
from unittest.mock import patch
from current.census import FIELDS, assessment, collect, decode, encode, validate


def observation(**changes):
    row = dict(titleId='C1901A00002', registerId='C2026C00117',
               start='2026-03-28T00:00:00', retrospectiveStart='2026-03-28T00:00:00',
               end=None, retrospectiveEnd=None, isCurrent=True, isLatest=True,
               registeredAt='2026-04-01T15:00:04.7906432', status='InForce',
               hasUnincorporatedAmendments=False)
    return dict(row, **changes)


class Reader:
    def __init__(self, pages):
        self.pages = iter(pages)
        self.receipts = {}
        self.urls = []
    def read(self, name, url):
        self.urls.append(url)
        self.receipts[name] = {}
        return next(self.pages)


class CensusTests(unittest.TestCase):
    def test_existing_title_does_not_cover_new_compilation(self):
        # The archive's old edition of the same Act cannot fill the current edition.
        self.assertEqual(assessment(observation(), {'C1901A00002','C2024C00255'}), 'register_id_absent')

    def test_pending_amendments_block_complete_text_claim(self):
        self.assertEqual(assessment(observation(hasUnincorporatedAmendments=True),
                                    {'C2026C00117'}), 'unincorporated_amendments')

    def test_latest_registered_is_not_necessarily_current(self):
        self.assertEqual(assessment(observation(isCurrent=False), {'C2026C00117'}), 'filter_conflict')

    def test_unregistered_current_has_no_fallback(self):
        self.assertEqual(assessment(observation(registerId=None, isLatest=False),
                                    {'C1901A00002'}), 'unregistered_current')

    def test_filter_does_not_override_returned_status(self):
        self.assertEqual(assessment(observation(status='Repealed'), {'C2026C00117'}), 'filter_conflict')

    def test_short_pages_keep_server_offsets(self):
        a = observation(titleId='C1901A00002')
        b = observation(titleId='C1901A00006')
        c = Reader([{'@odata.count':3,'value':[a]}, {'@odata.count':3,'value':[b]}])
        rows,total=collect(c,size=2)
        self.assertEqual((len(rows),total),(2,3))
        self.assertIn('$skip=2',c.urls[1])

    def test_duplicate_and_count_drift_stop_capture(self):
        a=observation()
        for second in ({'@odata.count':2,'value':[a]},
                       {'@odata.count':3,'value':[observation(titleId='C1901A00006')]}):
            with self.assertRaises(ValueError):
                collect(Reader([{'@odata.count':2,'value':[a]},second]),size=1)

    def test_continuation_cannot_be_ignored(self):
        with self.assertRaisesRegex(ValueError,'continuation'):
            collect(Reader([{'@odata.nextLink':'https://example.test/next',
                             '@odata.count':1,'value':[observation()]}]))

    def test_ledger_round_trip_and_bad_flag(self):
        rows=[observation(),observation(registerId=None,registeredAt=None)]
        raw=encode(rows)
        self.assertEqual(decode(raw),rows)
        with self.assertRaisesRegex(ValueError,'bad flag'):
            decode(raw.replace(b'\t1\t1\t',b'\ttrue\t1\t',1))

    def test_schema_changes_are_visible(self):
        with self.assertRaisesRegex(ValueError,'schema'):
            validate(dict(observation(),newField=True))


if __name__=='__main__':
    unittest.main()
