def register_user(client, email="rohitha@example.com", password="secret123"):
    client.post(
        "/api/auth/register",
        json={"name": "Rohitha Surisetti", "email": email, "password": password},
    )


def login(client, email="rohitha@example.com", password="secret123"):
    return client.post("/api/auth/login", json={"email": email, "password": password})


def test_login_returns_token_for_valid_credentials(client):
    register_user(client)

    response = login(client)

    assert response.status_code == 200
    body = response.json()
    assert body["token_type"] == "bearer"
    assert body["access_token"]


def test_login_rejects_wrong_password(client):
    register_user(client)

    response = login(client, password="wrong-password")

    assert response.status_code == 401


def test_login_rejects_unknown_email(client):
    response = login(client, email="nobody@example.com")

    assert response.status_code == 401