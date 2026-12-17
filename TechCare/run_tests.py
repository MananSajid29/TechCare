"""One-command test runner with a readable summary.

    python run_tests.py            # all tests
    python run_tests.py -k storage # only tests whose name contains 'storage'
"""
import sys
import time
import unittest

import qa


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    pattern = argv[argv.index("-k") + 1] if "-k" in argv else None
    suite = unittest.defaultTestLoader.discover("tests", top_level_dir="tests")

    def flatten(s):
        for t in s:
            yield from flatten(t) if isinstance(t, unittest.TestSuite) else [t]

    tests = [t for t in flatten(suite) if not pattern or pattern in t.id()]
    start = time.perf_counter()
    result = unittest.TextTestRunner(verbosity=2).run(unittest.TestSuite(tests))
    print("\n" + "=" * 60)
    print(f"Tests run: {result.testsRun} | failures: {len(result.failures)} | errors: {len(result.errors)} "
          f"| skipped: {len(result.skipped)} | {time.perf_counter() - start:.2f}s")
    issues = qa.validate_knowledge_base()
    print("Knowledge-base validation:", "OK" if not issues else issues)
    scen = qa.run_scenarios()
    print(f"Scenario regression: {sum(r['passed'] for r in scen)}/{len(scen)} passed")
    return 0 if result.wasSuccessful() and not issues else 1


if __name__ == "__main__":
    sys.exit(main())
