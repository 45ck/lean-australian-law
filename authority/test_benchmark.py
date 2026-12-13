from datetime import date
from itertools import product
import unittest

from authority import benchmark as b


class AuthorityTests(unittest.TestCase):
    def setUp(self):
        self.graph = b.read("graph.json")
        self.issues = b.read("issues.json")
        self.cutoff = date(2026, 12, 14)

    def test_replay_all_judgments(self):
        self.assertEqual(b.check()["replay"], {"not_reached": 2, "not_established": 2,
                                              "inconsistent": 4})

    def test_duncan_question_not_answered_is_not_rejection(self):
        for key in ("nucoal-copyright", "cascade-copyright"):
            result = b.replay(self.issues[key], self.graph, self.cutoff)
            self.assertEqual(result["result"], "not_reached")

    def test_worthing_direct_route_needs_no_field_finding(self):
        self.assertEqual(b.classify(True, True, True, None, None), "inconsistent")

    def test_field_requires_overlap(self):
        self.assertEqual(b.classify(True, True, False, True, None), "unknown")
        self.assertEqual(b.classify(True, True, False, True, False), "not_established")
        self.assertEqual(b.classify(True, True, False, True, True), "inconsistent")

    def test_no_inference_about_unpleaded_field(self):
        issue = self.issues["apla-advertising"]
        self.assertEqual(b.replay(issue, self.graph, self.cutoff)["result"], "not_established")
        self.assertEqual(b.classify(**issue["premises"]), "unknown")

    def test_all_partial_assignments(self):
        for row in product((False, True, None), repeat=5):
            with self.subTest(row=row):
                self.assertEqual(b.classify(*row), b.completion_oracle(row))

    def test_malformed_premise(self):
        with self.assertRaises(ValueError):
            b.classify("unknown", True, True, True, True)

    def test_cutoff_no_future_facts(self):
        day = date(2019, 6, 18)
        self.assertIsNone(b.trace(self.graph, "masson", day))
        earlier = b.replay(self.issues["masson-parentage"], self.graph, day)
        self.assertEqual(earlier, {"result": "unknown", "reason": "decision after cutoff"})
        self.assertEqual(b.replay(self.issues["masson-parentage"], self.graph,
                                  date(2019, 6, 19))["result"], "inconsistent")

    def test_citation_not_automatic_endorsement(self):
        all_edges = b.trace(self.graph, "masson", self.cutoff)
        self.assertEqual(len(all_edges["worthing"]), 2)
        self.assertEqual(all_edges["worthing"][0]["kind"], "submission")
        for name in ("bayside", "masson"):
            self.assertNotIn("worthing", b.trace(self.graph, name, self.cutoff, {"principle"}))

    def test_same_day_companion(self):
        path = b.trace(self.graph, "hamilton", date(2009, 10, 13))["workcover"]
        self.assertEqual(path[0]["kind"], "companion")

    def test_reverse_history_is_rejected(self):
        self.graph["edges"][0].update({"from": "worthing", "to": "bayside"})
        with self.assertRaisesRegex(ValueError, "future citation"):
            b.validate(self.graph, self.issues)

    def test_exclude_context_only_authority(self):
        self.issues["masson-parentage"]["decision"] = "jemena"
        with self.assertRaisesRegex(ValueError, "out of scope"):
            b.validate(self.graph, self.issues)

    def test_removal_of_exclusivity_changes_outcome(self):
        test = b.replay(self.issues["masson-parentage"], self.graph, self.cutoff)
        self.assertEqual(test["sensitive_to_removal"], ["live", "applicable", "exhaustive", "overlap"])
