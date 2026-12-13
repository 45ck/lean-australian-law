from pathlib import Path
from tempfile import TemporaryDirectory
from hashlib import sha256
import json
import unittest

from whole.objects import plan


class ObjectPlan(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.d = Path(temp.name)
        (self.d/"V00000.lean").write_bytes(b"fixture")
        manifest = json.dumps([["V00000",sha256(b"fixture").hexdigest(),[["trial","LocalLaw.d0"]]]]).encode()
        (self.d/"modules.json").write_bytes(manifest)
        self.pin = {"manifest_sha256":sha256(manifest).hexdigest(),"definitions":1,"modules":1}
        self.row = {"id":"trial","offset":0}
        self.out = self.d/"V00000.olean"
        self.out.write_bytes(b"fixture only")

    def test_wrong_name(self):
        with self.assertRaisesRegex(ValueError,"wrong edition or offset"):
            plan(self.d,self.d,[self.row|{"offset":1}],self.pin)
        self.assertEqual(plan(self.d,self.d,[self.row],self.pin)[0], ["V00000 d0"])

    def test_missing_object(self):
        self.out.unlink()
        with self.assertRaisesRegex(ValueError,"missing object"):
            plan(self.d,self.d,[self.row],self.pin)

    def test_source_mismatch(self):
        (self.d/"V00000.lean").write_bytes(b"changed")
        with self.assertRaisesRegex(ValueError,"source changed"):
            plan(self.d,self.d,[self.row],self.pin)

    def test_untrusted_manifest(self):
        with self.assertRaisesRegex(ValueError,"manifest changed"):
            plan(self.d,self.d,[self.row], self.pin|{"manifest_sha256":"bad"})

class Retry(unittest.TestCase):
    def test_partial_bytes_discarded(self):
        from whole.objects import consume, InterruptedImport
        from unittest.mock import patch
        def simulate(batch, path, env):
            if len(batch)>1:
                yield b"discard this partial output"
                raise InterruptedImport()
            yield batch[0].encode()
        with patch("whole.objects.extract",simulate):
            h,n=consume(["a","b","c"],None,None,sha256(b"x"),1)
            self.assertEqual((h.digest(),n),(sha256(b"xabc").digest(),4))
            with self.assertRaises(InterruptedImport):
                with patch("whole.objects.extract",side_effect=InterruptedImport):
                    consume(["a"],None,None,sha256(),0)
