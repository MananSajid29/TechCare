import io
import json
import unittest

import _path  # noqa: F401
import cli


def run(*argv):
    buf = io.StringIO()
    code = cli.main(list(argv), out=buf)
    return code, buf.getvalue()


class CliTests(unittest.TestCase):
    def test_text_output(self):
        code, out = run("--symptoms", "no_power,no_light")
        self.assertEqual(code, 0)
        self.assertIn("Power adapter", out)

    def test_json_output(self):
        code, out = run("--symptoms", "mic", "--format", "json")
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["results"][0]["rule_id"], "AUD-03")

    def test_list_symptoms_filtered(self):
        code, out = run("--list-symptoms", "--category", "Audio")
        self.assertEqual(code, 0)
        self.assertIn("mic", out)
        self.assertNotIn("no_power", out)

    def test_invalid_symptom_returns_error_code(self):
        self.assertEqual(run("--symptoms", "bogus")[0], 1)

    def test_no_arguments_returns_usage_code(self):
        self.assertEqual(run()[0], 2)

    def test_interactive_session(self):
        answers = iter(["4", "2", "y", "n", "skip"])  # Network, 2nd symptom, then follow-ups
        data = cli.interactive("Not sure", out=io.StringIO(), inp=lambda prompt="": next(answers))
        self.assertIn("no_internet", data["symptoms"])


if __name__ == "__main__":
    unittest.main()
