import pytest

from app.models import Booking
from conftest import days_from_now


def book(client, headers, event_id, tickets):
    return client.post(
        f"/api/events/{event_id}/book", json={"tickets": tickets}, headers=headers
    )


def seats_left(client, headers, event_id):
    events = client.get("/api/events", headers=headers).json()
    return next(e["seats_available"] for e in events if e["id"] == event_id)


def test_user_can_book_tickets(client, user_headers, create_event):
    event = create_event(ticket_price=500, seats_available=100)

    response = book(client, user_headers, event["id"], 2)

    assert response.status_code == 201
    body = response.json()
    assert body["event_id"] == event["id"]
    assert body["tickets"] == 2
    assert body["total_price"] == 1000
    assert body["status"] == "confirmed"
    assert body["booked_at"]
    assert seats_left(client, user_headers, event["id"]) == 98


def test_booking_requires_login(client, create_event):
    event = create_event()

    response = client.post(f"/api/events/{event['id']}/book", json={"tickets": 1})

    assert response.status_code == 401


@pytest.mark.parametrize("tickets", [0, -1, 2.5, "two"])
def test_booking_rejects_invalid_ticket_count_and_keeps_seats(
    client, user_headers, create_event, tickets
):
    event = create_event(seats_available=10)

    response = book(client, user_headers, event["id"], tickets)

    assert response.status_code == 422
    assert seats_left(client, user_headers, event["id"]) == 10


def test_booking_rejects_more_tickets_than_available_and_keeps_seats(
    client, user_headers, create_event
):
    event = create_event(seats_available=3)

    response = book(client, user_headers, event["id"], 4)

    assert response.status_code == 400
    assert "seats" in response.json()["detail"].lower()
    assert seats_left(client, user_headers, event["id"]) == 3


def test_booking_all_remaining_seats_is_allowed(client, user_headers, create_event):
    event = create_event(seats_available=3)

    response = book(client, user_headers, event["id"], 3)

    assert response.status_code == 201
    assert seats_left(client, user_headers, event["id"]) == 0


def test_cannot_book_an_event_that_already_started(client, user_headers, create_event):
    event = create_event(date_time=days_from_now(-1))

    response = book(client, user_headers, event["id"], 1)

    assert response.status_code == 400


def test_booking_missing_event_returns_404(client, user_headers):
    response = book(client, user_headers, 9999, 1)

    assert response.status_code == 404


def test_booking_keeps_price_at_time_of_booking(
    client, user_headers, admin_headers, create_event, db_session
):
    event = create_event(ticket_price=500)
    booking = book(client, user_headers, event["id"], 2).json()

    client.put(
        f"/api/events/{event['id']}", json={"ticket_price": 900}, headers=admin_headers
    )

    stored = db_session.get(Booking, booking["id"])
    assert stored.total_price == 1000
    