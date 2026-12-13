import unittest
from whole.locate import hits


class Locations(unittest.TestCase):
    def test_utf8_offsets(self):
        body = "§ 12. Sunrise. TRANSITIONAL provision. Expiry."
        rows = list(hits(body))
        self.assertEqual([r[:2] for r in rows], [("transition","transitional"),("expiry","expiry")])
        for _, word, start, end in rows:
            self.assertEqual(body.encode()[start:end].decode().lower(), word)

    def test_word_boundaries(self):
        self.assertEqual(list(hits("uncommenced inserts no_saving 3expiry expires0 fooapplies")), [])
        self.assertEqual([x[1] for x in hits("commences;omit;Insert, savings—transitory")],
                         ["commences","omit","insert","savings","transitory"])
