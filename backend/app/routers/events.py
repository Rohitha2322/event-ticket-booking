from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import require_admin
from app.models import User
from app.schemas import EventCreate, EventResponse
from app.services.event_service import DuplicateEventCodeError, EventService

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