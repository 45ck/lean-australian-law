"""Test deliberate faults on an isolated selector, then the unchanged implementation."""
from unittest.mock import patch
from research import history
from research.test_history import History

choose = history.select


def main():
    mutants = [
        ("test_no_hindsight", lambda rows, k, d, a: choose(rows, k, d, "9999-12-31"),
         "commencement_recorded", "no_visible_event"),
        ("test_no_resurrection", lambda rows, k, d, a: choose(
            [r for r in rows if r["kind"] != "repeal"], k, d, a), "version_recorded", "repealed"),
        ("test_amendment_boundary", lambda rows, k, d, a: choose(
            [r for r in rows if r["kind"] != "replace"], k, d, a), "purpose-1984", "purpose-2011"),
    ]
    for test, mutant, wrong, expected in mutants:
        with patch.object(history, "select", mutant):
            red = History(test).run()
        if red.errors or len(red.failures) != 1 or not all(
                s in red.failures[0][1] for s in (wrong, expected)):
            raise RuntimeError("surviving mutation or unexpected failure", test, red.errors, red.failures)
        green = History(test).run()
        if not green.wasSuccessful() or green.testsRun != 1:
            raise RuntimeError("regression", test, green.errors, green.failures)
        print(test, "failed with", wrong, "and passed with", expected)


if __name__ == "__main__":
    main()
