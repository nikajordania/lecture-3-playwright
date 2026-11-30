"""Part 05 · Allure parameters: every parametrize case is its own test in the report.

    uv run pytest tests/lecture_8/test_07_allure_parameters.py --alluredir=allure-results --clean-alluredir
    uv run python allure_tool.py serve

In the report, open a test: the "Parameters" block shows the values.
{sort_value} in @allure.title is filled with the parameter of the case.
"""
import allure
import pytest
from allure_commons.types import ParameterMode
from playwright.sync_api import Page, expect

from .pages.saucedemo import LoginPage

SORT_CASES = [
    ("az", "Sauce Labs Backpack", "$29.99"),
    ("za", "Test.allTheThings() T-Shirt (Red)", "$15.99"),
    ("lohi", "Sauce Labs Onesie", "$7.99"),
    ("hilo", "Sauce Labs Fleece Jacket", "$49.99"),
]


@allure.feature("Sorting")
@allure.title("Sort '{sort_value}': first product is {first_name}")
@pytest.mark.parametrize(("sort_value", "first_name", "first_price"), SORT_CASES)
def test_sort(page: Page, sort_value, first_name, first_price):
    inventory = LoginPage(page).open().login("standard_user")
    inventory.sort_by(sort_value)
    with allure.step("Check the first product"):
        expect(inventory.names.first).to_have_text(first_name)
        expect(inventory.prices.first).to_have_text(first_price)


# The password is NOT a parametrize argument: every parametrize argument is
# shown in the report as it is. We look it up and add it ourselves, MASKED.
LOGIN_CASES = {
    "locked_out_user": ("secret_sauce", "Epic sadface: Sorry, this user has been locked out."),
    "standard_user": ("wrong", "Epic sadface: Username and password do not match any user in this service"),
    "": ("secret_sauce", "Epic sadface: Username is required"),
}


@allure.feature("Login")
@allure.title("Login error for '{username}'")
@pytest.mark.parametrize("username", list(LOGIN_CASES), ids=["locked", "wrong-password", "empty-name"])
def test_login_errors(page: Page, username):
    password, error = LOGIN_CASES[username]
    # MASKED: the report shows ****** instead of the value
    allure.dynamic.parameter("password", password, mode=ParameterMode.MASKED)
    allure.dynamic.parameter("expected error", error)

    login_page = LoginPage(page).open()
    login_page.login(username, password)
    expect(login_page.error).to_have_text(error)


@allure.feature("Cart")
def test_extra_parameter(page: Page):
    """Parameters that are not from parametrize: test data, settings, secrets."""
    product = "sauce-labs-onesie"
    allure.dynamic.parameter("product", product)
    # HIDDEN: used by the test, but NOT shown in the report at all
    allure.dynamic.parameter("api token", "demo-token-123", mode=ParameterMode.HIDDEN)

    inventory = LoginPage(page).open().login("standard_user")
    inventory.add_to_cart(product)
    expect(inventory.cart_badge).to_have_text("1")
