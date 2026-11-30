"""Lecture 9 · part 4 · Path parameters: they choose ONE resource.

    docs:     GET /booking/{id}
    request:  GET /booking/7

A path parameter is part of the address: required, one value, order matters.

Run:
    uv run pytest tests/lecture_9/request_anatomy/test_02_path_parameters.py -v
"""
import pytest
import requests

BOOKER = "https://restful-booker.herokuapp.com"
ECHO = "https://postman-echo.com"


def test_path_parameter_selects_our_booking():
    """Create a booking, then read it back by its id in the path."""
    created = requests.post(
        f"{BOOKER}/booking",
        json={
            "firstname": "Path",
            "lastname": "Parameter",
            "totalprice": 42,
            "depositpaid": False,
            "bookingdates": {"checkin": "2026-02-01", "checkout": "2026-02-03"},
        },
        timeout=10,
    ).json()
    booking_id = created["bookingid"]

    response = requests.get(
        f"{BOOKER}/booking/{booking_id}",  # ← the path parameter
        headers={"Accept": "application/json"},
        timeout=10,
    )

    assert response.status_code == 200
    assert response.json()["firstname"] == "Path"
    assert response.json()["totalprice"] == 42


@pytest.mark.parametrize("booking_id", ["999999999", "0", "-1", "abc"])
def test_id_that_does_not_exist(booking_id):
    """Lecture 7 in action: a huge number, zero, a negative number, the wrong type."""
    response = requests.get(
        f"{BOOKER}/booking/{booking_id}", headers={"Accept": "application/json"}, timeout=10
    )

    assert response.status_code == 404
    assert response.text == "Not Found"


def test_no_id_is_another_endpoint():
    """Without the id the path names the collection: we get the list, not one booking."""
    response = requests.get(f"{BOOKER}/booking/", timeout=10)

    assert response.status_code == 200
    assert isinstance(response.json(), list)


@pytest.mark.parametrize("code", [200, 201, 404, 500])
def test_echo_answers_with_the_status_from_the_path(code):
    """postman-echo: GET /status/{code} answers with that code. Handy for practice."""
    response = requests.get(f"{ECHO}/status/{code}", timeout=10)

    assert response.status_code == code
    assert response.json() == {"status": code}
