"""Part 01 · Fixtures in depth: scope, yield, built-in fixtures.

Run with -s to see when each fixture starts and ends:
    uv run pytest tests/lecture_8/test_02_fixtures.py -v -s

The fixtures run_id (session), shop_data (module) and cart (function)
are in tests/lecture_8/conftest.py — no import needed.
"""
import os


def test_first_cart(run_id, shop_data, cart):
    cart.append("Sauce Labs Backpack")
    assert run_id == "run-2026-11"
    assert shop_data["user"] == "standard_user"
    assert cart == ["Sauce Labs Backpack"]


def test_second_cart_is_empty(run_id, shop_data, cart):
    """`cart` is function-scoped: this test gets a NEW, empty list.

    run_id and shop_data are NOT made again (see the prints with -s).
    """
    assert cart == []


# ---------------------------------------------------------------- built-in fixtures
def test_tmp_path(tmp_path):
    """tmp_path: a new empty folder for every test. pytest cleans old ones."""
    report = tmp_path / "order.txt"
    report.write_text("Order #1: 2 items", encoding="utf-8")
    assert report.read_text(encoding="utf-8").endswith("2 items")


def test_monkeypatch(monkeypatch):
    """monkeypatch: change something only for this test; it is undone after."""
    monkeypatch.setenv("BASE_URL", "https://staging.example.com")
    assert os.environ["BASE_URL"] == "https://staging.example.com"


def test_request(request):
    """request: information about the running test itself."""
    assert request.node.name == "test_request"
    assert "lecture_8" in str(request.path)


def test_capsys(capsys):
    """capsys: catch what the code prints."""
    print("Thank you for your order!")
    assert capsys.readouterr().out == "Thank you for your order!\n"
