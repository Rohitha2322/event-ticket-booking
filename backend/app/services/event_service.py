from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Event
from app.schemas import EventCreate


class DuplicateEventCodeError(Exception):
    def __init__(self, event_code: str):
        super().__init__(f"Event code '{event_code}' already exists")
        self.event_code = event_code


def to_utc_naive(value: datetime) -> datetime:
    """Stores every date in UTC so comparisons are always correct."""
    if value.tzinfo is None:
        return value
    return value.astimezone(timezone.utc).replace(tzinfo=None)


class EventService:
    def __init__(self, db: Session):
        self.db = db

    def create(self, data: EventCreate) -> Event:
        if self._find_by_code(data.event_code):
            raise DuplicateEventCodeError(data.event_code)

        event = Event(
            event_code=data.event_code,
            name=data.name,
            venue=data.venue,
            category=data.category.value,
            date_time=to_utc_naive(data.date_time),
            ticket_price=data.ticket_price,
            seats_available=data.seats_available,
        )
        self.db.add(event)
        self.db.commit()
        self.db.refresh(event)
        return event

    def _find_by_code(self, event_code: str) -> Event | None:
        return self.db.scalar(select(Event).where(Event.event_code == event_code))