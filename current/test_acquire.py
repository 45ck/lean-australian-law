"""Source capture must keep every part and preserve the requested edition."""
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
import zipfile

from current import acquire
from current.acquire import epub,member_name
from current.pack import source_parts,generate
from current.test_census import observation,Reader


def make_book(path,second=True,missing=False,duplicate=False):
    container='<container xmlns="urn:oasis:names:tc:opendocument:xmlns:container"><rootfiles><rootfile full-path="OPS/book.opf"/></rootfiles></container>'
    opf='<package xmlns="http://www.idpf.org/2007/opf"><manifest><item id="a" href="a.xhtml" media-type="application/xhtml+xml"/><item id="b" href="b.xhtml" media-type="application/xhtml+xml"/><item id="image" href="figure.png" media-type="image/png"/></manifest><spine><itemref idref="a"/>'
    if second:opf+='<itemref idref="b"/>'
    if duplicate:opf+='<itemref idref="a"/>'
    opf+='</spine></package>'
    parts={'mimetype':b'application/epub+zip','META-INF/container.xml':container.encode(),
           'OPS/book.opf':opf.encode(),'OPS/a.xhtml':'<html><body>Section 1 – α</body></html>'.encode(),
           'OPS/b.xhtml':b'<html><body>Schedule 2 imposes a different rule.</body></html>',
           'OPS/figure.png':b'IMAGE-SOURCE-BYTES'}
    if missing:del parts['OPS/figure.png']
    with zipfile.ZipFile(path,'w') as z:
        for name,raw in parts.items():z.writestr(name,raw)
    return parts


class EpubTests(unittest.TestCase):
    def test_changed_current_version_is_not_mixed_into_capture(self):
        expected=observation()
        changed=dict(expected,registerId='C2026C00999',name='Changed version')
        reader=Reader([{'@odata.count':1,'value':[changed]}])
        with patch('current.acquire.selection',return_value=[expected['titleId']]), \
             patch('current.acquire.census',return_value=([expected],{})):
            with self.assertRaisesRegex(ValueError,'changed between census and acquisition'):
                acquire.metadata(reader)

    def test_second_schedule_is_not_lost(self):
        with TemporaryDirectory() as tmp:
            p=Path(tmp)/'book.epub';parts=make_book(p)
            result=epub(p)
            self.assertEqual([x['path']for x in result['spine']],['OPS/a.xhtml','OPS/b.xhtml'])
            self.assertEqual(result['spine'][1]['sha256'],sha256(parts['OPS/b.xhtml']).hexdigest())

    def test_image_asset_is_recorded_and_required(self):
        with TemporaryDirectory() as tmp:
            p=Path(tmp)/'book.epub';make_book(p)
            self.assertEqual(epub(p)['images'],['OPS/figure.png'])
            make_book(p,missing=True)
            with self.assertRaisesRegex(ValueError,'missing asset'):epub(p)

    def test_unlisted_content_and_duplicate_spines_fail(self):
        with TemporaryDirectory() as tmp:
            p=Path(tmp)/'book.epub'
            make_book(p,second=False)
            with self.assertRaisesRegex(ValueError,'outside'):epub(p)
            make_book(p,duplicate=True)
            with self.assertRaisesRegex(ValueError,'repeated'):epub(p)

    def test_orphan_html_cannot_disappear(self):
        with TemporaryDirectory() as tmp:
            p=Path(tmp)/'book.epub';make_book(p)
            with zipfile.ZipFile(p,'a') as z:z.writestr('OPS/extra.html','Appendix applies another rule')
            with self.assertRaisesRegex(ValueError,'omitted from the manifest'):epub(p)

    def test_package_paths_cannot_escape(self):
        for href in ('../../outside','https://example.test/body','/absolute','%2e%2e/%2e%2e/outside'):
            with self.subTest(href=href),self.assertRaises(ValueError):member_name('OPS',href)

    def test_every_raw_spine_survives_generation(self):
        with TemporaryDirectory() as tmp:
            folder=Path(tmp)
            p=folder/'C2026A00123_0_0_0.epub';parts=make_book(p)
            meta=dict(registerId='C2026A00123',uniqueTypeNumber=0,volumeNumber=0,rectificationVersionNumber=0)
            content=dict(sha256=sha256(p.read_bytes()).hexdigest(),**epub(p))
            acts={'C2026A00123':dict(documents=[dict(metadata=meta,content=content)])}
            with patch('current.pack.read',return_value=(acts,{})):
                got=list(source_parts(folder));out=generate(folder,folder/'build',budget=40)
                self.assertEqual([r[2]for r in got],[parts['OPS/a.xhtml'],parts['OPS/b.xhtml']])
                self.assertEqual(len(out['modules']),2)
                framed=(folder/'build'/'epubs.dat').read_bytes()
                self.assertEqual(sha256(framed).hexdigest(),out['framed_sha256'])
                self.assertIn(parts['OPS/b.xhtml'],framed)
                self.assertTrue(out['namespace'].startswith('CurrentLaw_'))
                p.write_bytes(p.read_bytes()+b'corruption')
                with self.assertRaisesRegex(ValueError,'source changed'):list(source_parts(folder))


def regressions():
    # Reproduce the actual omission that a first-document-only EPUB reader makes.
    original=epub
    def broken(path):
        result=original(path)
        return dict(result,spine=result['spine'][:1])
    with patch(__name__+'.epub',broken):
        failed=unittest.TextTestRunner(stream=StringIO()).run(
            unittest.TestSuite([EpubTests('test_second_schedule_is_not_lost')]))
    if len(failed.failures)!=1 or failed.errors:raise ValueError('spine loss escaped')
    passed=unittest.TextTestRunner(stream=StringIO()).run(
        unittest.TestSuite([EpubTests('test_second_schedule_is_not_lost')]))
    if not passed.wasSuccessful():raise ValueError('restored reader failed')
    return dict(test='test_second_schedule_is_not_lost',defect='assertion_failed',fixed='passed')


if __name__=='__main__':unittest.main()
