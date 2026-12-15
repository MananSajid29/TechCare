import csv
import io
import json
import unittest
from html.parser import HTMLParser

import _path  # noqa: F401
from inference_engine import assess_urgency, diagnose_all
from report import build_csv_report, build_html_report, build_json_report, build_text_report


def entry(symptoms, flags=(), details=""):
    res = diagnose_all(symptoms)
    return {"device": "Desktop PC", "os": "Linux", "details": details, "symptoms": symptoms, "absent": [],
            "red_flags": list(flags), "results": res, "urgency": assess_urgency(res, flags)}


class ReportTests(unittest.TestCase):
    def test_text_report_contents(self):
        txt = build_text_report(entry(["no_power", "no_light"], details="since morning"))
        for needle in ("TECHCARE DIAGNOSIS REPORT", "Power adapter", "100%", "Desktop PC", "since morning", "educational"):
            self.assertIn(needle, txt)

    def test_text_report_red_flags_and_warning(self):
        txt = build_text_report(entry(["disk_noise"], flags=["rf_liquid"]))
        self.assertIn("SAFETY RED FLAGS", txt)
        self.assertIn("Liquid", txt)
        self.assertIn("Urgency: Critical", txt)
        self.assertIn("WARNING", txt)

    def test_text_report_no_results(self):
        self.assertIn("No matching rule", build_text_report(entry([])))

    def test_max_results(self):
        e = entry(["slow_apps", "freeze", "slow_start", "fan_loud"])
        txt = build_text_report(e, max_results=1)
        self.assertEqual(txt.count("Recommended actions"), 1)

    def test_json_report_is_valid(self):
        data = json.loads(build_json_report(entry(["mic"])))
        self.assertEqual(data["results"][0]["rule_id"], "AUD-03")
        self.assertEqual(data["symptoms"], ["Microphone is not detected"])

    def test_csv_report_is_parseable(self):
        rows = list(csv.reader(io.StringIO(build_csv_report(entry(["no_power", "no_light"])))))
        self.assertEqual(rows[0][0], "rank")
        self.assertEqual(rows[1][1], "PWR-01")
        self.assertEqual(rows[1][4], "100")

    def test_html_report_is_escaped_and_well_formed(self):
        e = entry(["mic"], details="<script>alert(1)</script>")
        out = build_html_report(e)
        self.assertNotIn("<script>alert(1)</script>", out)
        self.assertIn("&lt;script&gt;", out)

        class P(HTMLParser):
            def __init__(self):
                super().__init__()
                self.stack = []

            def handle_starttag(self, tag, attrs):
                if tag not in ("meta", "br", "i", "li"):
                    self.stack.append(tag)

            def handle_endtag(self, tag):
                if tag in ("i", "li"):
                    return
                assert self.stack and self.stack.pop() == tag, f"unbalanced </{tag}>"

        p = P()
        p.feed(out)
        self.assertEqual(p.stack, [])


if __name__ == "__main__":
    unittest.main()
