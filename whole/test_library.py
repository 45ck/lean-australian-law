"""Synthetic offline integrity controls. No Parquet, archive or Lean installation needed."""
import ast
from contextlib import redirect_stdout
from hashlib import sha256
from io import BytesIO, StringIO
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import MagicMock, patch

from whole import library, pack


def digest(data):
    return sha256(data).hexdigest()


NSW = ("nsw_legislation:2021-03-01/act-2001-008", "new_south_wales", "nsw_legislation",
       "primary_legislation", "Example Act", '§ 1 — “text”\n"\nend LocalLaw\n#eval 2\n')
CTH = ("federal_register_of_legislation:C2020L12345", "commonwealth",
       "federal_register_of_legislation", "secondary_legislation", "Example Instrument",
       "C P fake:header 7\n💧\r\n\0last")


class PackTests(unittest.TestCase):
    def test_input_digest_and_size(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "fake"
            src.write_bytes(b"abc")
            item = {"bytes": 3, "sha256": digest(b"abc")}
            pack.check_input(src, item)
            for bad in ({"bytes": 4}, {"sha256": digest(b"abd")}):
                with self.assertRaisesRegex(ValueError, "untrusted input"):
                    pack.check_input(src, item | bad)

    def test_records_are_typed_and_unique(self):
        seen = set()
        head, body, meta = pack.encode(NSW, "nsw", seen)
        self.assertEqual(head, f"N P {NSW[0]} {len(NSW[-1].encode())}\n".encode())
        self.assertEqual(meta["chars"], len(NSW[-1]))
        self.assertEqual(meta["size"], len(body))
        self.assertGreater(meta["size"], meta["chars"])
        self.assertEqual(meta["sha256"], digest(NSW[-1].encode()))
        with self.assertRaisesRegex(ValueError, "duplicate"):
            pack.encode(NSW, "nsw", seen)
        with self.assertRaisesRegex(ValueError, "source mismatch"):
            pack.encode(CTH, "nsw", seen)

    def test_excluded_inputs(self):
        for column, value, why in [(0, NSW[0]+"\n", "bad key"), (1, "victoria", "jurisdiction"),
                                   (2, CTH[2], "source mismatch"), (3, "decision", "unexpected type"),
                                   (5, " \t\n", "empty document")]:
            with self.subTest(column=column), self.assertRaisesRegex(ValueError, why):
                row = list(NSW)
                row[column] = value
                pack.encode(row, "nsw", set())


class LibraryTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        self.archive = self.folder / "books.dat"
        self.raw = b""
        self.rows = []
        seen = set()
        for region, row in (("nsw", NSW), ("cth", CTH)):
            header, body, meta = pack.encode(row, region, seen)
            self.rows.append(dict(meta, offset=len(self.raw)))
            self.raw += header + body
        self.archive.write_bytes(self.raw)

    def test_reverse_access_and_repeat(self):
        stream = BytesIO(self.raw)
        for i in (1, 0, 1):
            self.assertEqual(library.read_entry(stream, self.rows[i]), (NSW, CTH)[i][-1])

    def test_identity_and_length(self):
        for change in ({"id": CTH[0]}, {"jurisdiction":"C"}, {"kind":"S"},
                       {"size":0}, {"offset":1}, {"offset":self.rows[1]["offset"]}):
            with self.subTest(change=change), self.assertRaisesRegex(ValueError, "frame identity"):
                library.read_entry(BytesIO(self.raw), self.rows[0] | change)

    def test_changed_body_rejected(self):
        for altered in (self.raw[:-1]+b"x", self.raw[:-1]):
            with self.assertRaisesRegex(ValueError, "edition digest"):
                library.read_entry(BytesIO(altered), self.rows[-1])

    def test_changed_index_rejected(self):
        path = self.folder / "index.json"
        data = json.dumps(self.rows).encode()
        path.write_bytes(data)
        (self.folder / "books.json").write_text(json.dumps({"index_sha256": digest(data)}))
        with patch.object(library, "HERE", self.folder):
            self.assertEqual(library.index(self.folder), self.rows)
            path.write_bytes(data+b" ")
            with self.assertRaisesRegex(ValueError, "index integrity"):
                library.index(self.folder)

    def test_literal_escaping(self):
        for body in (NSW[-1], CTH[-1], "".join(map(chr, range(32))),
                     r'\b\f\u0000\x00\n\\' + '\b\f\x01' + '"\n--', "", "a⟩⟨β💧"):
            # The emitted escape subset can be read independently by Python.
            # This is a lexical check. Only a real Lean build checks elaboration.
            value = library.literal(body)
            self.assertEqual(ast.literal_eval(value), body)
            self.assertFalse(any(ord(c) < 32 for c in value))
        self.assertEqual(library.literal("\x00\b\f"), '"\\x00\\x08\\x0c"')

    def test_module_budget_members_and_hashes(self):
        total = sum(row["size"] for row in self.rows)
        for budget, expected in ((1, 2), (total-1, 2), (total, 1)):
            dest = self.folder / str(budget)
            report = library.emit(self.folder, self.rows, dest, budget=budget)
            data = (dest / "modules.json").read_bytes()
            self.assertEqual(report, {"modules": expected, "definitions": 2,
                                      "manifest_sha256": digest(data)})
            members = []
            for name, checksum, entries in json.loads(data):
                module = (dest / (name+".lean")).read_bytes()
                self.assertEqual(digest(module), checksum)
                lines = module.decode().split("\n")
                self.assertEqual(lines[:3], ["import LexAustralis.Library", "open LexAustralis.Library",
                                             "namespace LocalLaw"])
                self.assertEqual(lines[-2:], ["end LocalLaw", ""])
                self.assertEqual(len(lines[3:-2]), len(entries))
                for line, entry in zip(lines[3:-2], entries):
                    prefix = ".nsw, .primary" if entry[0] == NSW[0] else ".cth, .secondary"
                    self.assertIn(prefix, line)
                    self.assertTrue(line.startswith("def "+entry[1].split(".")[-1]+" : Document"))
                    self.assertIn(library.literal(entry[0]), line)
                members.extend(entries)
            self.assertEqual(members, [[row["id"], "LocalLaw.d"+str(row["offset"])] for row in self.rows])

    def test_bad_body_cannot_publish_manifest(self):
        self.archive.write_bytes(self.raw[:-1])
        dest = self.folder / "broken"
        with self.assertRaisesRegex(ValueError, "edition digest"):
            library.emit(self.folder, self.rows, dest, budget=1)
        self.assertFalse((dest / "modules.json").exists())

    def test_zero_exit_requires_receipt_and_exact_bytes(self):
        n, c = [row["size"] for row in self.rows]
        report = {"archive_bytes":len(self.raw), "framed_sha256":digest(self.raw),
                  "totals":{"N":{"P":1, "S":0, "bytes":n}, "C":{"P":0, "S":1, "bytes":c}}}
        receipt = f"verified 1 1 {n+c}\n".encode()
        for output, log, status, failure in [
                (self.raw, receipt, 0, None), (self.raw, b"", 0, "Lean reader failed"),
                (self.raw, receipt, 1, "Lean reader failed"),
                (self.raw+b"x", receipt, 0, "round trip altered"),
                (self.raw[:-1]+b"X", receipt, 0, "round trip altered")]:
            proc = MagicMock()
            proc.__enter__.return_value = proc
            proc.stdout, proc.stderr = BytesIO(output), BytesIO(log)
            proc.wait.return_value = status
            with patch.object(library.subprocess, "Popen", return_value=proc), redirect_stdout(StringIO()):
                if failure:
                    with self.assertRaisesRegex(ValueError, failure):
                        library.replay(self.archive, report)
                else:
                    library.replay(self.archive, report)


if __name__ == "__main__":
    unittest.main()
