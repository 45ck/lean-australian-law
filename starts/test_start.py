import unittest
from datetime import date
from starts.extract import classify, translate, stamp
from starts.run import default_oracle, load, scenarios


class Recognition(unittest.TestCase):
    def test_qualified_clause_is_not_absolute(self):
        for s in ("This Act commences on the date of assent, except as provided by section 3.",
                  "(1) This Act commences on the date of assent.\n(2) Part 2 commences later.",
                  "This Act commences on the date of assent.\nSubject to the Schedule."):
            self.assertIsNone(classify("2 Commencement\n"+s+"\n3 Objects","NP")[1])

    def test_publication_duty_survives(self):
        s = "This Regulation commences on 1 September 2014 and is required to be published on the NSW legislation website."
        self.assertEqual(translate(s,"NS"),("clause","fixedPublication",date(2014,9,1).toordinal()))
        self.assertIsNone(translate(s,"CS"))

    def test_correct_source_kind(self):
        a = "This Act commences on the day after it receives the Royal Assent."
        self.assertIsNone(translate(a,"NS"))
        self.assertEqual(translate(a,"CP"),("clause","assent1",0))
        self.assertIsNone(translate("This Act commences on a day or days to be fixed by Proclamation, subject to Part III.","NP"))

    def test_reject_duplicate(self):
        title = "2 Commencement\nThis Act commences on 1 March 2025.\n3 Purpose\n"
        self.assertEqual(classify(title*2,"CP"),("multiple",None))

    def test_contents_and_offsets(self):
        s = "2 Commencement\n3 Purpose\n💧\n2 Commencement\n This Act commences on 1 January 2024.\n3 Purpose"
        status,(m,k,d,a,b) = classify(s,"CP")
        self.assertEqual((status,m,k,d), ("candidate","clause","fixed",date(2024,1,1).toordinal()))
        self.assertEqual(s[a:b], "2 Commencement\n This Act commences on 1 January 2024.")

    def test_invalid_date(self):
        self.assertIsNone(translate("This Act commences on 29 February 2023.","NP"))
        self.assertEqual(stamp("29 february 2024"), date(2024,2,29).toordinal())

    def test_table_column_integrity(self):
        body = ("(1) Each provision of this Act specified in column 1 of the table commences, "
                "or is taken to have commenced, in accordance with column 2 of the table. "
                "Any other statement in column 2 has effect according to its terms.\n"
                "Commencement information Column 1 Column 2 Column 3 Provisions Commencement Date/Details "
                "1. The whole of this Act 1 July 2024. ")
        self.assertIsNone(translate(body+"1 July 2025","CP"))
        self.assertIsNone(translate(body+"2. Part 3. 1 January 2025.","CP"))
        self.assertIsNone(translate(body.replace("whole of this Act","whole of this instrument"),"CP"))
        self.assertEqual(translate(body+"1 July 2024","CP")[2], date(2024,7,1).toordinal())

    def test_missing_evidence(self):
        record = {0:("clause","portions",0,0,10,0,0)}
        cases = list(scenarios(record,2))
        self.assertIsNone(cases[-2][1])
        self.assertIsNone(cases[-1][1])

    def test_archive(self):
        _, r, ids = load()
        self.assertEqual(len(ids),34359)
        self.assertEqual(len(r),5341)
        self.assertEqual(sum(1 for _ in default_oracle()),756)
