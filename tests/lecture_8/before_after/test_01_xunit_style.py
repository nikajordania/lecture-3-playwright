"""xUnit style: setup_* / teardown_* methods — the closest to TestNG and JUnit.

pytest finds these by their NAME, no decorator needed:

    setup_module   / teardown_module     once per file
    setup_function / teardown_function   around every test FUNCTION (not methods)
    setup_class    / teardown_class      once per class     = @BeforeClass  / @AfterClass
    setup_method   / teardown_method     around every method = @BeforeMethod / @AfterMethod

Run:
    uv run pytest tests/lecture_8/before_after/test_01_xunit_style.py -s -v

Good for code moved from unittest or TestNG. For new code use fixtures (test_02):
they can give a value to the test and can be shared through conftest.py.
"""
from .journal import log


def setup_module(module):
    log("setup_module      the file starts")


def teardown_module(module):
    log("teardown_module   the file is done")


def setup_function(function):
    log(f"setup_function    before {function.__name__}")


def teardown_function(function):
    log(f"teardown_function after {function.__name__}")


def test_plain_function():
    log("TEST              test_plain_function")
    assert 2 + 2 == 4


class TestAccount:
    """Like a TestNG class: @BeforeClass, @BeforeMethod and @Test methods."""

    @classmethod
    def setup_class(cls):
        log("setup_class       once for TestAccount")
        cls.users = {"standard_user": "secret_sauce"}      # shared by every method

    @classmethod
    def teardown_class(cls):
        log("teardown_class    TestAccount is done")
        cls.users.clear()

    def setup_method(self, method):
        log(f"setup_method      before {method.__name__}")
        self.cart = []                                       # NEW for every method

    def teardown_method(self, method):
        log(f"teardown_method   after {method.__name__}")

    def test_user_exists(self):
        log("TEST              test_user_exists")
        assert "standard_user" in self.users

    def test_add_to_cart(self):
        log("TEST              test_add_to_cart")
        self.cart.append("backpack")
        assert self.cart == ["backpack"]

    def test_cart_is_new_for_every_method(self):
        log("TEST              test_cart_is_new_for_every_method")
        assert self.cart == []                               # the item from the test above is gone
