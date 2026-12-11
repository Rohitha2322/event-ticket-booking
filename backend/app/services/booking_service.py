from sqlalchemy import select, update
from sqlalchemy.orm import Session

from app.models import Booking, Event, User
from app.services.event_service import EventService, utc_now


class BookingError(Exception):
    """A booking rule was broken (returned to the client as 400)."""


class EventAlreadyStartedError(BookingError):
    pass


class NotEnoughSeatsError(BookingError):
    pass


class BookingAlreadyCancelledError(BookingError):
    pass


class BookingNotFoundError(Exception):
    pass


class NotBookingOwnerError(Exception):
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

    def list_for_user(self, user: User) -> list[Booking]:
        query = (
            select(Booking)
            .where(Booking.user_id == user.id)
            .order_by(Booking.booked_at.desc(), Booking.id.desc())
        )
        return list(self.db.scalars(query))

    def cancel(self, user: User, booking_id: int) -> Booking:
        booking = self.db.get(Booking, booking_id)
        if booking is None:
            raise BookingNotFoundError(f"Booking {booking_id} not found")
        if booking.user_id != user.id:
            raise NotBookingOwnerError("You can only cancel your own bookings")
        if booking.status == "cancelled":
            raise BookingAlreadyCancelledError("This booking is already cancelled")
        if booking.event.date_time <= utc_now():
            raise EventAlreadyStartedError("Bookings cannot be cancelled after the event has started")

        # Only a still-confirmed booking is flipped, so a double click
        # can never return the same seats twice.
        result = self.db.execute(
            update(Booking)
            .where(Booking.id == booking_id, Booking.status == "confirmed")
            .values(status="cancelled")
        )
        if result.rowcount == 0:
            self.db.rollback()
            raise BookingAlreadyCancelledError("This booking is already cancelled")

        self.db.execute(
            update(Event)
            .where(Event.id == booking.event_id)
            .values(seats_available=Event.seats_available + booking.tickets)
        )
        self.db.commit()
        self.db.refresh(booking)
        return booking

    def add_seats(self, event_id: int, seats: int) -> Event:
        event = EventService(self.db).get(event_id)  # raises EventNotFoundError
        self.db.execute(
            update(Event)
            .where(Event.id == event_id)
            .values(seats_available=Event.seats_available + seats)
        )
        self.db.commit()
        self.db.refresh(event)
        return event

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