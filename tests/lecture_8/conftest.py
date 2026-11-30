"""Fixtures and hooks only for tests/lecture_8.

Three ideas from lecture 8 live here:
  1. a fixture with the same name replaces the one from the root conftest.py;
  2. fixtures with different scopes (session, module, function);
  3. hooks: a screenshot for Allure when a test fails, and the
     environment.properties / categories.json files for the report.
"""
import platform
import shutil
from pathlib import Path

import allure
import pytest
from allure_commons.types import AttachmentType

HERE = Path(__file__).parent


# ---------------------------------------------------------------- 1. override
@pytest.fixture(autouse=True)
def block_ads():
    """Replaces block_ads from the ROOT conftest.py, only in this folder.

    The root version needs `page`, so EVERY test would open a browser.
    Many lecture 8 tests are plain Python and need no browser at all.
    The sites we open here (saucedemo.com) have no ads.
    """
    yield


# ---------------------------------------------------------------- 2. scopes
@pytest.fixture(scope="session")
def run_id():
    """Made ONCE for the whole run. Run with -s to see the prints."""
    print("\n[session] setup: one id for the whole run")
    yield "run-2026-11"
    print("\n[session] teardown: the run is over")


@pytest.fixture(scope="module")
def shop_data():
    """Made once for every test FILE that uses it."""
    print("\n[module] setup: read the test data")
    return {"user": "standard_user", "password": "secret_sauce"}


@pytest.fixture
def cart():
    """scope="function" (the default): a NEW object for every test."""
    items = []
    print("\n[function] setup: empty cart")
    yield items                      # the test runs here
    print(f"\n[function] teardown: cart had {len(items)} item(s)")
    items.clear()


# ---------------------------------------------------------------- 3. hooks
@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Runs after setup, call and teardown of every test in this folder.

    When the test body ("call") fails and the test used `page`,
    attach the URL and a full-page screenshot to the Allure report.
    """
    outcome = yield
    report = outcome.get_result()
    if report.when != "call" or not report.failed:
        return
    page = item.funcargs.get("page")
    if page is None:
        return
    allure.attach(page.url, name="URL at failure", attachment_type=AttachmentType.TEXT)
    try:  # a screenshot can time out on a slow page: never crash the run here
        png = page.screenshot(full_page=True)
    except Exception:
        return
    allure.attach(png, name="Failure screenshot", attachment_type=AttachmentType.PNG)


def pytest_sessionfinish(session):
    """After the run: put environment.properties and categories.json into allure-results.

    The report shows them on the Overview page (Environment, Categories).
    """
    if hasattr(session.config, "workerinput"):   # pytest-xdist worker: skip
        return
    results = session.config.getoption("--alluredir", default=None)
    if not results:                              # run without --alluredir
        return
    results = Path(results)
    results.mkdir(parents=True, exist_ok=True)
    env = {
        "Python": platform.python_version(),
        "OS": f"{platform.system()} {platform.release()}",
        "Browser": ", ".join(session.config.getoption("--browser", default=None) or ["chromium"]),
        "Site": "https://www.saucedemo.com",
    }
    lines = [f"{key}={value}" for key, value in env.items()]
    (results / "environment.properties").write_text("\n".join(lines), encoding="utf-8")
    shutil.copy(HERE / "categories.json", results / "categories.json")
