"""Lecture 9 · part 3 · RESTful API: resources, collections, methods.

REST in one sentence: things are RESOURCES with an address (URL),
and the HTTP METHOD says what to do with them.

    /booking        a COLLECTION: all bookings
    /booking/7      one RESOURCE: booking 7
    GET read · POST create · PUT replace · PATCH change · DELETE remove

Run:
    uv run pytest tests/lecture_9/request_anatomy/test_01_restful_api.py -v
"""
import requests

BOOKER = "https://restful-booker.herokuapp.com"
ADMIN = ("admin", "password123")  # training login from the restful-booker docs
NEW_BOOKING = {
    "firstname": "Jim",
    "lastname": "Brown",
    "totalprice": 111,
    "depositpaid": True,
    "bookingdates": {"checkin": "2026-01-01", "checkout": "2026-01-05"},
    "additionalneeds": "Breakfast",
}


def test_collection_is_a_list_of_ids():
    """GET on a collection → a list. Here: only the ids, not whole bookings."""
    response = requests.get(f"{BOOKER}/booking", timeout=10)

    assert response.status_code == 200
    bookings = response.json()
    assert isinstance(bookings, list)
    assert len(bookings) > 0
    assert isinstance(bookings[0]["bookingid"], int)


def test_one_resource_from_the_collection():
    """Take an id from the collection, then read that ONE resource by its own URL."""
    first_id = requests.get(f"{BOOKER}/booking", timeout=10).json()[0]["bookingid"]

    response = requests.get(
        f"{BOOKER}/booking/{first_id}",
        headers={"Accept": "application/json"},
        timeout=10,
    )

    assert response.status_code == 200
    booking = response.json()
    assert isinstance(booking, dict)  # one resource = one object
    assert "firstname" in booking
    assert "bookingdates" in booking


def test_crud_create_read_update_delete():
    """CRUD = POST, GET, PUT/PATCH, DELETE on the same resource."""
    # C — POST on the COLLECTION creates a new resource
    response = requests.post(f"{BOOKER}/booking", json=NEW_BOOKING, timeout=10)
    assert response.status_code == 200  # restful-booker: 200 (a strict REST API: 201)
    booking_id = response.json()["bookingid"]

    # R — GET on the RESOURCE reads it
    response = requests.get(
        f"{BOOKER}/booking/{booking_id}", headers={"Accept": "application/json"}, timeout=10
    )
    assert response.status_code == 200
    assert response.json()["firstname"] == "Jim"

    # U — PATCH on the RESOURCE changes it (auth=… sends a Basic Authorization header)
    response = requests.patch(
        f"{BOOKER}/booking/{booking_id}",
        json={"firstname": "Ann"},
        headers={"Accept": "application/json"},
        auth=ADMIN,
        timeout=10,
    )
    assert response.status_code == 200
    assert response.json()["firstname"] == "Ann"

    # D — DELETE on the RESOURCE removes it
    response = requests.delete(f"{BOOKER}/booking/{booking_id}", auth=ADMIN, timeout=10)
    assert response.status_code == 201  # restful-booker: 201 Created (a strict REST API: 204)

    # … and only a second GET proves it is gone
    response = requests.get(f"{BOOKER}/booking/{booking_id}", timeout=10)
    assert response.status_code == 404


def test_same_path_different_methods():
    """The path names the resource, the method says what to do: GET and DELETE on one URL."""
    booking_id = requests.post(f"{BOOKER}/booking", json=NEW_BOOKING, timeout=10).json()["bookingid"]
    url = f"{BOOKER}/booking/{booking_id}"

    assert requests.get(url, timeout=10).status_code == 200
    assert requests.delete(url, auth=ADMIN, timeout=10).status_code == 201
    assert requests.get(url, timeout=10).status_code == 404
    # DELETE twice: the state is the same (idempotent), only the answer differs
    assert requests.delete(url, auth=ADMIN, timeout=10).status_code == 405  # restful-booker; usually 404


def test_stateless_every_request_brings_its_own_token():
    """REST is stateless: the server does not remember that we logged in."""
    token = requests.post(
        f"{BOOKER}/auth", json={"username": "admin", "password": "password123"}, timeout=10
    ).json()["token"]
    booking_id = requests.post(f"{BOOKER}/booking", json=NEW_BOOKING, timeout=10).json()["bookingid"]

    with_token = requests.patch(
        f"{BOOKER}/booking/{booking_id}",
        json={"totalprice": 200},
        headers={"Accept": "application/json", "Cookie": f"token={token}"},
        timeout=10,
    )
    without_token = requests.patch(
        f"{BOOKER}/booking/{booking_id}",
        json={"totalprice": 300},
        headers={"Accept": "application/json"},
        timeout=10,
    )

    assert with_token.status_code == 200
    assert without_token.status_code == 403  # the login from the request above does not count


def test_method_the_endpoint_does_not_have():
    """DELETE on the whole collection is not an endpoint of this API."""
    response = requests.delete(f"{BOOKER}/booking", auth=ADMIN, timeout=10)

    assert response.status_code == 404  # restful-booker; many APIs answer 405 Method Not Allowed
