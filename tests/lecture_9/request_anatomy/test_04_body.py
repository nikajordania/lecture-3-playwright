"""Lecture 9 · part 4 · Body: the data we send with POST, PUT and PATCH.

    requests             body                     Content-Type it sets
    json={...}           raw JSON                 application/json
    data={...}           x-www-form-urlencoded    application/x-www-form-urlencoded
    files={...}          form-data (files)        multipart/form-data
    data="text"          raw text                 none: set it yourself

postman-echo sends back what it received, so we can SEE the body.

Run:
    uv run pytest tests/lecture_9/request_anatomy/test_04_body.py -v
"""
import pytest
import requests

BOOKER = "https://restful-booker.herokuapp.com"
ECHO = "https://postman-echo.com"
NEW_BOOKING = {
    "firstname": "Body",
    "lastname": "Example",
    "totalprice": 111,
    "depositpaid": True,
    "bookingdates": {"checkin": "2026-01-01", "checkout": "2026-01-05"},
    "additionalneeds": "Breakfast",
}


def test_json_body():
    response = requests.post(f"{ECHO}/post", json={"firstname": "Jim", "totalprice": 111}, timeout=10)

    echo = response.json()
    assert echo["json"] == {"firstname": "Jim", "totalprice": 111}  # the number stays a number
    assert echo["headers"]["content-type"] == "application/json"  # set by json=…


def test_form_urlencoded_body():
    response = requests.post(f"{ECHO}/post", data={"name": "Jim", "city": "Tbilisi"}, timeout=10)

    echo = response.json()
    assert echo["form"] == {"name": "Jim", "city": "Tbilisi"}
    assert echo["headers"]["content-type"] == "application/x-www-form-urlencoded"


def test_form_data_with_a_file():
    response = requests.post(
        f"{ECHO}/post",
        data={"name": "Jim"},
        files={"file": ("guests.csv", b"id,name\n1,Jim\n", "text/csv")},
        timeout=10,
    )

    echo = response.json()
    assert echo["form"] == {"name": "Jim"}
    assert "guests.csv" in echo["files"]
    assert echo["headers"]["content-type"].startswith("multipart/form-data; boundary=")


def test_raw_text_body():
    response = requests.post(
        f"{ECHO}/post",
        data="hello lecture 9",
        headers={"Content-Type": "text/plain"},
        timeout=10,
    )

    assert response.json()["data"] == "hello lecture 9"


def test_server_saves_exactly_the_body_we_sent():
    response = requests.post(f"{BOOKER}/booking", json=NEW_BOOKING, timeout=10)

    assert response.status_code == 200
    assert response.json()["booking"] == NEW_BOOKING  # compare the whole dict at once


def test_optional_field_can_be_left_out():
    body = {key: value for key, value in NEW_BOOKING.items() if key != "additionalneeds"}

    response = requests.post(f"{BOOKER}/booking", json=body, timeout=10)

    assert response.status_code == 200
    assert "additionalneeds" not in response.json()["booking"]


def test_broken_json_is_refused():
    response = requests.post(
        f"{BOOKER}/booking",
        data='{"firstname": "Jim",',  # not valid JSON
        headers={"Content-Type": "application/json"},
        timeout=10,
    )

    assert response.status_code == 400


@pytest.mark.xfail(reason="restful-booker bug: missing fields → 500, should be 400", strict=True)
def test_missing_required_fields_are_refused_with_400():
    response = requests.post(f"{BOOKER}/booking", json={"firstname": "Jim"}, timeout=10)

    assert response.status_code == 400  # it answers 500 Internal Server Error


@pytest.mark.xfail(reason="restful-booker bug: a text price is saved as null", strict=True)
def test_wrong_type_is_refused_with_400():
    response = requests.post(f"{BOOKER}/booking", json={**NEW_BOOKING, "totalprice": "abc"}, timeout=10)

    assert response.status_code == 400  # it answers 200 and saves "totalprice": null
