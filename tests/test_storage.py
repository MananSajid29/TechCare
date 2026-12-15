import os
import tempfile
import unittest

import _path  # noqa: F401
from inference_engine import assess_urgency, diagnose_all
from storage import Storage


def make_entry(symptoms, **kw):
    results = diagnose_all(symptoms)
    entry = {"device": "Laptop", "os": "Windows 11", "details": kw.get("details", ""), "symptoms": symptoms,
             "absent": [], "red_flags": [], "results": results, "urgency": assess_urgency(results, [])}
    entry.update(kw)
    return entry


class StorageTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db = Storage(os.path.join(self.tmp.name, "t.db"))

    def tearDown(self):
        self.tmp.cleanup()

    def test_save_and_get_roundtrip(self):
        entry = make_entry(["no_power", "no_light"], details="clicked twice")
        did = self.db.save_diagnosis(entry)
        got = self.db.get(did)
        self.assertEqual(got["symptoms"], ["no_power", "no_light"])
        self.assertEqual(got["top_rule"], "PWR-01")
        self.assertEqual(got["top_score"], 100)
        self.assertEqual(got["results"][0]["rule_id"], "PWR-01")
        self.assertEqual(got["details"], "clicked twice")

    def test_get_missing_returns_none(self):
        self.assertIsNone(self.db.get(999))

    def test_list_order_filter_and_search(self):
        self.db.save_diagnosis(make_entry(["no_power", "no_light"]))
        self.db.save_diagnosis(make_entry(["mic"], details="zoom call"))
        rows = self.db.list()
        self.assertEqual(rows[0]["top_rule"], "AUD-03")  # newest first
        self.assertEqual(len(self.db.list(category="Power")), 1)
        self.assertEqual(len(self.db.list(search="zoom")), 1)
        self.assertEqual(len(self.db.list(limit=1)), 1)

    def test_entry_without_results(self):
        did = self.db.save_diagnosis(make_entry([]))
        got = self.db.get(did)
        self.assertIsNone(got["top_rule"])
        self.assertEqual(got["results"], [])

    def test_delete_and_clear(self):
        a = self.db.save_diagnosis(make_entry(["mic"]))
        self.db.save_diagnosis(make_entry(["no_sound"]))
        self.db.add_feedback(a, "AUD-03", True)
        self.db.delete(a)
        self.assertIsNone(self.db.get(a))
        self.assertEqual(self.db.stats()["feedback_total"], 0)
        self.db.clear()
        self.assertEqual(self.db.list(), [])

    def test_feedback_is_replaced_not_duplicated(self):
        a = self.db.save_diagnosis(make_entry(["mic"]))
        self.db.add_feedback(a, "AUD-03", True)
        self.db.add_feedback(a, "AUD-03", False)
        s = self.db.stats()
        self.assertEqual(s["feedback_total"], 1)
        self.assertEqual(s["helpful_rate"], 0)

    def test_stats(self):
        a = self.db.save_diagnosis(make_entry(["mic"]))
        self.db.save_diagnosis(make_entry(["mic"]))
        self.db.save_diagnosis(make_entry(["no_power", "no_light"]))
        self.db.add_feedback(a, "AUD-03", True)
        s = self.db.stats()
        self.assertEqual(s["total"], 3)
        self.assertEqual(s["by_category"], {"Audio": 2, "Power": 1})
        self.assertEqual(s["top_problems"][0][1], 2)
        self.assertEqual(s["helpful_rate"], 100)
        self.assertEqual(s["avg_top_score"], 100)
        self.assertEqual(sum(s["by_day"].values()), 3)

    def test_empty_stats(self):
        s = self.db.stats()
        self.assertEqual(s["total"], 0)
        self.assertIsNone(s["helpful_rate"])
        self.assertIsNone(s["avg_top_score"])

    def test_sql_injection_is_harmless(self):
        self.db.save_diagnosis(make_entry(["mic"], details="x"))
        self.assertEqual(self.db.list(search="'; DROP TABLE diagnoses; --"), [])
        self.assertEqual(len(self.db.list()), 1)

    def test_unicode_details(self):
        did = self.db.save_diagnosis(make_entry(["mic"], details="مائیک کام نہیں کر رہا 🎤"))
        self.assertIn("🎤", self.db.get(did)["details"])


if __name__ == "__main__":
    unittest.main()
