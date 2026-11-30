"""The "after" part: when it runs, in which order, and what it knows.

    1. after yield = @AfterMethod(alwaysRun = true): it runs when the test FAILS too
    2. many fixtures: "after" runs in the REVERSE order (the last made is closed first)
    3. request.addfinalizer: register a clean-up right after you create a thing
    4. the result of the test in the "after" part (TestNG: ITestResult)
    5. if a "before" part fails: the test is ERROR, that fixture's "after" part does NOT run,
       but the fixtures made before it are still closed

Run:
    uv run pytest tests/lecture_8/before_after/test_03_after_always_runs.py -s -v

Red demos (a failed test and an error in setup) — switch them on in PowerShell:
    $env:LECTURE8_FAIL = "1"; uv run pytest tests/lecture_8/before_after/test_03_after_always_runs.py -s -v
    Remove-Item Env:LECTURE8_FAIL
"""
import os

import pytest

from .journal import REPORTS, log

SHOW_FAILURES = os.getenv("LECTURE8_FAIL") == "1"
red_demo = pytest.mark.skipif(not SHOW_FAILURES, reason="set LECTURE8_FAIL=1 to see it")


# ---------------------------------------------------------------- 1 + 4
@pytest.fixture(autouse=True)
def after_method_with_result(request):
    """@AfterMethod that knows the result. conftest.py keeps it in REPORTS."""
    yield
    report = request.node.stash[REPORTS].get("call")    # no "call" when the setup failed
    result = report.outcome.upper() if report else "NOT RUN (error in setup)"
    log(f"@AfterMethod     {request.node.name}: {result}")


def test_passes():
    log("TEST             test_passes")


@red_demo
def test_fails_but_after_still_runs():
    log("TEST             test_fails_but_after_still_runs")
    assert "Products" == "Our products"          # FAILED, the "after" part still prints


# ---------------------------------------------------------------- 2
@pytest.fixture
def database():
    log("before database  open the connection")
    yield "db"
    log("after  database  close the connection   ← closed LAST")


@pytest.fixture
def user(database):
    log("before user      create a user in the database")
    yield "standard_user"
    log("after  user      delete the user        ← closed FIRST")


def test_reverse_order(user):
    log("TEST             test_reverse_order")
    assert user == "standard_user"


# ---------------------------------------------------------------- 3
@pytest.fixture
def two_files(request, tmp_path):
    """addfinalizer: each clean-up is added as soon as its thing exists."""
    first = tmp_path / "first.txt"
    first.write_text("1")
    request.addfinalizer(lambda: log("finalizer        delete first.txt"))
    second = tmp_path / "second.txt"
    second.write_text("2")
    request.addfinalizer(lambda: log("finalizer        delete second.txt   ← runs first"))
    return first, second


def test_finalizers(two_files):
    log("TEST             test_finalizers")
    assert all(path.exists() for path in two_files)


# ---------------------------------------------------------------- 5
@pytest.fixture
def broken_setup():
    log("before broken    the 'before' part fails …")
    raise ConnectionError("the test server does not answer")
    yield                                         # never reached: no "after" part
    log("after  broken    this line never runs")


@red_demo
def test_error_in_setup(broken_setup):
    log("TEST             this line never runs: the test is ERROR, not FAILED")
