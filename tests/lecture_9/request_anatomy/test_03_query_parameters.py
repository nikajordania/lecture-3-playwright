"""Lecture 9 · part 4 · Query parameters: filter, sort, search, page.

    GET /booking?firstname=Jim&lastname=Brown
                ↑ starts the query   ↑ & joins the pairs

With requests, pass a dict to params=… : it builds and ENCODES the query for you.

Run:
    uv run pytest tests/lecture_9/request_anatomy/test_03_query_parameters.py -v
"""
import requests

BOOKER = "https://restful-booker.herokuapp.com"
ECHO = "https://postman-echo.com"


def test_params_dict_becomes_the_query_string():
    response = requests.get(f"{ECHO}/get", params={"id": 123, "type": "VIP"}, timeout=10)

    assert response.status_code == 200
    assert response.url == f"{ECHO}/get?id=123&type=VIP"  # requests built the URL
    args = response.json()["args"]
    assert args == {"id": "123", "type": "VIP"}  # query values always arrive as text


def test_spaces_and_georgian_letters_are_encoded():
    response = requests.get(
        f"{ECHO}/get", params={"name": "Jim Brown", "city": "თბილისი"}, timeout=10
    )

    assert "Jim+Brown" in response.url  # a space is encoded as + (or %20)
    assert "%E1%83%97" in response.url  # თ in UTF-8 bytes
    assert response.json()["args"] == {"name": "Jim Brown", "city": "თბილისი"}


def test_same_key_twice_is_a_list():
    response = requests.get(f"{ECHO}/get", params={"tag": ["api", "rest"]}, timeout=10)

    assert response.url.endswith("?tag=api&tag=rest")
    assert response.json()["args"]["tag"] == ["api", "rest"]


def test_filter_bookings_by_name():
    booking_id = requests.post(
        f"{BOOKER}/booking",
        json={
            "firstname": "Query",
            "lastname": "Lecture9",
            "totalprice": 150,
            "depositpaid": True,
            "bookingdates": {"checkin": "2030-05-01", "checkout": "2030-05-03"},
        },
        timeout=10,
    ).json()["bookingid"]

    response = requests.get(
        f"{BOOKER}/booking", params={"firstname": "Query", "lastname": "Lecture9"}, timeout=10
    )

    assert response.status_code == 200
    found = [item["bookingid"] for item in response.json()]
    assert booking_id in found


def test_filter_bookings_by_checkin_date():
    """checkin=… returns bookings that start on that day or later."""
    booking_id = requests.post(
        f"{BOOKER}/booking",
        json={
            "firstname": "Query",
            "lastname": "Dates",
            "totalprice": 150,
            "depositpaid": True,
            "bookingdates": {"checkin": "2030-05-01", "checkout": "2030-05-03"},
        },
        timeout=10,
    ).json()["bookingid"]

    earlier = requests.get(f"{BOOKER}/booking", params={"checkin": "2030-04-01"}, timeout=10)
    later = requests.get(f"{BOOKER}/booking", params={"checkin": "2030-06-01"}, timeout=10)

    assert booking_id in [item["bookingid"] for item in earlier.json()]
    assert booking_id not in [item["bookingid"] for item in later.json()]


def test_nothing_found_is_200_with_an_empty_list():
    """An empty search is a successful answer: not 404."""
    response = requests.get(f"{BOOKER}/booking", params={"lastname": "NoSuchName12345"}, timeout=10)

    assert response.status_code == 200
    assert response.json() == []


def test_unknown_parameter_is_ignored():
    """restful-booker ignores a parameter it does not know (another API may answer 400)."""
    response = requests.get(f"{BOOKER}/booking", params={"colour": "red"}, timeout=10)

    assert response.status_code == 200
    assert len(response.json()) > 0
