"""Lecture 9 · part 6 · Basic checks of a response: status, headers, body.

Every API test checks something in these three places:
    1. status  — the code from the documentation
    2. headers — at least Content-Type
    3. body    — values, types, required fields

Run:
    uv run pytest tests/lecture_9/request_anatomy/test_06_response_checks.py -v
"""
import re

import pytest
import requests

BOOKER = "https://restful-booker.herokuapp.com"
ECHO = "https://postman-echo.com"
NEW_BOOKING = {
    "firstname": "Check",
    "lastname": "Response",
    "totalprice": 111,
    "depositpaid": True,
    "bookingdates": {"checkin": "2026-01-01", "checkout": "2026-01-05"},
    "additionalneeds": "Breakfast",
}


def test_status_headers_and_body_of_one_booking():
    booking_id = requests.post(f"{BOOKER}/booking", json=NEW_BOOKING, timeout=10).json()["bookingid"]

    response = requests.get(
        f"{BOOKER}/booking/{booking_id}", headers={"Accept": "application/json"}, timeout=10
    )

    # 1. status
    assert response.status_code == 200
    assert response.ok  # True for every code below 400
    assert response.reason == "OK"

    # 2. headers
    assert response.headers["Content-Type"] == "application/json; charset=utf-8"
    assert int(response.headers["Content-Length"]) > 0

    # 3. body: required fields
    booking = response.json()
    required = {"firstname", "lastname", "totalprice", "depositpaid", "bookingdates"}
    assert required <= booking.keys()  # every required key is there

    # 3. body: types
    assert isinstance(booking["firstname"], str)
    assert isinstance(booking["totalprice"], int)
    assert isinstance(booking["depositpaid"], bool)
    assert isinstance(booking["bookingdates"], dict)

    # 3. body: values and formats
    assert booking["firstname"] == "Check"
    assert booking["totalprice"] > 0
    assert re.fullmatch(r"\d{4}-\d{2}-\d{2}", booking["bookingdates"]["checkin"])
    assert booking["bookingdates"]["checkin"] < booking["bookingdates"]["checkout"]

    # time: how long the answer took
    assert response.elapsed.total_seconds() < 5


def test_body_of_a_list():
    response = requests.get(f"{BOOKER}/booking", timeout=10)

    assert response.status_code == 200
    assert response.headers["Content-Type"].startswith("application/json")
    items = response.json()
    assert isinstance(items, list)
    for item in items:  # check EVERY element, not only the first
        assert set(item) == {"bookingid"}
        assert isinstance(item["bookingid"], int)


def test_error_answer_is_checked_too():
    response = requests.get(
        f"{BOOKER}/booking/999999999", headers={"Accept": "application/json"}, timeout=10
    )

    assert response.status_code == 404
    assert not response.ok
    assert response.headers["Content-Type"].startswith("text/plain")  # not JSON!
    assert response.text == "Not Found"


@pytest.mark.parametrize(
    ("code", "ok"),
    [(200, True), (201, True), (400, False), (404, False), (500, False)],
)
def test_ok_is_true_only_below_400(code, ok):
    response = requests.get(f"{ECHO}/status/{code}", timeout=10)

    assert response.status_code == code
    assert response.ok is ok


def test_raise_for_status_turns_an_error_code_into_an_exception():
    response = requests.get(f"{ECHO}/status/404", timeout=10)

    with pytest.raises(requests.HTTPError):
        response.raise_for_status()  # nice in helpers: no silent 404
