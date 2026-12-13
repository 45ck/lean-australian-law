"""Run one named regression against a defective implementation and then the release."""
import unittest
from unittest.mock import patch

from authority import benchmark
from authority.test_benchmark import AuthorityTests

original = benchmark.classify


def collapsed(*args, **kwargs):
    value = original(*args, **kwargs)
    return "not_established" if value == "not_reached" else value


def main():
    name = "test_duncan_question_not_answered_is_not_rejection"
    with patch.object(benchmark, "classify", collapsed):
        red = AuthorityTests(name).run()
    if red.errors or len(red.failures) != 1 or not all(
            value in red.failures[0][1] for value in ("'not_established'", "'not_reached'")):
        raise RuntimeError("Wrong or surviving mutation", red.errors, red.failures)
    print(name, "RED as expected. Actual not_established. Expected not_reached.")
    green = AuthorityTests(name).run()
    if not green.wasSuccessful() or green.testsRun != 1:
        raise RuntimeError("Regression present", green.errors, green.failures)
    print(name, "GREEN on the original evaluator.")


if __name__ == "__main__":
    main()
