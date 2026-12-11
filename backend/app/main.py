from fastapi import FastAPI

from app import models  # noqa: F401  (registers tables with Base)
from app.database import Base, engine
from app.routers import auth, bookings, events

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Event Ticket Booking API")
app.include_router(auth.router)
app.include_router(events.router)
app.include_router(bookings.router)


@app.get("/api/health")
def health_check():
    return {"status": "ok"}