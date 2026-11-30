"""Part 05 · Allure metadata: title, description, severity, tags, Behaviors, links.

Run, then look at three places in the report:
  * Suites — the titles and the severity icons;
  * Behaviors — the tree Epic → Feature → Story;
  * the test page — description, tags, owner and links.

    uv run pytest tests/lecture_8/test_06_allure_metadata.py --alluredir=allure-results --clean-alluredir
    uv run python allure_tool.py serve

Choose tests by Allure labels (options of allure-pytest):
    uv run pytest tests/lecture_8 --allure-severities blocker,critical --alluredir=allure-results
    uv run pytest tests/lecture_8 --allure-features "Login" --alluredir=allure-results
"""
import allure
import pytest
from allure_commons.types import Severity
from playwright.sync_api import Page, expect

from .pages.saucedemo import LoginPage


@allure.epic("SauceDemo shop")          # the biggest group: a product or a big area
@allure.feature("Login")                # a function of the product
@allure.label("owner", "nika.zhordania")
@allure.link("https://www.saucedemo.com", name="SauceDemo")
class TestLogin:
    @allure.story("Valid user")         # one user story of the feature
    @allure.title("TC-01 · standard_user sees the products")
    @allure.description(
        "A user with a correct name and password logs in "
        "and sees the Products page with 6 products."
    )
    @allure.severity(Severity.BLOCKER)  # blocker, critical, normal, minor, trivial
    @allure.tag("smoke", "positive")
    @pytest.mark.smoke
    def test_valid_login(self, page: Page):
        inventory = LoginPage(page).open().login("standard_user")
        with allure.step("Check: 6 products on the page"):
            expect(inventory.names).to_have_count(6)

    @allure.story("Blocked user")
    @allure.title("TC-02 · locked_out_user gets an error")
    @allure.severity(Severity.CRITICAL)
    @allure.tag("negative")
    @allure.issue("https://github.com/saucelabs/sample-app-web/issues", name="BUG-17")
    @allure.testcase("https://www.saucedemo.com", name="TC-02 in the test plan")
    def test_locked_out_user(self, page: Page):
        login_page = LoginPage(page).open()
        login_page.login("locked_out_user")
        with allure.step("Check: the error message"):
            expect(login_page.error).to_have_text(
                "Epic sadface: Sorry, this user has been locked out."
            )


@allure.epic("SauceDemo shop")
@allure.feature("Cart")
@allure.story("Add products")
@allure.severity(Severity.NORMAL)
def test_dynamic_title(page: Page):
    """allure.dynamic.*: set or change the metadata WHILE the test runs."""
    inventory = LoginPage(page).open().login("standard_user")
    count = inventory.names.count()
    allure.dynamic.title(f"The shop shows {count} products")
    allure.dynamic.description(f"Counted on the page at run time: {count}.")
    assert count == 6
