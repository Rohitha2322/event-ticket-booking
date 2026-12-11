from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user, require_admin
from app.models import User
from app.schemas import EventCategory, EventCreate, EventResponse, EventUpdate
from app.services.event_service import (
    DuplicateEventCodeError,
    EventHasBookingsError,
    EventNotFoundError,
    EventService,
)

router = APIRouter(prefix="/api/events", tags=["events"])


@router.post("", response_model=EventResponse, status_code=status.HTTP_201_CREATED)
def create_event(
    payload: EventCreate,
    db: Session = Depends(get_db),
    _admin: User = Depends(require_admin),
):
    try:
        return EventService(db).create(payload)
    except DuplicateEventCodeError as error:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(error))


@router.get("", response_model=list[EventResponse])
def list_upcoming_events(
    db: Session = Depends(get_db),
    _user: User = Depends(get_current_user),
):
    return EventService(db).list_upcoming()


# Declared before "/{event_id}" routes so "search" is never treated as an id.
@router.get("/search", response_model=list[EventResponse])
def search_events(
    name: str | None = None,
    venue: str | None = None,
    category: EventCategory | None = None,
    date_from: datetime | None = None,
    date_to: datetime | None = None,
    min_price: float | None = Query(default=None, ge=0),
    max_price: float | None = Query(default=None, ge=0),
    db: Session = Depends(get_db),
    _user: User = Depends(get_current_user),
):
    return EventService(db).search(
        name=name,
        venue=venue,
        category=category.value if category else None,
        date_from=date_from,
        date_to=date_to,
        min_price=min_price,
        max_price=max_price,
    )


@router.put("/{event_id}", response_model=EventResponse)
def update_event(
    event_id: int,
    payload: EventUpdate,
    db: Session = Depends(get_db),
    _admin: User = Depends(require_admin),
):
    try:
        return EventService(db).update(event_id, payload)
    except EventNotFoundError as error:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(error))
    except DuplicateEventCodeError as error:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(error))


@router.delete("/{event_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_event(
    event_id: int,
    db: Session = Depends(get_db),
    _admin: User = Depends(require_admin),
):
    try:
        EventService(db).delete(event_id)
    except EventNotFoundError as error:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(error))
    except EventHasBookingsError as error:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(error))
    return Response(status_code=status.HTTP_204_NO_CONTENT)