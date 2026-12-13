import unittest

if __package__:
    from .references import audit, read_snapshot, replay
else:
    from references import audit, read_snapshot, replay


class ReferenceTests(unittest.TestCase):
    def test_citations(self):
        result = audit()
        self.assertEqual(result["as_of"], "2024-11-05")
        edges = result["edges"]
        self.assertEqual(len(edges), 12)
        self.assertTrue(all(edge["status"] == "present" for edge in edges))
        self.assertEqual([(e["jurisdiction"], e["title"], e["source"], e["provision"])
                          for e in edges], [("Cth", "C2004A02993", "2(4)(b)", "2(2)")] +
                         [("NSW", "act-1987-015", "5(6)", section)
                          for section in "24 28 29 30 30B 33 42 43 69A 75 80".split()])

    def test_no_local_fallback_for_missing_commonwealth_target(self):
        data = read_snapshot()
        del data["Cth"]["pages"]["2(2)"]
        edge = audit(data)["edges"][0]
        self.assertEqual(edge["status"], "unknown")
        self.assertIsNone(edge["target_url"])

    def test_wrong_act_with_same_section_is_unknown(self):
        data = read_snapshot()
        fragment = data["fragments"][0]
        fragment["text"] = fragment["text"].replace("1984", "1985")
        edge = audit(data)["edges"][0]
        self.assertEqual(edge["status"], "unknown")
        self.assertIsNone(edge["title"])

    def test_partial_match_rejected(self):
        for index in (0, 1):
            data = read_snapshot()
            data["fragments"][index]["text"] += " or another Act"
            with self.assertRaisesRegex(ValueError, "unsupported citation"):
                audit(data)

    def test_date_fence(self):
        for day in ("2024-08-09", "2024-11-20"):
            self.assertEqual(audit(as_of=day)["as_of"], day)
        for day in ("2024-08-08", "2024-11-21"):
            with self.assertRaisesRegex(ValueError, "outside"):
                audit(as_of=day)

    def test_replay_synthetic_layout(self):
        data = read_snapshot()
        cross, local = [f["text"] for f in data["fragments"]]
        header = data["NSW"]["name"] + " 9 August 2024 to 20 November 2024 "
        text = ("\f" * 6 + header + "(4) Example 81 (a) choice 1 (b) find "
                + cross.replace("Australian ", "Australian\n") + ",\f" + header
                + "(6) Example sections " + local + " that follow")
        self.assertEqual(len(replay(data, text)), 64)
        with self.assertRaisesRegex(ValueError, "changed"):
            replay(data, text.replace("30B", "30C"))
        with self.assertRaisesRegex(ValueError, "changed"):
            replay(data, text.replace("80 that", "80 or 81 that"))
        with self.assertRaisesRegex(ValueError, "version"):
            replay(data, text.replace("August", "September"))
