from datetime import datetime, timezone

from sqlalchemy import Select, select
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


def utc_now() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)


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

    def list_upcoming(self) -> list[Event]:
        return list(self.db.scalars(self._upcoming_events_query()))

    def search(
        self,
        name: str | None = None,
        venue: str | None = None,
        category: str | None = None,
        date_from: datetime | None = None,
        date_to: datetime | None = None,
        min_price: float | None = None,
        max_price: float | None = None,
    ) -> list[Event]:
        query = self._upcoming_events_query()
        if name:
            query = query.where(Event.name.ilike(f"%{name}%"))
        if venue:
            query = query.where(Event.venue.ilike(f"%{venue}%"))
        if category:
            query = query.where(Event.category == category)
        if date_from:
            query = query.where(Event.date_time >= to_utc_naive(date_from))
        if date_to:
            query = query.where(Event.date_time <= to_utc_naive(date_to))
        if min_price is not None:
            query = query.where(Event.ticket_price >= min_price)
        if max_price is not None:
            query = query.where(Event.ticket_price <= max_price)
        return list(self.db.scalars(query))

    def _upcoming_events_query(self) -> Select:
        return (
            select(Event)
            .where(Event.date_time > utc_now())
            .order_by(Event.date_time)
        )

    def _find_by_code(self, event_code: str) -> Event | None:
        return self.db.scalar(select(Event).where(Event.event_code == event_code))