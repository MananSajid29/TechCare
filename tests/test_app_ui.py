"""End-to-end GUI tests using Streamlit's headless AppTest framework.

Skipped automatically when streamlit is not installed (pip install -r requirements.txt).
"""
import os
import tempfile
import unittest

import _path  # noqa: F401

try:
    from streamlit.testing.v1 import AppTest
    HAS_STREAMLIT = True
except Exception:  # pragma: no cover
    HAS_STREAMLIT = False

APP = os.path.join(_path.ROOT, "app.py")
PAGES = ["🏠 Dashboard", "🩺 Diagnose", "📚 Knowledge Base", "🎓 How It Works", "📜 History", "📊 Analytics",
         "🧪 Quality & Testing"]


@unittest.skipUnless(HAS_STREAMLIT, "streamlit is not installed")
class AppUITests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._tmp = tempfile.TemporaryDirectory()
        os.environ["TECHCARE_DB"] = os.path.join(cls._tmp.name, "ui.db")

    @classmethod
    def tearDownClass(cls):
        os.environ.pop("TECHCARE_DB", None)
        cls._tmp.cleanup()

    def fresh(self, page=PAGES[0]):
        at = AppTest.from_file(APP, default_timeout=30)
        at.session_state["page"] = page
        return at.run()

    def test_app_starts_without_exception(self):
        self.assertFalse(self.fresh().exception)

    def test_every_page_renders(self):
        for page in PAGES:
            at = self.fresh(page)
            self.assertFalse(at.exception, f"{page}: {at.exception}")

    def test_wizard_happy_path_reaches_report(self):
        at = self.fresh(PAGES[1])
        at.button(key="next_2").click().run()
        at.checkbox(key="cb_no_power").check().run()
        at.checkbox(key="cb_no_light").check().run()
        at.button(key="next_3").click().run()
        at.button(key="next_4").click().run()
        self.assertFalse(at.exception)
        self.assertEqual(at.session_state["step"], 4)
        self.assertEqual(at.session_state["report"]["results"][0]["rule_id"], "PWR-01")

    def test_cannot_continue_without_symptoms(self):
        at = self.fresh(PAGES[1])
        at.button(key="next_2").click().run()
        at.button(key="next_3").click().run()
        self.assertEqual(at.session_state["step"], 2)
        self.assertTrue(at.warning)

    def test_red_flag_shows_safety_alert(self):
        at = self.fresh(PAGES[1])
        at.checkbox(key="rf_cb_rf_smoke").check().run()
        self.assertTrue(at.error)

    def test_quality_page_runs_scenarios(self):
        at = self.fresh(PAGES[6])
        at.button(key="qa_sc_btn").click().run()
        self.assertFalse(at.exception)
        self.assertTrue(all(r["passed"] for r in at.session_state["qa_scen"]))


if __name__ == "__main__":
    unittest.main()
