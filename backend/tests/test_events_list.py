from conftest import days_from_now


def names(response):
    return [event["name"] for event in response.json()]


# ---------- GET /api/events ----------

def test_list_events_requires_login(client):
    response = client.get("/api/events")

    assert response.status_code == 401


def test_list_events_returns_only_upcoming_events(client, user_headers, create_event):
    create_event(event_code="FUT-1", name="Future Show", date_time=days_from_now(5))
    create_event(event_code="PAST-1", name="Old Show", date_time=days_from_now(-5))

    response = client.get("/api/events", headers=user_headers)

    assert response.status_code == 200
    assert names(response) == ["Future Show"]


def test_list_events_sorted_by_soonest_first(client, user_headers, create_event):
    create_event(event_code="LATER", name="Later Show", date_time=days_from_now(30))
    create_event(event_code="SOON", name="Soon Show", date_time=days_from_now(2))

    response = client.get("/api/events", headers=user_headers)

    assert names(response) == ["Soon Show", "Later Show"]


# ---------- GET /api/events/search ----------

def seed_events(create_event):
    create_event(event_code="E1", name="Rock Night", venue="Hyderabad Arena",
                 category="concert", ticket_price=500, date_time=days_from_now(3))
    create_event(event_code="E2", name="Tech Summit", venue="Bangalore Convention Centre",
                 category="conference", ticket_price=2000, date_time=days_from_now(10))
    create_event(event_code="E3", name="Cricket Final", venue="Hyderabad Stadium",
                 category="sports", ticket_price=1000, date_time=days_from_now(20))


def search(client, headers, **params):
    return client.get("/api/events/search", params=params, headers=headers)


def test_search_requires_login(client):
    response = client.get("/api/events/search", params={"name": "rock"})

    assert response.status_code == 401


def test_search_by_name_is_case_insensitive_and_partial(client, user_headers, create_event):
    seed_events(create_event)

    response = search(client, user_headers, name="rock")

    assert response.status_code == 200
    assert names(response) == ["Rock Night"]


def test_search_by_venue(client, user_headers, create_event):
    seed_events(create_event)

    response = search(client, user_headers, venue="hyderabad")

    assert names(response) == ["Rock Night", "Cricket Final"]


def test_search_by_category(client, user_headers, create_event):
    seed_events(create_event)

    response = search(client, user_headers, category="conference")

    assert names(response) == ["Tech Summit"]


def test_search_by_date_range(client, user_headers, create_event):
    seed_events(create_event)

    response = search(client, user_headers,
                      date_from=days_from_now(5), date_to=days_from_now(15))

    assert names(response) == ["Tech Summit"]


def test_search_by_price_range(client, user_headers, create_event):
    seed_events(create_event)

    response = search(client, user_headers, min_price=800, max_price=1500)

    assert names(response) == ["Cricket Final"]


def test_search_combines_filters(client, user_headers, create_event):
    seed_events(create_event)

    response = search(client, user_headers, venue="hyderabad", max_price=600)

    assert names(response) == ["Rock Night"]


def test_search_rejects_unknown_category(client, user_headers):
    response = search(client, user_headers, category="cooking")

    assert response.status_code == 422