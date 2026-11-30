"""Part 05 · Allure steps: the story of a test, line by line.

Run and open the report:
    uv run pytest tests/lecture_8/test_05_allure_steps.py --alluredir=allure-results --clean-alluredir
    uv run python allure_tool.py serve

Two ways to make a step:
  * `with allure.step("…"):` — around a few lines in the test;
  * `@allure.step("…")` — on a method, see pages/saucedemo.py.
Steps can be inside steps: the report shows them as a tree.
"""
import allure
from playwright.sync_api import Page, expect

from .pages.saucedemo import LoginPage


def test_login_with_context_steps(page: Page):
    """Steps written with `with`: good for a short test without page objects."""
    with allure.step("Open the login page"):
        page.goto("https://www.saucedemo.com/")

    with allure.step("Log in as standard_user"):
        with allure.step("Type the user name"):          # a step inside a step
            page.locator("[data-test='username']").fill("standard_user")
        with allure.step("Type the password"):
            page.locator("[data-test='password']").fill("secret_sauce")
        with allure.step("Click Login"):
            page.locator("[data-test='login-button']").click()

    with allure.step("Check: the Products page is open"):
        expect(page.locator("[data-test='title']")).to_have_text("Products")


def test_cart_with_page_object_steps(page: Page):
    """Steps come from @allure.step in the page objects: the test stays short."""
    inventory = LoginPage(page).open().login("standard_user")
    inventory.add_to_cart("sauce-labs-backpack")
    inventory.add_to_cart("sauce-labs-bike-light")

    with allure.step("Check: the cart badge shows 2"):
        expect(inventory.cart_badge).to_have_text("2")

    cart = inventory.open_cart()
    cart.remove("sauce-labs-bike-light")

    with allure.step("Check: only the backpack is left"):
        expect(cart.names).to_have_text(["Sauce Labs Backpack"])
