# ---------- PUT /api/events/{id} ----------

def test_admin_can_update_event(client, admin_headers, create_event):
    event = create_event()

    response = client.put(
        f"/api/events/{event['id']}",
        json={"name": "Rock Night 2.0", "ticket_price": 750},
        headers=admin_headers,
    )

    assert response.status_code == 200
    body = response.json()
    assert body["name"] == "Rock Night 2.0"
    assert body["ticket_price"] == 750
    assert body["event_code"] == event["event_code"]


def test_update_event_rejects_code_used_by_another_event(client, admin_headers, create_event):
    create_event(event_code="A-1")
    second = create_event(event_code="B-1")

    response = client.put(
        f"/api/events/{second['id']}", json={"event_code": "A-1"}, headers=admin_headers
    )

    assert response.status_code == 409
    assert "A-1" in response.json()["detail"]


def test_update_event_allows_keeping_its_own_code(client, admin_headers, create_event):
    event = create_event(event_code="A-1")

    response = client.put(
        f"/api/events/{event['id']}",
        json={"event_code": "A-1", "name": "Renamed"},
        headers=admin_headers,
    )

    assert response.status_code == 200


def test_regular_user_cannot_update_event(client, user_headers, create_event):
    event = create_event()

    response = client.put(
        f"/api/events/{event['id']}", json={"name": "Hacked"}, headers=user_headers
    )

    assert response.status_code == 403


def test_update_missing_event_returns_404(client, admin_headers):
    response = client.put("/api/events/9999", json={"name": "Ghost"}, headers=admin_headers)

    assert response.status_code == 404


def test_update_event_rejects_negative_seats(client, admin_headers, create_event):
    event = create_event()

    response = client.put(
        f"/api/events/{event['id']}", json={"seats_available": -1}, headers=admin_headers
    )

    assert response.status_code == 422


# ---------- DELETE /api/events/{id} ----------

def test_admin_can_delete_event(client, admin_headers, create_event):
    event = create_event()

    response = client.delete(f"/api/events/{event['id']}", headers=admin_headers)

    assert response.status_code == 204
    remaining = client.get("/api/events", headers=admin_headers).json()
    assert remaining == []


def test_regular_user_cannot_delete_event(client, user_headers, create_event):
    event = create_event()

    response = client.delete(f"/api/events/{event['id']}", headers=user_headers)

    assert response.status_code == 403


def test_delete_missing_event_returns_404(client, admin_headers):
    response = client.delete("/api/events/9999", headers=admin_headers)

    assert response.status_code == 404

    

def test_event_with_bookings_cannot_be_deleted(
    client, admin_headers, user_headers, create_event
):
    event = create_event()
    client.post(
        f"/api/events/{event['id']}/book", json={"tickets": 1}, headers=user_headers
    )

    response = client.delete(f"/api/events/{event['id']}", headers=admin_headers)

    assert response.status_code == 409
    assert "booking" in response.json()["detail"].lower()