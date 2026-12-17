import unittest

import _path  # noqa: F401
import qa
from knowledge_base import ALL_SYMPTOMS, CATEGORIES, RED_FLAGS, RULES, SCENARIOS, SYMPTOMS


class KnowledgeBaseIntegrityTests(unittest.TestCase):
    def test_validator_reports_no_issues(self):
        self.assertEqual(qa.validate_knowledge_base(), [])

    def test_rule_ids_unique(self):
        ids = [r["id"] for r in RULES]
        self.assertEqual(len(ids), len(set(ids)))

    def test_symptom_ids_globally_unique(self):
        total = sum(len(g) for g in SYMPTOMS.values())
        self.assertEqual(total, len(ALL_SYMPTOMS))

    def test_every_category_has_symptoms_and_rules(self):
        for cat in CATEGORIES:
            self.assertTrue(SYMPTOMS[cat], cat)
            self.assertTrue([r for r in RULES if r["category"] == cat], cat)

    def test_every_symptom_is_used_by_a_rule(self):
        self.assertEqual(qa.coverage_report()["unused_symptoms"], [])

    def test_weights_are_positive_integers(self):
        for r in RULES:
            for w in r["symptoms"].values():
                self.assertIsInstance(w, int)
                self.assertGreater(w, 0)

    def test_every_rule_has_actionable_solutions(self):
        for r in RULES:
            self.assertGreaterEqual(len(r["solutions"]), 3, r["id"])
            for s in r["solutions"]:
                self.assertTrue(s.endswith("."), f"{r['id']}: '{s}' should be a full sentence")

    def test_no_unsafe_advice_keywords(self):
        banned = ("open the power supply", "disassemble the battery", "puncture", "bypass")
        for r in RULES:
            text = " ".join(r["solutions"]).lower()
            for word in banned:
                self.assertNotIn(word, text, r["id"])

    def test_high_severity_rules_are_not_low_priority(self):
        for r in RULES:
            if r["severity"] >= 4:
                self.assertEqual(r["priority"], "High", r["id"])

    def test_red_flags_have_advice(self):
        self.assertGreaterEqual(len(RED_FLAGS), 5)
        for key, (label, advice) in RED_FLAGS.items():
            self.assertTrue(key.startswith("rf_"))
            self.assertTrue(label and advice)

    def test_demo_scenarios_reference_real_symptoms(self):
        for name, syms in SCENARIOS.items():
            for s in syms:
                self.assertIn(s, ALL_SYMPTOMS, name)

    def test_device_filters_use_known_devices(self):
        from knowledge_base import DEVICE_TYPES
        for r in RULES:
            for d in r.get("devices", []):
                self.assertIn(d, DEVICE_TYPES)


if __name__ == "__main__":
    unittest.main()
