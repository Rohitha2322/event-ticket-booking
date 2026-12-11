from datetime import datetime, timedelta, timezone

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app
from app.models import User
from app.security import create_access_token, hash_password


@pytest.fixture
def db_session():
    """A fresh, empty test database for every test."""
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    session = sessionmaker(bind=engine)()
    yield session
    session.close()
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def client(db_session):
    """API client that uses the test database instead of the real one."""
    def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db
    yield TestClient(app)
    app.dependency_overrides.clear()


def _create_user(db_session, email: str, role: str) -> User:
    user = User(
        name="Test User",
        email=email,
        password_hash=hash_password("secret123"),
        role=role,
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


def _auth_headers(user: User) -> dict:
    return {"Authorization": f"Bearer {create_access_token(user.id, user.role)}"}


@pytest.fixture
def admin_headers(db_session):
    return _auth_headers(_create_user(db_session, "admin@example.com", "admin"))


@pytest.fixture
def user_headers(db_session):
    return _auth_headers(_create_user(db_session, "user@example.com", "user"))


def days_from_now(days: int) -> str:
    return (datetime.now(timezone.utc) + timedelta(days=days)).isoformat()


@pytest.fixture
def create_event(client, admin_headers):
    """Creates an event through the API as admin and returns its JSON."""
    def _create(**overrides):
        payload = {
            "event_code": "CONC-001",
            "name": "Rock Night",
            "venue": "Hyderabad Arena",
            "category": "concert",
            "date_time": days_from_now(10),
            "ticket_price": 500.0,
            "seats_available": 100,
        }
        payload.update(overrides)
        response = client.post("/api/events", json=payload, headers=admin_headers)
        assert response.status_code == 201, response.text
        return response.json()

    return _create