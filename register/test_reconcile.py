import unittest

import reconcile as r


def example():
    menus = ["choose_unit", "legislation_titles_input", "_legislation_dropdown"]
    return ["Instruments updated 12 December 2026"] + [
        dict(id=m, options=[{"value": x} for x in ("act-2026-001", "sl-2025-1234",
                                                  "epi-2017-9999", "Gazette_2024_2024-1.pdf")])
        for m in menus]


CARD = """
<p class="pims-listing__count" role="status"><strong>1</strong> results</p>
<a class="pims-generic-card pims-generic-card--la" href="url?billId%3D123%26ref">
<dt>Status:</dt><dd>Assented on Wed 10 June 2026</dd>
<dt>Act number:</dt><dd>1 of 2026</dd></a>"""


class Register(unittest.TestCase):
    def test_gazette_is_not_an_act(self):
        ids, marked, ignored = r.twin(example())
        self.assertEqual(marked, "2026-12-12")
        self.assertEqual(len(ids), 3)
        self.assertEqual(ignored, 1)

    def test_changed_menu(self):
        doc = example()
        doc[1]["options"].pop()
        with self.assertRaisesRegex(ValueError, "menus disagree"):
            r.twin(doc)

    def test_unrecognised_type(self):
        doc = example()
        for item in doc[1:]:
            item["options"].append({"value": "something-else"})
        with self.assertRaisesRegex(ValueError, "unrecognised"):
            r.twin(doc)

    def test_assent_is_an_event(self):
        rows = r.parliament(lambda *_: CARD.encode(), 2026)
        self.assertEqual(rows, [("act-2026-001", "2026-06-10", "123")])
        for changed in ("2025", "still pending"):
            with self.assertRaisesRegex(ValueError, "incomplete assent"):
                r.parliament(lambda *_: CARD.replace("of 2026", "of "+changed).encode(), 2026)

    def test_truncated_assent_list(self):
        changed = CARD.replace("1</strong>", "2</strong>")
        with self.assertRaisesRegex(ValueError, "incomplete or duplicate"):
            r.parliament(lambda *_: changed.encode(), 2026)

    def test_pinned_inventory(self):
        ids, rows, doc = r.offline()
        for name, blob in r.outputs(ids, rows, doc).items():
            self.assertEqual(blob, (r.HERE / name).read_bytes(), name)
        with self.assertRaisesRegex(ValueError, "duplicate"):
            r.compare(ids, rows + [rows[0]])


class Tables(unittest.TestCase):
    def test_local_tables(self):
        from tables import parse
        src = b'<a href="/view/html/inforce/current/act-1987-015">1</a>'
        self.assertEqual(parse(src + src, "act")[0], {"act-1987-015"})
        self.assertEqual(parse(src + src, "act")[1]["links"], 2)
        for bad in (b"Forbidden", src.replace(b"act-", b"sl-"),
                    src.replace(b"/view", b"https://example.org/view")):
            with self.assertRaises(ValueError):
                parse(bad, "act")
