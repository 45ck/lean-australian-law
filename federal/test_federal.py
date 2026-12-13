import unittest
from federal.verify import keyed, resolve, registration


class Dates(unittest.TestCase):
    def test_missing(self):
        with self.assertRaisesRegex(ValueError,"incomplete"):
            keyed({"value":[]},["X"],"id")

    def test_duplicates(self):
        with self.assertRaisesRegex(ValueError,"duplicate"):
            keyed({"value":[{"id":"X"},{"id":"X"}]},["X"],"id")

    def test_original(self):
        key="F2013C00281"
        title="F2013L00065"
        mapping={key:{"registerId":key,"titleId":title,"registeredAt":"2013-05-29T09:32:55.9100000"}}
        self.assertEqual(resolve(key,mapping),title)

    def test_unregistered(self):
        item={"id":"F2013L00065","asMadeRegisteredAt":None,"makingDate":"2013-01-01"}
        self.assertEqual(registration(item["id"],item),"-")

    def test_wrong_title(self):
        item={"id":"F2013L00065","asMadeRegisteredAt":"2013-01-01"}
        with self.assertRaisesRegex(ValueError,"different title"):
            registration("F2013C00281",item)
