"""Before / after for the WHOLE run and for this folder.

TestNG                         pytest
@BeforeSuite  / @AfterSuite    fixture with scope="session"   ← here
@BeforeTest   / @AfterTest     fixture with scope="package"   ← here
@BeforeClass  / @AfterClass    scope="class"     (test_01, test_02)
@BeforeMethod / @AfterMethod   scope="function"  (test_01, test_02, test_03)
@BeforeGroups / @AfterGroups   marker + fixture  (test_04)

autouse=True: every test in this folder gets the fixture without asking,
like a method with an annotation in a TestNG base class.

Run with -s to see the order:
    uv run pytest tests/lecture_8/before_after -s -v
"""
import pytest

from .journal import REPORTS, log


@pytest.fixture(scope="session", autouse=True)
def before_after_suite():
    log("@BeforeSuite    session fixture: once, before the first test of the run")
    yield                                   # ← all tests run here
    log("@AfterSuite     session fixture: once, after the last test of the run")


@pytest.fixture(scope="package", autouse=True)
def before_after_test():
    log("@BeforeTest     package fixture: before the first test in before_after/")
    yield
    log("@AfterTest      package fixture: after the last test in before_after/")


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Keep the report of every phase (setup, call, teardown) on the test item.

    An "after" fixture can then read request.node.stash[REPORTS]["call"]
    and see if the test passed (see test_03).
    """
    outcome = yield
    report = outcome.get_result()
    item.stash.setdefault(REPORTS, {})[report.when] = report
