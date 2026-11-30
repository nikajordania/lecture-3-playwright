"""A tiny helper for the before/after examples.

log() prints a line (run pytest with -s to see it) and remembers it in EVENTS.
REPORTS is the key under which conftest.py keeps the result of every test,
so an "after" fixture can ask: did the test pass? (TestNG: ITestResult)
"""
import pytest

EVENTS: list[str] = []
REPORTS = pytest.StashKey[dict]()


def log(text: str) -> None:
    EVENTS.append(text)
    print(f"\n    {text}", end=" ")
