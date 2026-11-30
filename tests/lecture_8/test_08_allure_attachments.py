"""Part 05 · Allure attachments: screenshots, text, JSON, HTML, files, a Playwright trace.

    uv run pytest tests/lecture_8/test_08_allure_attachments.py --alluredir=allure-results --clean-alluredir
    uv run python allure_tool.py serve

A screenshot on FAILURE is automatic: see the hook in conftest.py.
See it with the red demo test (PowerShell):
    $env:LECTURE8_FAIL = "1"; uv run pytest tests/lecture_8/test_08_allure_attachments.py --alluredir=allure-results
    Remove-Item Env:LECTURE8_FAIL
"""
import json
import os

import allure
import pytest
from allure_commons.types import AttachmentType
from playwright.sync_api import BrowserContext, Page, expect

from .pages.saucedemo import LoginPage

SHOW_FAILURES = os.getenv("LECTURE8_FAIL") == "1"


@allure.feature("Attachments")
def test_screenshots(page: Page):
    inventory = LoginPage(page).open().login("standard_user")

    # 1. the whole page
    allure.attach(page.screenshot(full_page=True), name="Products page",
                  attachment_type=AttachmentType.PNG)

    # 2. one element only
    first_card = page.locator("[data-test='inventory-item']").first
    allure.attach(first_card.screenshot(), name="First product card",
                  attachment_type=AttachmentType.PNG)

    expect(inventory.title).to_have_text("Products")


@allure.feature("Attachments")
def test_text_json_html(page: Page):
    inventory = LoginPage(page).open().login("standard_user")
    names = inventory.names.all_inner_texts()
    prices = inventory.prices.all_inner_texts()

    # text: short facts, for example the URL
    allure.attach(page.url, name="URL", attachment_type=AttachmentType.TEXT)

    # JSON: test data the report reader can check
    data = dict(zip(names, prices))
    allure.attach(json.dumps(data, indent=2), name="Products and prices",
                  attachment_type=AttachmentType.JSON)

    # HTML: a part of the page as the browser had it
    allure.attach(page.locator("[data-test='inventory-list']").inner_html(),
                  name="Product list HTML", attachment_type=AttachmentType.HTML)

    assert len(data) == 6


@allure.feature("Attachments")
def test_attach_file(page: Page, tmp_path):
    """allure.attach.file: attach a file that is already on the disk."""
    LoginPage(page).open().login("standard_user")
    path = tmp_path / "cookies.json"
    path.write_text(json.dumps(page.context.cookies(), indent=2), encoding="utf-8")
    allure.attach.file(path, name="Cookies after login", attachment_type=AttachmentType.JSON)


@allure.feature("Attachments")
def test_trace_in_report(page: Page, context: BrowserContext, tmp_path):
    """A Playwright trace in the report: download it and open
    with `uv run playwright show-trace trace.zip` or https://trace.playwright.dev
    """
    context.tracing.start(screenshots=True, snapshots=True)
    inventory = LoginPage(page).open().login("standard_user")
    inventory.add_to_cart("sauce-labs-backpack")
    trace = tmp_path / "trace.zip"
    context.tracing.stop(path=trace)
    allure.attach.file(trace, name="Playwright trace", extension="zip")
    expect(inventory.cart_badge).to_have_text("1")


@allure.feature("Attachments")
@pytest.mark.skipif(not SHOW_FAILURES, reason="set LECTURE8_FAIL=1 to see it")
def test_failure_gets_screenshot(page: Page):
    """Fails on purpose: the hook in conftest.py adds the URL and a screenshot."""
    inventory = LoginPage(page).open().login("standard_user")
    expect(inventory.title).to_have_text("Our products", timeout=2000)
