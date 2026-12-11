"""
Creates an admin account and a few sample events for local development.

Run from the backend folder:  python seed.py
Admin login can be changed with the ADMIN_EMAIL and ADMIN_PASSWORD env variables.
"""
import os
from datetime import datetime, timedelta, timezone

from sqlalchemy import select

from app import models  # noqa: F401  (registers tables with Base)
from app.database import Base, SessionLocal, engine
from app.models import Event, User
from app.security import hash_password

ADMIN_EMAIL = os.getenv("ADMIN_EMAIL", "admin@example.com")
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "admin123")

SAMPLE_EVENTS = [
    {"event_code": "CONC-001", "name": "Indie Rock Night", "venue": "Hyderabad Arena",
     "category": "concert", "days": 7, "ticket_price": 1499, "seats_available": 200},
    {"event_code": "CONF-001", "name": "Tech Leaders Summit", "venue": "Bangalore Convention Centre",
     "category": "conference", "days": 14, "ticket_price": 2999, "seats_available": 500},
    {"event_code": "SPRT-001", "name": "T20 League Final", "venue": "Hyderabad Stadium",
     "category": "sports", "days": 21, "ticket_price": 999, "seats_available": 1000},
    {"event_code": "THTR-001", "name": "Romeo and Juliet", "venue": "Ravindra Bharathi",
     "category": "theatre", "days": 10, "ticket_price": 599, "seats_available": 120},
    {"event_code": "CONC-002", "name": "Carnatic Evening", "venue": "Shilpakala Vedika",
     "category": "concert", "days": 3, "ticket_price": 399, "seats_available": 0},
]


def event_date(days_from_now: int) -> datetime:
    today_6pm = datetime.now(timezone.utc).replace(
        tzinfo=None, hour=13, minute=0, second=0, microsecond=0
    )  # 13:00 UTC = 6:30 PM IST
    return today_6pm + timedelta(days=days_from_now)


def main() -> None:
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as db:
        if db.scalar(select(User).where(User.email == ADMIN_EMAIL)) is None:
            db.add(User(
                name="Admin",
                email=ADMIN_EMAIL,
                password_hash=hash_password(ADMIN_PASSWORD),
                role="admin",
            ))
            print(f"Created admin: {ADMIN_EMAIL} / {ADMIN_PASSWORD}")
        else:
            print("Admin already exists")

        if db.scalar(select(Event.id).limit(1)) is None:
            for sample in SAMPLE_EVENTS:
                data = dict(sample)
                days = data.pop("days")
                db.add(Event(date_time=event_date(days), **data))
            print(f"Added {len(SAMPLE_EVENTS)} sample events")
        else:
            print("Events already exist, skipping samples")

        db.commit()


if __name__ == "__main__":
    main()