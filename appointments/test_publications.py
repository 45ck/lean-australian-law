import copy
import unittest

from appointments import publications as p


class PublicationCopies(unittest.TestCase):
    def setUp(self):
        self.records=p.records()
        self.r=copy.deepcopy(self.records[0])
        self.text=(p.HERE/"text"/self.r["text_file"]).read_text()

    def test_exact_number_and_day(self):
        self.assertEqual({k:v[0] for k,v in p.checked().items()},
                         {"sl-2016-0499":"2016-08-12","sl-2020-0122":"2020-04-03"})

    def test_source_authority(self):
        self.r["url"]=self.r["url"].replace("faolex.fao.org","faolex.fao.org.example.org")
        with self.assertRaisesRegex(ValueError,"source authority"):
            p.parse(self.text,self.r)

    def test_number_required(self):
        with self.assertRaisesRegex(ValueError,"number"):
            p.parse(self.text.replace("2016 (499)","2016 (498)"),self.r)

    def test_changed_day(self):
        self.r["published"]="2016-08-13"
        with self.assertRaisesRegex(ValueError,"date differs"):
            p.parse(self.text,self.r)

    def test_name_required(self):
        self.r["title"]="Petroleum (Onshore) Regulation 2016"
        with self.assertRaisesRegex(ValueError,"title identity"):
            p.parse(self.text,self.r)

    def test_two_editions_only(self):
        from starts.run import load
        _,rows,keys=load()
        self.assertEqual(len(p.bound(rows,keys)),2)
        i=self.r["ordinal"]
        keys[i]=keys[i].replace("2016-08-12","2016-08-13")
        with self.assertRaisesRegex(ValueError,"cross-edition"):
            p.bound(rows,keys)

    def test_children_footer_conflict(self):
        r=self.records[1]
        text=(p.HERE/"text"/r["text_file"]).read_text()
        with self.assertRaisesRegex(ValueError,"conflicting publication"):
            p.parse(text.replace("3 April 2020","4 April 2020",1),r)

    def test_regional_primary_number_crosswalk(self):
        verified=p.identity_checked()
        self.assertEqual(verified["sl-2018-0511"]["existing_publication_day"],"2018-08-31")


if __name__=="__main__":
    unittest.main()
