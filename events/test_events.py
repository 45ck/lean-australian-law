import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from hashlib import sha256

from events.bindings import facts, evaluate, ledger
from events.titles import page,read
from events.reconcile import resolve
from starts.run import load


class Dates(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        _,cls.rows,cls.keys=load()
        cls.source=facts(cls.rows,cls.keys)

    def test_required_event_only(self):
        obs=[("making","2001-01-01","test","")]
        self.assertIsNone(evaluate(self.rows[9],obs)[0])
        self.assertEqual(str(evaluate(self.rows[9],obs+self.source[9])[0]),"2019-07-31")

    def test_compilation(self):
        i=self.keys.index("federal_register_of_legislation:F2006C00182")
        kind,stamp,_,url=self.source[i][0]
        self.assertEqual((kind,stamp),("registration","2005-12-01"))
        self.assertIn("F2005L03858",url)

    def test_weak_identity_flagged(self):
        self.assertEqual(sum(s=="NSW_title_year_only" for items in self.source.values()
                             for t,d,s,u in items),5)

    def test_different_edition(self):
        with TemporaryDirectory() as tmp:
            root=Path(tmp)
            raw=b"ordinal\tversion\ttitle\tregistered\n1\tF2026L00001\tF2026L00001\t2026-01-01\n"
            (root/"raw").write_bytes(raw)
            (root/"pin").write_text(json.dumps(dict(sha256=sha256(raw).hexdigest())))
            with self.assertRaisesRegex(ValueError,"cross-edition"):
                list(ledger(root,"raw","pin",[(1,"F2026L00002")],"registered"))

    def test_short_page(self):
        row=dict(id="F2026L00773",isInForce=False,collection="LegislativeInstrument")
        rejected=[]
        self.assertEqual(page({"value":[row]},row["collection"],"",rejected),[])
        self.assertEqual(rejected,["LegislativeInstrument F2026L00773"])
        with self.assertRaisesRegex(ValueError,"duplicate"):
            page({"value":[row,row]},row["collection"],"",[])

    def test_wrong_name(self):
        row=dict(id="C2012A00162",name="different",year=2012,number=162,isInForce=True)
        with self.assertRaisesRegex(ValueError,"wrong Act"):
            resolve([row],{"v":[2012,162,"title"]},[row["id"]])

    def test_reconcile_denominators(self):
        data,meta=read()
        for group,counts in meta["counts"]["by_collection"].items():
            actual=sum(m['returned'] for k,m in meta["sources"].items() if k.startswith(group))
            dropped=sum(r.startswith(group+" ") for r in data["rejected"])
            self.assertEqual(actual-dropped,counts["listed"])
            self.assertEqual(counts["gap"],counts["reported"]-actual+dropped)
