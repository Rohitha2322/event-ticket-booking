import pytest

from conftest import _auth_headers, _create_user, days_from_now


@pytest.fixture
def other_user_headers(db_session):
    return _auth_headers(_create_user(db_session, "other@example.com", "user"))


def book(client, headers, event_id, tickets=1):
    response = client.post(
        f"/api/events/{event_id}/book", json={"tickets": tickets}, headers=headers
    )
    assert response.status_code == 201, response.text
    return response.json()


def seats_left(client, headers, event_id):
    events = client.get("/api/events", headers=headers).json()
    return next(e["seats_available"] for e in events if e["id"] == event_id)


# ---------- POST /api/events/{id}/add-seats ----------

def test_admin_can_add_seats(client, admin_headers, create_event):
    event = create_event(seats_available=100)

    response = client.post(
        f"/api/events/{event['id']}/add-seats", json={"seats": 50}, headers=admin_headers
    )

    assert response.status_code == 200
    assert response.json()["seats_available"] == 150


def test_regular_user_cannot_add_seats(client, user_headers, create_event):
    event = create_event()

    response = client.post(
        f"/api/events/{event['id']}/add-seats", json={"seats": 50}, headers=user_headers
    )

    assert response.status_code == 403


@pytest.mark.parametrize("seats", [0, -5, 2.5, "ten"])
def test_add_seats_rejects_invalid_numbers(client, admin_headers, create_event, seats):
    event = create_event()

    response = client.post(
        f"/api/events/{event['id']}/add-seats", json={"seats": seats}, headers=admin_headers
    )

    assert response.status_code == 422


def test_add_seats_to_missing_event_returns_404(client, admin_headers):
    response = client.post("/api/events/9999/add-seats", json={"seats": 5}, headers=admin_headers)

    assert response.status_code == 404


# ---------- GET /api/bookings/me ----------

def test_my_bookings_requires_login(client):
    assert client.get("/api/bookings/me").status_code == 401


def test_my_bookings_shows_only_my_bookings_with_event_details(
    client, user_headers, other_user_headers, create_event
):
    event = create_event(name="Rock Night")
    book(client, user_headers, event["id"], 2)
    book(client, other_user_headers, event["id"], 1)

    response = client.get("/api/bookings/me", headers=user_headers)

    assert response.status_code == 200
    bookings = response.json()
    assert len(bookings) == 1
    assert bookings[0]["tickets"] == 2
    assert bookings[0]["event"]["name"] == "Rock Night"


# ---------- POST /api/bookings/{id}/cancel ----------

def test_user_can_cancel_own_booking_and_seats_return(client, user_headers, create_event):
    event = create_event(seats_available=10)
    booking = book(client, user_headers, event["id"], 3)

    response = client.post(f"/api/bookings/{booking['id']}/cancel", headers=user_headers)

    assert response.status_code == 200
    assert response.json()["status"] == "cancelled"
    assert seats_left(client, user_headers, event["id"]) == 10


def test_user_cannot_cancel_someone_elses_booking(
    client, user_headers, other_user_headers, create_event
):
    event = create_event(seats_available=10)
    booking = book(client, user_headers, event["id"], 3)

    response = client.post(
        f"/api/bookings/{booking['id']}/cancel", headers=other_user_headers
    )

    assert response.status_code == 403
    assert seats_left(client, user_headers, event["id"]) == 7


def test_booking_cannot_be_cancelled_twice(client, user_headers, create_event):
    event = create_event(seats_available=10)
    booking = book(client, user_headers, event["id"], 3)
    client.post(f"/api/bookings/{booking['id']}/cancel", headers=user_headers)

    response = client.post(f"/api/bookings/{booking['id']}/cancel", headers=user_headers)

    assert response.status_code == 400
    assert seats_left(client, user_headers, event["id"]) == 10


def test_cannot_cancel_after_event_started(client, user_headers, admin_headers, create_event):
    event = create_event()
    booking = book(client, user_headers, event["id"], 1)
    client.put(
        f"/api/events/{event['id']}",
        json={"date_time": days_from_now(-1)},
        headers=admin_headers,
    )

    response = client.post(f"/api/bookings/{booking['id']}/cancel", headers=user_headers)

    assert response.status_code == 400


def test_cancel_missing_booking_returns_404(client, user_headers):
    response = client.post("/api/bookings/9999/cancel", headers=user_headers)

    assert response.status_code == 404