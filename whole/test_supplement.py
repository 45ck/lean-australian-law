"""Offline controls for the three new source categories."""
import unittest
from unittest.mock import patch
from types import SimpleNamespace
import sys

from whole.supplement import bill_tag, digest, frame


class SourceChecks(unittest.TestCase):
    def test_stage(self):
        self.assertEqual(bill_tag("Passed by both Houses", False), "bill-passed-listing")
        self.assertEqual(bill_tag("Passed by both Houses", True), "bill-passed-heading")
        self.assertEqual(bill_tag("Second Print", False), "bill-second-print")
        for stage in ("Assented", "Second Print", "Unknown"):
            with self.assertRaises(ValueError):
                bill_tag(stage, True)

    def test_substituted_pdf(self):
        with patch.dict(sys.modules, {"fitz": SimpleNamespace(version=("1.26.6",))}):
            with self.assertRaisesRegex(ValueError, "PDF drift"):
                frame("board", "board:1", b"abd", {"bytes":3, "sha256":digest(b"abc")})

    def test_extract_and_heading(self):
        raw = b"sample"
        pages = [SimpleNamespace(get_text=lambda: "First"), SimpleNamespace(get_text=lambda: "Last")]
        from contextlib import nullcontext
        mock = SimpleNamespace(version=("1.26.6",), open=lambda **kwargs: nullcontext(pages))
        info = dict(bytes=len(raw), sha256=digest(raw), pages=2,
                    extracted_sha256=digest(b"First\fLast"), listing_stage="Passed by both Houses")
        with patch.dict(sys.modules, {"fitz":mock}):
            fake, size = frame("bill-passed-listing", "bill:1", raw, info)
            self.assertEqual(fake[-size:], b"First\fLast")
            with self.assertRaisesRegex(ValueError, "heading drift"):
                frame("bill-passed-heading", "bill:1", raw, info)
            with self.assertRaisesRegex(ValueError, "text drift"):
                frame("board", "board:1", raw, info | {"extracted_sha256":digest(b"Last\fFirst")})
