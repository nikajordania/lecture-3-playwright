"""Fixtures only for tests/lecture_9.

The API tests need no browser. The root conftest.py has an autouse
fixture `block_ads(page)`, and because it asks for `page`, EVERY test
would open a browser window. A fixture with the same name here
replaces it for this folder only (the same trick as in lecture 8).
"""
import pytest


@pytest.fixture(autouse=True)
def block_ads():
    """No page, no browser: API tests talk to the server directly."""
    yield
