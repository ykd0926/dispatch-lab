"""Run one version and emit both unittest output and machine-readable results."""
import argparse
import json
import sys
import unittest

from test_dispatch import DispatchTests, EXTENDED, ORIGINAL


class Result(unittest.TextTestResult):
    def record(self, test, status, error=None):
        item = dict(case=test.id().split(".test_")[-1],
                    inputs=[r.id for r in test.rows],
                    expected=test.expected,
                    actual=type(error).__name__ if status == "ERROR" else test.actual,
                    status=status)
        if error is not None:
            item["message"] = str(error)
        self.stream.writeln("RESULT " + json.dumps(item, sort_keys=True))

    def addSuccess(self, test):
        super().addSuccess(test)
        self.record(test, "PASS")

    def addFailure(self, test, err):
        super().addFailure(test, err)
        self.record(test, "FAIL", err[1])

    def addError(self, test, err):
        super().addError(test, err)
        self.record(test, "ERROR", err[1])


def main():
    parser = argparse.ArgumentParser(description="Run the original three or extended five tests.")
    parser.add_argument("version", choices=("before", "after"))
    parser.add_argument("suite", choices=("original", "extended"))
    args = parser.parse_args()
    if args.version == "before":
        from before.dispatch import next_task
    else:
        from dispatch import next_task
    names = ORIGINAL if args.suite == "original" else EXTENDED
    suite = unittest.TestSuite()
    for name in names:
        test = DispatchTests("test_" + name)
        test.select = next_task
        suite.addTest(test)
    print("version={} suite={} selector={}.next_task".format(
        args.version, args.suite, next_task.__module__), flush=True)
    result = unittest.TextTestRunner(stream=sys.stdout, verbosity=2, resultclass=Result).run(suite)
    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    sys.exit(main())
