from pathlib import Path
import json
import tempfile
import unittest
from amendments import reconstruct as r


class Reconstruction(unittest.TestCase):
    def test_wrong_edition(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            (p / "before.html").write_bytes(b"later edition")
            with self.assertRaisesRegex(ValueError, "wrong edition"):
                r.load_bytes(p, "before", {"sha256":r.digest(b"earlier edition")})

    def test_damaged_patch(self):
        with self.assertRaisesRegex(ValueError, "patch disagrees"):
            r.transition("15AA Old", "replace", "15AA Changed", "15AA Correct")

    def test_lifecycle(self):
        s = "15AA Heading (1) First. (2) Second."
        self.assertEqual(r.apply("", "insert", s), s)
        self.assertEqual(r.apply(s, "amend", "(2)"), "15AA Heading (1) First.")
        self.assertEqual(r.apply(s, "replace", "15AA New"), "15AA New")
        for base, op, arg in [(s, "insert", s), (s, "amend", "(1)"),
                              ("", "replace", s), (s, "replace", "15B Wrong")]:
            with self.assertRaises(ValueError):
                r.apply(base, op, arg)

    def test_receipt_chain(self):
        events = json.loads(r.REPORT.read_bytes())
        docs = json.loads(r.LOCK.read_bytes())
        current = r.digest(b"")
        self.assertEqual(len(events), 3)
        self.assertEqual(len(docs), 9)
        for row in events:
            self.assertEqual(row["before_sha256"], current)
            self.assertNotEqual(current, row["after_sha256"])
            current = row["after_sha256"]
            for key in (row["before"], row["after"], row["after"][:4]):
                self.assertTrue(docs[key]["url"].startswith("https://www.legislation.gov.au/"))
                self.assertRegex(docs[key]["sha256"], "^[a-f0-9]{64}$")

    def test_reject_ambiguous_anchor(self):
        sample = "excess of that power. 15AA New 15AB Next"
        self.assertEqual(r.section(sample), "15AA New")
        with self.assertRaisesRegex(ValueError, "ambiguous"):
            r.section(sample + sample)
