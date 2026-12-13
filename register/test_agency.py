import json
import re
import unittest

import agency


class Agencies(unittest.TestCase):
    def test_pinned_scope(self):
        data = json.loads(agency.LOCK.read_bytes())
        board = data["board"]
        self.assertEqual((len(board), len({x["sha256"] for x in board})), (41, 40))
        self.assertEqual(len(data["resources"]), 45)
        self.assertEqual(sum(bool(re.search(r"/202[56]/", r["url"])) for r in data["resources"]), 8)
        self.assertEqual(agency.pdf_urls(data["resources"]),
                         [{k: row[k] for k in ("url", "file")} for row in data["gazettes"]])
        self.assertEqual(len(data["gazettes"]), 7)
        self.assertEqual(sum(r["pages"] for r in board + data["gazettes"]), 234)
        self.assertFalse(any(r["blank_pages"] for r in board + data["gazettes"]))

    def test_two_notices_one_issue(self):
        url = agency.GAZ + "2026/file.pdf"
        self.assertEqual(agency.pdf_urls([{"url": url + "#page=1"}, {"url": url + "#page=5"}]),
                         [{"url": url, "file": "g0.pdf"}])

    def test_external_source_rejected(self):
        with self.assertRaisesRegex(ValueError, "unexpected gazette source"):
            agency.register('<tr><td><a href="https://example.org/2026/a.pdf">a</a></td>'
                            + "<td>data</td>" * 4 + "</tr>")

    def test_preserve_versions_with_same_label(self):
        rows = agency.board(''.join(f'<a href="/documents/rules/{n}.pdf">Rules</a>'
                                    for n in (1, 2, 1)))
        self.assertEqual(len(rows), 2)
