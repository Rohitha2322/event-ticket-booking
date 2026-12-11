from datetime import datetime, timezone

from sqlalchemy import Select, select
from sqlalchemy.orm import Session

from app.models import Booking, Event
from app.schemas import EventCreate, EventUpdate


class DuplicateEventCodeError(Exception):
    def __init__(self, event_code: str):
        super().__init__(f"Event code '{event_code}' already exists")
        self.event_code = event_code


class EventNotFoundError(Exception):
    def __init__(self, event_id: int):
        super().__init__(f"Event {event_id} not found")
        self.event_id = event_id


class EventHasBookingsError(Exception):
    pass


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

    def get(self, event_id: int) -> Event:
        event = self.db.get(Event, event_id)
        if event is None:
            raise EventNotFoundError(event_id)
        return event

    def update(self, event_id: int, data: EventUpdate) -> Event:
        event = self.get(event_id)
        changes = {
            field: value
            for field, value in data.model_dump(exclude_unset=True).items()
            if value is not None
        }

        new_code = changes.get("event_code")
        if new_code and new_code != event.event_code and self._find_by_code(new_code):
            raise DuplicateEventCodeError(new_code)
        if "category" in changes:
            changes["category"] = changes["category"].value
        if "date_time" in changes:
            changes["date_time"] = to_utc_naive(changes["date_time"])

        for field, value in changes.items():
            setattr(event, field, value)
        self.db.commit()
        self.db.refresh(event)
        return event

    def delete(self, event_id: int) -> None:
        event = self.get(event_id)
        has_bookings = self.db.scalar(
            select(Booking.id).where(Booking.event_id == event_id).limit(1)
        )
        if has_bookings is not None:
            raise EventHasBookingsError("Event has bookings and cannot be deleted")
        self.db.delete(event)
        self.db.commit()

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