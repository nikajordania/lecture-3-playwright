"""Lecture 9 · the same API test, written with httpx2.

httpx2 is the maintained fork of httpx (by the Pydantic team): the same
API as httpx, imported as `httpx2`. The code looks almost like requests.
The differences you can see here:

  * a Client with base_url: write "/booking", not the whole address;
  * default headers on the client, sent with every request;
  * a timeout of 5 s by default (we set 10 s: the server can be slow);
  * `with` closes the connections at the end.

Still ONE hardcoded test, no fixtures, no steps — on purpose.

Run:
    uv run pytest tests/lecture_9/httpx_example -v
"""
import httpx2


def test_booking_lifecycle():
    with httpx2.Client(
        base_url="https://restful-booker.herokuapp.com",
        headers={"Accept": "application/json"},  # sent with every request
        timeout=10,
    ) as client:
        # -------------------------------------------- 1. POST /auth → token
        response = client.post("/auth", json={"username": "admin", "password": "password123"})
        assert response.status_code == 200
        token = response.json()["token"]

        # -------------------------------------------- 2. POST /booking → create
        response = client.post(
            "/booking",
            json={
                "firstname": "Jim",
                "lastname": "Brown",
                "totalprice": 111,
                "depositpaid": True,
                "bookingdates": {"checkin": "2026-01-01", "checkout": "2026-01-05"},
                "additionalneeds": "Breakfast",
            },
        )
        assert response.status_code == 200  # restful-booker says 200 (a strict REST API: 201)
        assert response.headers["content-type"].startswith("application/json")  # any case works
        booking_id = response.json()["bookingid"]

        # -------------------------------------------- 3. GET /booking/{id} → path parameter
        response = client.get(f"/booking/{booking_id}")
        assert response.status_code == 200
        booking = response.json()
        assert booking["firstname"] == "Jim"
        assert booking["totalprice"] == 111
        assert isinstance(booking["depositpaid"], bool)

        # -------------------------------------------- 4. GET /booking?firstname=… → query parameters
        response = client.get("/booking", params={"firstname": "Jim", "lastname": "Brown"})
        assert response.status_code == 200
        assert booking_id in [item["bookingid"] for item in response.json()]

        # -------------------------------------------- 5. PUT without a token → refused
        new_booking = {
            "firstname": "Ann",
            "lastname": "Brown",
            "totalprice": 111,
            "depositpaid": True,
            "bookingdates": {"checkin": "2026-01-01", "checkout": "2026-01-05"},
            "additionalneeds": "Breakfast",
        }
        response = client.put(f"/booking/{booking_id}", json=new_booking)
        assert response.status_code == 403  # restful-booker says 403 (many APIs: 401)

        # -------------------------------------------- 6. PUT with the token → replaced
        response = client.put(
            f"/booking/{booking_id}",
            headers={"Cookie": f"token={token}"},  # added to the client's headers
            json=new_booking,
        )
        assert response.status_code == 200
        assert response.json()["firstname"] == "Ann"

        # -------------------------------------------- 7. PATCH → only one field changes
        response = client.patch(
            f"/booking/{booking_id}",
            headers={"Cookie": f"token={token}"},
            json={"totalprice": 200},
        )
        assert response.status_code == 200
        assert response.json()["totalprice"] == 200
        assert response.json()["firstname"] == "Ann"

        # -------------------------------------------- 8. DELETE → gone
        response = client.delete(f"/booking/{booking_id}", headers={"Cookie": f"token={token}"})
        assert response.status_code == 201  # restful-booker says 201 Created (a strict REST API: 204)

        # -------------------------------------------- 9. GET again → 404 proves the delete
        response = client.get(f"/booking/{booking_id}")
        assert response.status_code == 404
