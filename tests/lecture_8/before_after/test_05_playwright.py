"""Before / after with a real browser on saucedemo.com.

    @BeforeSuite   pytest-playwright gives `browser` (scope="session"): one browser for the run
    @BeforeClass   log in ONCE and save the cookies to a file (storage_state)
    @BeforeMethod  a NEW context with those cookies: logged in, no login form
    @AfterMethod   a screenshot into Allure, then close the context
    @AfterClass    nothing to close: the cookie file is in a temp folder

Every test gets its own clean context, so the cart is empty again in every test.

Run:
    uv run pytest tests/lecture_8/before_after/test_05_playwright.py -s -v

In Allure the fixtures are in "Set up" and "Tear down" of each test, with the titles below:
    uv run pytest tests/lecture_8/before_after/test_05_playwright.py --alluredir=allure-results --clean-alluredir
    uv run python allure_tool.py serve
"""
import allure
import pytest
from allure_commons.types import AttachmentType
from playwright.sync_api import Browser, expect

from ..pages.saucedemo import BASE, InventoryPage, LoginPage
from .journal import log


class TestLoggedInShop:

    @pytest.fixture(scope="class")
    @classmethod                                     # a class fixture gets cls, not a test object
    @allure.title("@BeforeClass: log in once and save the cookies")   # the name in Allure
    def login_state(cls, browser: Browser, tmp_path_factory):
        state = tmp_path_factory.mktemp("auth") / "state.json"
        context = browser.new_context()
        page = context.new_page()
        LoginPage(page).open().login("standard_user")
        expect(page).to_have_url(f"{BASE}/inventory.html")
        context.storage_state(path=state)            # cookies + localStorage → JSON file
        context.close()
        log("@BeforeClass    logged in once, cookies saved")
        yield state
        log("@AfterClass     done: the cookie file is deleted with the temp folder")

    @pytest.fixture
    @allure.title("@BeforeMethod: new context with the cookies")
    def shop(self, browser: Browser, login_state):
        context = browser.new_context(storage_state=login_state)
        page = context.new_page()
        page.goto(f"{BASE}/inventory.html")          # no login form: the cookie does it
        log("@BeforeMethod   new context, products page open")
        yield InventoryPage(page)
        try:                                         # never crash the "after" part
            allure.attach(page.screenshot(), name="@AfterMethod: last screen",
                          attachment_type=AttachmentType.PNG)
        finally:
            context.close()
            log("@AfterMethod    screenshot taken, context closed")

    def test_products_page_without_login_form(self, shop):
        expect(shop.title).to_have_text("Products")
        expect(shop.names).to_have_count(6)

    def test_add_to_cart(self, shop):
        shop.add_to_cart("sauce-labs-backpack")
        expect(shop.cart_badge).to_have_text("1")

    def test_cart_is_empty_in_a_new_context(self, shop):
        expect(shop.cart_badge).to_have_count(0)    # the backpack from the test above is gone
