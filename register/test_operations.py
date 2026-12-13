from hashlib import sha256
import json
from pathlib import Path
import re
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import operations as op


RECORD = {"id": "act-2026-999", "bill": "0", "listing_stage": "Second Print"}


class Operations(unittest.TestCase):
    def test_inline_replacement(self):
        hits = list(op.candidates(["Omit section 3. Insert instead—"], RECORD))
        self.assertEqual([h["kind"] for h in hits], ["omit", "instead"])
        self.assertEqual(hits[-1]["position"], "after_period")

    def test_mutation_line_only(self):
        # A line-start-only extractor loses the second command.
        with patch.object(op, "CUES", re.compile("^" + op.CUES.pattern, re.M)):
            result = Operations("test_inline_replacement").run()
        self.assertFalse(result.errors)
        self.assertEqual(len(result.failures), 1)
        self.assertIn("['omit', 'instead']", result.failures[0][1])
        self.assertTrue(Operations("test_inline_replacement").run().wasSuccessful())

    def test_stable_coordinates(self):
        pages = ["ordinary contents", "€ …  Insert\ninstead—\nSavings, transitional"]
        hits = list(op.candidates(pages, RECORD))
        self.assertEqual([h["kind"] for h in hits], ["instead", "transition", "transition"])
        for h in hits:
            self.assertEqual(h["page"], 2)
            self.assertEqual(h["stage"], "Second Print")
            self.assertEqual(pages[1][h["start"]:h["stop"]], h["cue"])
        self.assertEqual(hits[0]["start"], 5)

    def test_date_and_savings_are_separate(self):
        pages = ["This Act commences tomorrow. Prior rules continue to apply. Section 3 is repealed."]
        self.assertEqual([h["kind"] for h in op.candidates(pages, RECORD)], ["start", "preserve", "repeal"])

    def test_changed_page(self):
        with TemporaryDirectory() as d:
            path = Path(d) / "0"
            original = b"Omit a."
            info = {"pages": 1, "extracted_sha256": sha256(original).hexdigest()}
            path.write_bytes(original + b" ")
            with self.assertRaisesRegex(ValueError, "changed page text"):
                op.verified(RECORD, info, path.parent)

    def test_snapshot(self):
        data = json.loads(op.OUTPUT.read_bytes())
        pages = json.loads((op.HERE / "pages.json").read_bytes())
        self.assertEqual(len(data["rows"]), 76)
        self.assertEqual({r[0] for r in data["rows"]}, set(pages))
        self.assertEqual(data["columns"][4:], list(op.RULES))
        for bill, n, total, digest, *values in data["rows"]:
            self.assertEqual(pages[bill]["pages"], n)
            self.assertEqual(total, sum(values))
            self.assertRegex(digest, r"^[0-9a-f]{64}$")
        for i, kind in enumerate(op.RULES, 4):
            self.assertEqual(sum(row[i] for row in data["rows"]), data["totals"].get(kind, 0))
        self.assertEqual(sum(data["positions"].values()), sum(data["totals"].values()))
