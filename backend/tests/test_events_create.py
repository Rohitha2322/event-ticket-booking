from datetime import datetime, timedelta, timezone


def event_payload(**overrides):
    payload = {
        "event_code": "CONC-001",
        "name": "Rock Night",
        "venue": "Hyderabad Arena",
        "category": "concert",
        "date_time": (datetime.now(timezone.utc) + timedelta(days=10)).isoformat(),
        "ticket_price": 500.0,
        "seats_available": 100,
    }
    payload.update(overrides)
    return payload


def test_admin_can_create_event(client, admin_headers):
    response = client.post("/api/events", json=event_payload(), headers=admin_headers)

    assert response.status_code == 201
    body = response.json()
    assert body["id"]
    assert body["event_code"] == "CONC-001"
    assert body["name"] == "Rock Night"
    assert body["category"] == "concert"
    assert body["ticket_price"] == 500.0
    assert body["seats_available"] == 100


def test_create_event_requires_login(client):
    response = client.post("/api/events", json=event_payload())

    assert response.status_code == 401


def test_regular_user_cannot_create_event(client, user_headers):
    response = client.post("/api/events", json=event_payload(), headers=user_headers)

    assert response.status_code == 403


def test_create_event_rejects_duplicate_event_code(client, admin_headers):
    client.post("/api/events", json=event_payload(), headers=admin_headers)

    response = client.post(
        "/api/events", json=event_payload(name="Another Show"), headers=admin_headers
    )

    assert response.status_code == 409
    assert "CONC-001" in response.json()["detail"]


def test_create_event_rejects_unknown_category(client, admin_headers):
    response = client.post(
        "/api/events", json=event_payload(category="cooking"), headers=admin_headers
    )

    assert response.status_code == 422


def test_create_event_rejects_negative_price(client, admin_headers):
    response = client.post(
        "/api/events", json=event_payload(ticket_price=-10), headers=admin_headers
    )

    assert response.status_code == 422


def test_create_event_rejects_negative_seats(client, admin_headers):
    response = client.post(
        "/api/events", json=event_payload(seats_available=-5), headers=admin_headers
    )

    assert response.status_code == 422