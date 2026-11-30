"""Part 01 · How pytest works: discovery, the life of a test, the results.

See what pytest FINDS, without running anything:
    uv run pytest tests/lecture_8/test_01_lifecycle.py --collect-only -q

Run with a short summary of every result (-rA):
    uv run pytest tests/lecture_8/test_01_lifecycle.py -v -rA

The two red tests (failed, error) are switched off by default, so the
whole project stays green. Switch them on in PowerShell:
    $env:LECTURE8_FAIL = "1"; uv run pytest tests/lecture_8/test_01_lifecycle.py -v
    Remove-Item Env:LECTURE8_FAIL
"""
import os
import sys

import pytest

SHOW_FAILURES = os.getenv("LECTURE8_FAIL") == "1"
red_demo = pytest.mark.skipif(not SHOW_FAILURES, reason="set LECTURE8_FAIL=1 to see it")


# ---------------------------------------------------------------- discovery
def helper_not_a_test():
    """No 'test_' at the start: pytest does NOT collect this function."""
    return 42


class TestDiscovery:
    """A class whose name starts with 'Test' and has no __init__ is collected."""

    def test_method_is_collected(self):
        assert helper_not_a_test() == 42


# ---------------------------------------------------------------- the results
def test_passed():
    """PASSED: every assert in the test body is true."""
    assert 2 + 2 == 4


@red_demo
def test_failed():
    """FAILED: an assert in the TEST BODY is false.

    Look at the output: pytest shows both sides of ==
    (this is called "assertion rewriting").
    """
    prices = [29.99, 9.99, 15.99]
    assert sorted(prices) == prices


@pytest.fixture
def broken_fixture():
    raise ConnectionError("the test site is down")


@red_demo
def test_error(broken_fixture):
    """ERROR (not failed): the problem is in the SETUP, the body never ran."""
    assert True


@pytest.mark.skip(reason="the feature is not ready yet")
def test_skipped():
    """SKIPPED: we decided not to run it."""
    assert False


@pytest.mark.skipif(sys.platform != "win32", reason="Windows only")
def test_only_on_windows():
    """SKIPPED or PASSED: depends on the computer."""
    assert os.sep == "\\"


@pytest.mark.xfail(reason="known bug: the total is rounded wrong", strict=False)
def test_known_bug():
    """XFAIL: we EXPECT it to fail because of a known bug."""
    assert round(0.1 + 0.2, 20) == 0.3


@pytest.mark.xfail(reason="the bug was fixed, but nobody removed the mark")
def test_bug_already_fixed():
    """XPASS: expected to fail, but passed. With xfail_strict = true this is FAILED."""
    assert round(0.1 + 0.2, 2) == 0.3
