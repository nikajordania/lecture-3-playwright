"""Lecture 9 · part 4 · Headers: notes on the envelope.

Request headers: Content-Type (what I send), Accept (what I want back),
Authorization (who I am), Cookie, User-Agent, your own X-… headers.
Response headers: Content-Type, Set-Cookie, Location, Cache-Control …
Header names ignore case: content-type = Content-Type.

Run:
    uv run pytest tests/lecture_9/request_anatomy/test_05_headers.py -v
"""
import pytest
import requests

BOOKER = "https://restful-booker.herokuapp.com"
ECHO = "https://postman-echo.com"
NEW_BOOKING = {
    "firstname": "Header",
    "lastname": "Example",
    "totalprice": 111,
    "depositpaid": True,
    "bookingdates": {"checkin": "2026-01-01", "checkout": "2026-01-05"},
}


def test_requests_sends_some_headers_by_itself():
    response = requests.get(f"{ECHO}/headers", timeout=10)

    sent = response.json()["headers"]
    assert sent["user-agent"].startswith("python-requests/")
    assert sent["accept"] == "*/*"  # "anything is fine"


def test_our_own_header_arrives():
    response = requests.get(f"{ECHO}/headers", headers={"X-Course": "lecture-9"}, timeout=10)

    assert response.json()["headers"]["x-course"] == "lecture-9"  # names arrive in lower case


def test_response_header_names_ignore_case():
    response = requests.get(f"{ECHO}/get", timeout=10)

    assert response.headers["Content-Type"] == response.headers["content-type"]
    assert response.headers["Content-Type"].startswith("application/json")


def test_server_sets_response_headers():
    """postman-echo puts the query params into response headers."""
    response = requests.get(f"{ECHO}/response-headers", params={"X-Lecture": "nine"}, timeout=10)

    assert response.headers["X-Lecture"] == "nine"


def test_accept_json_or_xml():
    """The same resource in two formats: Accept decides."""
    booking_id = requests.post(f"{BOOKER}/booking", json=NEW_BOOKING, timeout=10).json()["bookingid"]

    as_json = requests.get(
        f"{BOOKER}/booking/{booking_id}", headers={"Accept": "application/json"}, timeout=10
    )
    as_xml = requests.get(
        f"{BOOKER}/booking/{booking_id}", headers={"Accept": "application/xml"}, timeout=10
    )

    assert as_json.headers["Content-Type"].startswith("application/json")
    assert as_json.json()["firstname"] == "Header"
    assert as_xml.text.startswith("<?xml")
    assert "<firstname>Header</firstname>" in as_xml.text
    # restful-booker labels the XML as text/html: a small bug worth a report


def test_accept_a_format_it_cannot_give():
    booking_id = requests.post(f"{BOOKER}/booking", json=NEW_BOOKING, timeout=10).json()["bookingid"]

    response = requests.get(
        f"{BOOKER}/booking/{booking_id}", headers={"Accept": "text/plain"}, timeout=10
    )

    assert response.status_code == 418  # "I'm a Teapot": a joke code; the usual one is 406
    assert response.text == "I'm a Teapot"


@pytest.mark.xfail(reason="restful-booker bug: wrong Content-Type → 500, should be 415", strict=True)
def test_wrong_content_type_is_refused_with_415():
    response = requests.post(
        f"{BOOKER}/booking",
        data='{"firstname": "Jim"}',
        headers={"Content-Type": "text/plain"},
        timeout=10,
    )

    assert response.status_code == 415  # it answers 500 Internal Server Error


def test_basic_auth_is_a_header():
    """auth=(user, password) builds 'Authorization: Basic base64(user:password)'."""
    good = requests.get(f"{ECHO}/basic-auth", auth=("postman", "password"), timeout=10)
    bad = requests.get(f"{ECHO}/basic-auth", auth=("postman", "wrong"), timeout=10)

    assert good.request.headers["Authorization"] == "Basic cG9zdG1hbjpwYXNzd29yZA=="
    assert good.status_code == 200
    assert good.json() == {"authenticated": True}
    assert bad.status_code == 401


def test_token_in_a_cookie_header():
    """restful-booker wants the token as 'Cookie: token=…' for PUT, PATCH and DELETE."""
    token = requests.post(
        f"{BOOKER}/auth", json={"username": "admin", "password": "password123"}, timeout=10
    ).json()["token"]
    booking_id = requests.post(f"{BOOKER}/booking", json=NEW_BOOKING, timeout=10).json()["bookingid"]

    response = requests.delete(
        f"{BOOKER}/booking/{booking_id}", headers={"Cookie": f"token={token}"}, timeout=10
    )

    assert response.status_code == 201
