import unittest

import _path  # noqa: F401
from inference_engine import (assess_urgency, confidence_level, diagnose, diagnose_all, rule_to_text,
                              suggest_followups, suggest_symptoms_from_text)
from knowledge_base import ALL_SYMPTOMS, RULES, SYMPTOMS


class OriginalBehaviourTests(unittest.TestCase):
    """The five tests of version 1.0 must keep passing (backward compatibility)."""

    def test_power_diagnosis(self):
        result = diagnose("Power", ["no_power", "no_light"])
        self.assertEqual(result[0]["rule_id"], "PWR-01")
        self.assertEqual(result[0]["confidence"], 100)

    def test_audio_diagnosis(self):
        self.assertEqual(diagnose("Audio", ["mic"])[0]["rule_id"], "AUD-03")

    def test_empty_selection(self):
        self.assertEqual(diagnose("Network", []), [])

    def test_unknown_category(self):
        with self.assertRaises(ValueError):
            diagnose("Unknown", [])

    def test_invalid_symptom(self):
        with self.assertRaises(ValueError):
            diagnose("Power", ["slow_net"])


class ScoringTests(unittest.TestCase):
    def test_scores_within_bounds_for_every_single_symptom(self):
        for sid in ALL_SYMPTOMS:
            for r in diagnose_all([sid]):
                self.assertTrue(0 <= r["confidence"] <= 100, (sid, r["rule_id"]))

    def test_results_sorted_descending(self):
        res = diagnose_all(["slow_apps", "slow_start", "freeze", "fan_loud"])
        scores = [r["confidence"] for r in res]
        self.assertEqual(scores, sorted(scores, reverse=True))

    def test_monotonic_adding_supporting_symptom_never_lowers_score(self):
        for rule in RULES:
            ids = list(rule["symptoms"])
            prev = 0
            for i in range(1, len(ids) + 1):
                res = [r for r in diagnose_all(ids[:i]) if r["rule_id"] == rule["id"]]
                score = res[0]["confidence"] if res else 0
                if rule.get("excludes"):
                    continue
                self.assertGreaterEqual(score, prev, rule["id"])
                prev = score

    def test_full_match_gives_100(self):
        for rule in RULES:
            res = [r for r in diagnose_all(list(rule["symptoms"])) if r["rule_id"] == rule["id"]]
            self.assertTrue(res, rule["id"])
            self.assertEqual(res[0]["confidence"], 100, rule["id"])

    def test_denied_symptom_lowers_score(self):
        base = diagnose_all(["no_power"])[0]
        denied = diagnose_all(["no_power"], absent_symptoms=["no_light"])[0]
        self.assertEqual(base["rule_id"], "PWR-01")
        self.assertLess(denied["confidence"], base["confidence"])
        self.assertIn("No power or charging light", denied["contradicted"])

    def test_exclusion_penalty_applies(self):
        with_all = {r["rule_id"]: r["confidence"] for r in diagnose_all(["no_wifi"])}
        with_excl = {r["rule_id"]: r["confidence"] for r in diagnose_all(["no_wifi", "all_devices"])}
        self.assertLess(with_excl["NET-01"], with_all["NET-01"])

    def test_breakdown_sums_to_score(self):
        r = diagnose_all(["no_power"], absent_symptoms=["no_light"])[0]
        total = sum(x["weight"] for x in r["breakdown"] if x["status"] != "excludes")
        effect = sum(x["effect"] for x in r["breakdown"])
        self.assertEqual(r["confidence"], round(max(0, effect) / total * 100))

    def test_confidence_levels(self):
        self.assertEqual(confidence_level(100), "High")
        self.assertEqual(confidence_level(75), "High")
        self.assertEqual(confidence_level(74), "Medium")
        self.assertEqual(confidence_level(45), "Medium")
        self.assertEqual(confidence_level(44), "Low")

    def test_min_score_and_limit(self):
        res = diagnose_all(["slow_apps"], min_score=50)
        self.assertTrue(all(r["confidence"] >= 50 for r in res))
        self.assertLessEqual(len(diagnose_all(["slow_apps"], limit=2)), 2)

    def test_deterministic(self):
        a = diagnose_all(["slow_apps", "freeze"])
        b = diagnose_all(["freeze", "slow_apps"])
        self.assertEqual(a, b)


class ValidationTests(unittest.TestCase):
    def test_symptom_cannot_be_present_and_absent(self):
        with self.assertRaises(ValueError):
            diagnose_all(["mic"], absent_symptoms=["mic"])

    def test_unknown_symptom_rejected(self):
        with self.assertRaises(ValueError):
            diagnose_all(["does_not_exist"])
        with self.assertRaises(ValueError):
            diagnose_all(["mic"], absent_symptoms=["nope"])

    def test_cross_category_symptom_rejected_in_category_mode(self):
        with self.assertRaises(ValueError):
            diagnose("Audio", ["no_power"])

    def test_category_mode_only_returns_that_category(self):
        for r in diagnose("Performance", ["slow_apps", "freeze", "popups"]):
            self.assertEqual(r["category"], "Performance")


