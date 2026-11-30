"""SauceDemo pages where every action is an Allure step.

The same Page Object rules as in lecture 6:
  * element → locator attribute, action → method;
  * NO asserts here: pages DO things, tests CHECK things.

New in lecture 8: @allure.step on every action. The text in {…} is
filled with the argument, so the report shows
"Log in as 'standard_user'" and not just "login".
Passwords are NOT put into the step name.
"""
import allure
from playwright.sync_api import Page

BASE = "https://www.saucedemo.com"


def by_test(page: Page, name: str):
    """SauceDemo marks its elements with data-test="…"."""
    return page.locator(f"[data-test='{name}']")


class LoginPage:
    def __init__(self, page: Page):
        self.page = page
        self.username = by_test(page, "username")
        self.password = by_test(page, "password")
        self.login_button = by_test(page, "login-button")
        self.error = by_test(page, "error")

    @allure.step("Open saucedemo.com")
    def open(self) -> "LoginPage":
        self.page.goto(BASE)
        return self

    @allure.step("Log in as '{username}'")
    def login(self, username: str, password: str = "secret_sauce") -> "InventoryPage":
        self.username.fill(username)
        self.password.fill(password)
        self.login_button.click()
        return InventoryPage(self.page)


class InventoryPage:
    def __init__(self, page: Page):
        self.page = page
        self.title = by_test(page, "title")
        self.names = by_test(page, "inventory-item-name")
        self.prices = by_test(page, "inventory-item-price")
        self.sort = by_test(page, "product-sort-container")
        self.cart_badge = by_test(page, "shopping-cart-badge")

    @allure.step("Sort products: {value}")
    def sort_by(self, value: str) -> None:
        self.sort.select_option(value)

    @allure.step("Add to cart: {product_id}")
    def add_to_cart(self, product_id: str) -> None:
        by_test(self.page, f"add-to-cart-{product_id}").click()

    @allure.step("Open the cart")
    def open_cart(self) -> "CartPage":
        by_test(self.page, "shopping-cart-link").click()
        return CartPage(self.page)


class CartPage:
    def __init__(self, page: Page):
        self.page = page
        self.items = by_test(page, "inventory-item")
        self.names = by_test(page, "inventory-item-name")

    @allure.step("Remove from cart: {product_id}")
    def remove(self, product_id: str) -> None:
        by_test(self.page, f"remove-{product_id}").click()
