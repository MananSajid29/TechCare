import unittest

import _path  # noqa: F401
import qa
from knowledge_base import ALL_SYMPTOMS


class ScenarioRegressionTests(unittest.TestCase):
    """Data-driven regression suite: tests/scenarios.json (add a line to add a test)."""

    def test_scenario_file_is_well_formed(self):
        scenarios = qa.load_scenarios()
        self.assertGreaterEqual(len(scenarios), 40)
        names = [s["name"] for s in scenarios]
        self.assertEqual(len(names), len(set(names)), "duplicate scenario names")
        for s in scenarios:
            for sid in s["symptoms"] + s.get("absent", []):
                self.assertIn(sid, ALL_SYMPTOMS, s["name"])

    def test_all_scenarios_pass(self):
        failures = [r for r in qa.run_scenarios() if not r["passed"]]
        self.assertEqual(failures, [], failures)

    def test_every_rule_is_reachable_as_top_result(self):
        """Each rule must be the best answer for its own full symptom set (no dead / shadowed rules)."""
        from inference_engine import diagnose_all
        from knowledge_base import RULES
        shadowed = []
        for rule in RULES:
            top = diagnose_all(list(rule["symptoms"]))[0]
            if top["rule_id"] != rule["id"]:
                shadowed.append((rule["id"], top["rule_id"]))
        # a rule may tie with a stricter rule on identical evidence; the tolerated list is empty on purpose
        self.assertEqual(shadowed, [], f"shadowed rules: {shadowed}")

    def test_every_rule_covered_by_a_scenario(self):
        from knowledge_base import RULES
        covered = {s["expected_top"] for s in qa.load_scenarios() if s.get("expected_top")}
        missing = sorted(r["id"] for r in RULES if r["id"] not in covered)
        # Not every rule needs a scenario, but coverage must stay high.
        self.assertLessEqual(len(missing), 12, f"uncovered rules: {missing}")


if __name__ == "__main__":
    unittest.main()