class MultiCategoryTests(unittest.TestCase):
    def test_cross_category_diagnosis(self):
        res = diagnose_all(["popups", "browser_hijack", "fake_calls"])
        self.assertEqual({"SEC-03", "SEC-04"} <= {r["rule_id"] for r in res}, True)

    def test_device_filter_hides_laptop_only_rule(self):
        ids_desktop = [r["rule_id"] for r in diagnose_all(["battery_drain"], device="Desktop PC")]
        ids_laptop = [r["rule_id"] for r in diagnose_all(["battery_drain"], device="Laptop")]
        ids_unknown = [r["rule_id"] for r in diagnose_all(["battery_drain"], device="Not sure")]
        self.assertNotIn("PWR-05", ids_desktop)
        self.assertIn("PWR-05", ids_laptop)
        self.assertIn("PWR-05", ids_unknown)

    def test_explains_ratio(self):
        res = diagnose_all(["no_power", "no_light", "mic"])
        top = res[0]
        self.assertEqual(top["rule_id"], "PWR-01")
        self.assertAlmostEqual(top["explains"], 0.667, places=2)


class UrgencyTests(unittest.TestCase):
    def test_red_flag_is_critical(self):
        u = assess_urgency(diagnose_all(["slow_apps"]), ["rf_swollen"])
        self.assertEqual(u["level"], "Critical")
        self.assertTrue(u["actions"])

    def test_severe_rule_is_high(self):
        u = assess_urgency(diagnose_all(["ransom"]), [])
        self.assertEqual(u["level"], "High")

    def test_minor_issue_is_low(self):
        self.assertEqual(assess_urgency(diagnose_all(["keys_wrong"]), [])["level"], "Low")

    def test_no_results_is_low(self):
        self.assertEqual(assess_urgency([], [])["level"], "Low")

    def test_unknown_red_flags_ignored(self):
        self.assertEqual(assess_urgency([], ["bogus"])["level"], "Low")


class FollowUpTests(unittest.TestCase):
    def test_followups_exclude_answered(self):
        qs = suggest_followups(["no_internet"], absent=["all_devices"], skip=["limited"], limit=10)
        ids = {q["symptom_id"] for q in qs}
        self.assertFalse(ids & {"no_internet", "all_devices", "limited"})

    def test_followups_are_relevant_to_leading_rules(self):
        qs = suggest_followups(["no_internet"], limit=3)
        self.assertTrue(qs)
        self.assertTrue(all(q["category"] == "Network" for q in qs))
        self.assertIn("all_devices", {q["symptom_id"] for q in qs})

    def test_followups_empty_without_symptoms(self):
        self.assertEqual(suggest_followups([]), [])

    def test_answering_followup_changes_ranking(self):
        before = diagnose_all(["no_internet"])[0]["rule_id"]
        after = diagnose_all(["no_internet", "one_device"])[0]["rule_id"]
        self.assertEqual(before, "NET-02")
        self.assertEqual(after, "NET-05")

    def test_limit_respected(self):
        self.assertLessEqual(len(suggest_followups(["slow_apps"], limit=2)), 2)


class FreeTextTests(unittest.TestCase):
    def ids(self, text):
        return [s["symptom_id"] for s in suggest_symptoms_from_text(text)]

    def test_basic_matches(self):
        self.assertIn("mic", self.ids("my microphone is not working"))
        self.assertIn("disk_noise", self.ids("clicking noise from the hard drive"))
        self.assertIn("bsod", self.ids("I keep getting a blue screen"))
        self.assertIn("printer_offline", self.ids("printer offline"))

    def test_synonyms(self):
        self.assertIn("freeze", self.ids("my laptop hangs all the time"))

    def test_empty_and_stopword_only_text(self):
        self.assertEqual(self.ids(""), [])
        self.assertEqual(self.ids("the the is a"), [])

    def test_exclude_and_limit(self):
        self.assertNotIn("mic", [s["symptom_id"] for s in suggest_symptoms_from_text("microphone", exclude=["mic"])])
        self.assertLessEqual(len(suggest_symptoms_from_text("slow", limit=2)), 2)

    def test_generic_word_alone_is_not_enough(self):
        self.assertNotIn("flicker", self.ids("blue screen again and again"))


class RuleTextTests(unittest.TestCase):
    def test_rule_to_text(self):
        txt = rule_to_text(next(r for r in RULES if r["id"] == "NET-02"))
        self.assertTrue(txt.startswith("IF "))
        self.assertIn("THEN suggest", txt)
        self.assertIn("UNLESS", txt)


if __name__ == "__main__":
    unittest.main()
