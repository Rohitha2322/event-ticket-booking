from app.models import User


def register(client, **overrides):
    payload = {
        "name": "Rohitha Surisetti",
        "email": "rohitha@example.com",
        "password": "secret123",
    }
    payload.update(overrides)
    return client.post("/api/auth/register", json=payload)


def test_register_creates_user_and_returns_201(client):
    response = register(client)

    assert response.status_code == 201
    body = response.json()
    assert body["email"] == "rohitha@example.com"
    assert body["role"] == "user"
    assert "password" not in body
    assert "password_hash" not in body


def test_register_stores_hashed_password_not_plain_text(client, db_session):
    register(client)

    user = db_session.query(User).filter_by(email="rohitha@example.com").one()
    assert user.password_hash != "secret123"


def test_register_rejects_duplicate_email(client):
    register(client)

    response = register(client)

    assert response.status_code == 409


def test_register_rejects_invalid_email(client):
    response = register(client, email="not-an-email")

    assert response.status_code == 422


def test_register_rejects_short_password(client):
    response = register(client, password="123")

    assert response.status_code == 422