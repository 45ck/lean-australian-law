import unittest
from current.pending import pair
from current.test_census import observation


class PendingTests(unittest.TestCase):
    def setUp(self):
        self.current=observation(registerId=None,registeredAt=None,isLatest=False,
                                 hasUnincorporatedAmendments=True)
        self.old=observation(registerId='C2024C00001',start='2024-01-01T00:00:00',
                             retrospectiveStart='2024-01-01T00:00:00',isCurrent=False)
        self.expected={self.current['titleId']:self.current}

    def test_previous_text_remains_previous(self):
        rows=[dict(self.current,name='Act',reasons=[]),dict(self.old,name='Act',reasons=[])]
        result=pair(rows,self.expected)[self.current['titleId']]
        self.assertFalse(result['current_text_available'])
        self.assertEqual(result['amendment_application'],'not_reconstructed')

    def test_cannot_promote_predecessor(self):
        rows=[dict(self.current,name='Act',reasons=[]),dict(self.old,name='Act',reasons=[],isCurrent=True)]
        with self.assertRaisesRegex(ValueError,'ambiguous'):pair(rows,self.expected)

    def test_changed_current_edition_requires_new_capture(self):
        rows=[dict(self.current,name='Act',reasons=[],start='2026-04-01T00:00:00'),
              dict(self.old,name='Act',reasons=[])]
        with self.assertRaisesRegex(ValueError,'changed during capture'):pair(rows,self.expected)

    def test_missing_predecessor_and_duplicate_rejected(self):
        row=dict(self.current,name='Act',reasons=[])
        for records in ([row],[row,row]):
            with self.subTest(records=len(records)),self.assertRaisesRegex(ValueError,'ambiguous'):
                pair(records,self.expected)


if __name__=='__main__':unittest.main()
