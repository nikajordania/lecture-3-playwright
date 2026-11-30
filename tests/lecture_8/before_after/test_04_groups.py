"""TestNG groups → pytest markers. @BeforeGroups → a fixture that only the group uses.

TestNG:  @Test(groups = "smoke")  +  @BeforeGroups("smoke")
pytest:  @pytest.mark.smoke       +  @pytest.mark.usefixtures("smoke_group")

The group fixture has scope="session": it runs ONCE, before the first smoke test.
Its "after" part runs at the end of the run (TestNG: right after the last smoke test).

Run only the group:
    uv run pytest tests/lecture_8/before_after -m smoke -s -v
Run everything except the group:
    uv run pytest tests/lecture_8/before_after -m "not smoke" -s -v

TestNG dependsOnMethods: pytest has no such thing on purpose — every test must
work alone (and in any order, and in parallel with -n 4).
"""
import pytest

from .journal import log


@pytest.fixture(scope="session")
def smoke_group():
    log("@BeforeGroups   'smoke': once, before the first smoke test")
    yield
    log("@AfterGroups    'smoke': at the end of the run")


class TestSmoke:
    # pytestmark on a class = these marks on EVERY method of the class
    pytestmark = [pytest.mark.smoke, pytest.mark.usefixtures("smoke_group")]

    def test_login_page_answers(self):
        log("TEST            smoke: test_login_page_answers")

    def test_products_are_listed(self):
        log("TEST            smoke: test_products_are_listed")


def test_not_in_the_group():
    """No smoke mark: smoke_group does not run for this test."""
    log("TEST            not smoke: test_not_in_the_group")
