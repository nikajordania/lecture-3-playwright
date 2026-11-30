"""Lecture 9 · the first API test, written with the requests library.

Everything is hardcoded in ONE test on purpose: the URLs, the data,
the login and every check. No fixtures, no client class, no Allure steps.
It shows the raw idea: send a request, read the status, headers and body.
Lecture 10 turns this into clean, reusable tests.

The API: https://restful-booker.herokuapp.com (docs: /apidoc/index.html)

Run:
    uv run pytest tests/lecture_9/requests_example -v
"""
import requests


def test_booking_lifecycle():
    # ------------------------------------------------ 1. POST /auth → token
    # json=... turns the dict into a JSON body and sets Content-Type for us.
    response = requests.post(
        "https://restful-booker.herokuapp.com/auth",
        json={"username": "admin", "password": "password123"},
        timeout=10,  # requests has NO default timeout: always pass one
    )
    assert response.status_code == 200
    token = response.json()["token"]
    assert len(token) > 0

    # ------------------------------------------------ 2. POST /booking → create
    response = requests.post(
        "https://restful-booker.herokuapp.com/booking",
        headers={"Accept": "application/json"},  # what we want back
        json={
            "firstname": "Jim",
            "lastname": "Brown",
            "totalprice": 111,
            "depositpaid": True,
            "bookingdates": {"checkin": "2026-01-01", "checkout": "2026-01-05"},
            "additionalneeds": "Breakfast",
        },
        timeout=10,
    )
    assert response.status_code == 200  # restful-booker says 200 (a strict REST API: 201)
    assert response.headers["Content-Type"].startswith("application/json")
    booking_id = response.json()["bookingid"]
    assert response.json()["booking"]["firstname"] == "Jim"

    # ------------------------------------------------ 3. GET /booking/{id} → path parameter
    response = requests.get(
        f"https://restful-booker.herokuapp.com/booking/{booking_id}",
        headers={"Accept": "application/json"},
        timeout=10,
    )
    assert response.status_code == 200
    booking = response.json()
    assert booking["lastname"] == "Brown"
    assert booking["totalprice"] == 111
    assert isinstance(booking["depositpaid"], bool)  # check the type, not only the value
    assert booking["bookingdates"]["checkin"] == "2026-01-01"

    # ------------------------------------------------ 4. GET /booking?firstname=… → query parameters
    # params=... builds ?firstname=Jim&lastname=Brown and encodes it for us.
    response = requests.get(
        "https://restful-booker.herokuapp.com/booking",
        params={"firstname": "Jim", "lastname": "Brown"},
        timeout=10,
    )
    assert response.status_code == 200
    found_ids = [item["bookingid"] for item in response.json()]
    assert booking_id in found_ids

    # ------------------------------------------------ 5. PUT without a token → refused
    new_booking = {
        "firstname": "Ann",
        "lastname": "Brown",
        "totalprice": 111,
        "depositpaid": True,
        "bookingdates": {"checkin": "2026-01-01", "checkout": "2026-01-05"},
        "additionalneeds": "Breakfast",
    }
    response = requests.put(
        f"https://restful-booker.herokuapp.com/booking/{booking_id}",
        json=new_booking,
        timeout=10,
    )
    assert response.status_code == 403  # restful-booker says 403 (many APIs: 401)

    # ------------------------------------------------ 6. PUT with the token → replaced
    response = requests.put(
        f"https://restful-booker.herokuapp.com/booking/{booking_id}",
        headers={"Accept": "application/json", "Cookie": f"token={token}"},
        json=new_booking,
        timeout=10,
    )
    assert response.status_code == 200
    assert response.json()["firstname"] == "Ann"

    # ------------------------------------------------ 7. PATCH → only one field changes
    response = requests.patch(
        f"https://restful-booker.herokuapp.com/booking/{booking_id}",
        headers={"Accept": "application/json", "Cookie": f"token={token}"},
        json={"totalprice": 200},
        timeout=10,
    )
    assert response.status_code == 200
    assert response.json()["totalprice"] == 200
    assert response.json()["firstname"] == "Ann"  # the rest is kept

    # ------------------------------------------------ 8. DELETE → gone
    response = requests.delete(
        f"https://restful-booker.herokuapp.com/booking/{booking_id}",
        headers={"Cookie": f"token={token}"},
        timeout=10,
    )
    assert response.status_code == 201  # restful-booker says 201 Created (a strict REST API: 204)

    # ------------------------------------------------ 9. GET again → 404 proves the delete
    response = requests.get(
        f"https://restful-booker.herokuapp.com/booking/{booking_id}",
        headers={"Accept": "application/json"},
        timeout=10,
    )
    assert response.status_code == 404
