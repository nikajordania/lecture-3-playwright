"""Fixture style: the same before / after, written as fixtures with yield.

    code BEFORE yield   = @Before…
    code AFTER yield    = @After…  (it runs even when the test failed: test_03)
    scope="…"           = how often: session, package, module, class, function
    autouse=True        = every test gets it without asking

Run:
    uv run pytest tests/lecture_8/before_after/test_02_fixture_style.py -s -v
"""
import pytest

from .journal import log


@pytest.fixture(scope="module", autouse=True)
def before_after_module():
    log("@Before module   module fixture: once for this file")
    yield
    log("@After module    module fixture: this file is done")


class TestCart:
    """The TestNG way: fixtures set fields on the class and on the test object."""

    @pytest.fixture(scope="class", autouse=True)
    @classmethod                     # a class fixture gets the CLASS (cls), not a test object
    def before_after_class(cls):
        log("@BeforeClass     class fixture: once for TestCart")
        cls.products = ["backpack", "bike-light", "onesie"]          # a field for EVERY method
        yield
        log("@AfterClass      class fixture: TestCart is done")

    @pytest.fixture(autouse=True)
    def before_after_method(self, request):
        log(f"@BeforeMethod    before {request.node.name}")
        request.instance.cart = []                                    # a field for THIS method
        yield
        log(f"@AfterMethod     after {request.node.name}")

    def test_products_are_shared(self):
        log("TEST             test_products_are_shared")
        assert len(self.products) == 3

    def test_add_to_cart(self):
        log("TEST             test_add_to_cart")
        self.cart.append(self.products[0])
        assert self.cart == ["backpack"]

    def test_cart_is_new_for_every_method(self):
        log("TEST             test_cart_is_new_for_every_method")
        assert self.cart == []


# ---------------------------------------------------------------- the pytest way
@pytest.fixture
def order():
    """No autouse: only the tests that ASK for `order` get it.

    The fixture GIVES a value to the test: no fields, no self.
    """
    log("@BeforeMethod    'order' fixture: a new order")
    data = {"items": [], "paid": False}
    yield data
    log(f"@AfterMethod     'order' fixture: paid={data['paid']}")


def test_pay_order(order):
    log("TEST             test_pay_order")
    order["items"].append("backpack")
    order["paid"] = True
    assert order["paid"]


def test_without_order():
    """This test does not ask for `order`, so that fixture does not run."""
    log("TEST             test_without_order")
