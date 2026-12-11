from sqlalchemy import update
from sqlalchemy.orm import Session

from app.models import Booking, Event, User
from app.services.event_service import EventService, utc_now


class BookingError(Exception):
    """A booking rule was broken (returned to the client as 400)."""


class EventAlreadyStartedError(BookingError):
    pass


class NotEnoughSeatsError(BookingError):
    pass


class BookingService:
    def __init__(self, db: Session):
        self.db = db

    def book(self, user: User, event_id: int, tickets: int) -> Booking:
        event = EventService(self.db).get(event_id)  # raises EventNotFoundError

        if event.date_time <= utc_now():
            raise EventAlreadyStartedError("This event has already started and cannot be booked")
        if tickets > event.seats_available:
            raise NotEnoughSeatsError(f"Only {event.seats_available} seats available")

        self._reserve_seats(event_id, tickets)

        booking = Booking(
            user_id=user.id,
            event_id=event.id,
            tickets=tickets,
            total_price=event.ticket_price * tickets,
            booked_at=utc_now(),
            status="confirmed",
        )
        self.db.add(booking)
        self.db.commit()
        self.db.refresh(booking)
        return booking

    def _reserve_seats(self, event_id: int, tickets: int) -> None:
        """
        Decreases seats in ONE atomic database statement.
        The WHERE clause re-checks the seats at write time, so two users
        booking the last seat at the same moment can never both succeed.
        """
        result = self.db.execute(
            update(Event)
            .where(
                Event.id == event_id,
                Event.seats_available >= tickets,
                Event.date_time > utc_now(),
            )
            .values(seats_available=Event.seats_available - tickets)
        )
        if result.rowcount == 0:
            self.db.rollback()
            raise NotEnoughSeatsError("Not enough seats available")