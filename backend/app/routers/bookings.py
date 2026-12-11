from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models import User
from app.schemas import BookingRequest, BookingResponse
from app.services.booking_service import BookingError, BookingService
from app.services.event_service import EventNotFoundError

router = APIRouter(tags=["bookings"])


@router.post(
    "/api/events/{event_id}/book",
    response_model=BookingResponse,
    status_code=status.HTTP_201_CREATED,
)
def book_tickets(
    event_id: int,
    payload: BookingRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        return BookingService(db).book(current_user, event_id, payload.tickets)
    except EventNotFoundError as error:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(error))
    except BookingError as error:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(error))