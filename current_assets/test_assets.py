"""Image bytes and source identities must survive each capture and import boundary."""
import base64
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
import zipfile

from current import acquire
from current_assets.pack import (digest,source_rows,serialised,verify_records,generate,json_row)


def fixture(folder):
    meta = dict(titleId="C2026A00123", registerId="C2026C00456",uniqueTypeNumber=1,
                volumeNumber=2,rectificationVersionNumber=3)
    path = folder/acquire.filename(meta)
    binary = {"OPS/a.png":b"\x89PNG\r\n\x00\xffone", "OPS/b.png":bytes(range(256))}
    parts = {"mimetype":b"application/epub+zip",
             "META-INF/container.xml":b'<container xmlns="urn:oasis:names:tc:opendocument:xmlns:container"><rootfiles><rootfile full-path="OPS/book.opf"/></rootfiles></container>',
             "OPS/book.opf":b'<package xmlns="http://www.idpf.org/2007/opf"><manifest><item id="html" href="body.xhtml" media-type="application/xhtml+xml"/><item id="a" href="a.png" media-type="image/png"/><item id="b" href="b.png" media-type="image/png"/></manifest><spine><itemref idref="html"/></spine></package>',
             "OPS/body.xhtml":b'<html><body><img src="a.png"/><img src="b.png"/></body></html>', **binary}
    with zipfile.ZipFile(path,"w") as archive:
        for name,raw in parts.items():
            archive.writestr(name,raw)
    raw = path.read_bytes()
    meta["sizeInBytes"] = len(raw)
    content = dict(url=acquire.source_url(meta),sha256=digest(raw),bytes=len(raw),**acquire.epub(path))
    acts = {meta["titleId"]:dict(version=dict(titleId=meta["titleId"],registerId=meta["registerId"]),
                               documents=[dict(metadata=meta,content=content)])}
    return path,acts,binary


def sample_rows():
    with TemporaryDirectory() as tmp:
        folder = Path(tmp)
        _,acts,_ = fixture(folder)
        return list(source_rows(folder,acts))


class AssetTests(unittest.TestCase):
    def setUp(self):
        self.rows = sample_rows()
        self.records = [serialised(r) for r in self.rows]

    def test_all_image_bytes_and_selectors(self):
        self.assertEqual(len(self.rows),2)
        self.assertEqual(self.rows[1]["raw"],bytes(range(256)))
        self.assertEqual(tuple(self.rows[0][k] for k in
                         ("uniqueTypeNumber","volumeNumber","rectificationVersionNumber")),(1,2,3))
        self.assertEqual(verify_records(self.records,self.rows)["images"],2)

    def test_dropped_last_image_rejected(self):
        with self.assertRaisesRegex(ValueError,"image count"):
            verify_records(self.records[:-1],self.rows)

    def test_changed_image_rejected(self):
        changed = deepcopy(self.records)
        changed[0]["payload"] = base64.b64encode(self.rows[0]["raw"][:-1]+b"X").decode()
        with self.assertRaisesRegex(ValueError,"asset bytes changed"):
            verify_records(changed,self.rows)

    def test_wrong_source_id_rejected(self):
        changed = deepcopy(self.records)
        changed[0]["registerId"] = "C2026C00999"
        with self.assertRaisesRegex(ValueError,"source identity"):
            verify_records(changed,self.rows)

    def test_duplicate_image_rejected(self):
        with self.assertRaisesRegex(ValueError,"source identity"):
            verify_records([self.records[0],self.records[0]],self.rows)

    def test_extra_image_rejected(self):
        with self.assertRaisesRegex(ValueError,"too many"):
            verify_records(self.records+[self.records[0]],self.rows)

    def test_encoding_is_explicit_and_canonical(self):
        changed = deepcopy(self.records)
        changed[0]["encoding"] = "utf8"
        with self.assertRaisesRegex(ValueError,"metadata"):
            verify_records(changed,self.rows)
        changed = deepcopy(self.records)
        changed[0]["payload"] += "\n"
        with self.assertRaisesRegex(ValueError,"base64"):
            verify_records(changed,self.rows)

    def test_wrong_zip_source_rejected(self):
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            path,acts,_ = fixture(folder)
            path.write_bytes(path.read_bytes()+b"changed")
            with self.assertRaisesRegex(ValueError,"EPUB source changed"):
                list(source_rows(folder,acts))

    def test_dropped_receipt_member_rejected(self):
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            _,acts,_ = fixture(folder)
            acts["C2026A00123"]["documents"][0]["content"]["images"].pop()
            with self.assertRaisesRegex(ValueError,"member receipt"):
                list(source_rows(folder,acts))

    def test_wrong_document_identity_rejected(self):
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            _,acts,_ = fixture(folder)
            acts["C2026A00123"]["documents"][0]["metadata"]["registerId"] = "C2026C00999"
            with self.assertRaisesRegex(ValueError,"source identity"):
                list(source_rows(folder,acts))

    def test_bounded_generation_retains_every_image(self):
        with TemporaryDirectory() as tmp:
            dest = Path(tmp)
            manifest = generate(self.rows,dest,"f"*64,budget=700)
            self.assertEqual(len(manifest["modules"]),2)
            self.assertEqual([m["members"][0]["index"] for m in manifest["modules"]],[0,1])
            text = "".join(p.read_text() for p in (dest/"source").glob("*.lean"))
            self.assertEqual(text.count(" : Asset := "),2)
            self.assertNotIn(" : Document",text)
            for r in self.records:
                self.assertIn(r["payload"],text)
            self.assertEqual(manifest["capture_sha256"],"f"*64)
            self.assertTrue(all(m["bytes"] <= 700 for m in manifest["modules"]))
            with self.assertRaisesRegex(ValueError,"single image exceeds"):
                generate(self.rows,dest,"f"*64,budget=100)

    def test_output_schema_rejects_duplicate_keys(self):
        with self.assertRaisesRegex(ValueError,"duplicate"):
            json_row('{"titleId":"a","titleId":"b"}')


if __name__ == "__main__":
    unittest.main()
