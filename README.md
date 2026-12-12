# 🎟️ TicketHub: Event Ticket Booking System

A full-stack event ticket booking application built for the Incubyte TDD kata.
Users can register, log in, search upcoming events, book tickets and cancel bookings.
Admins can create, edit and delete events and add seats.

**Author:** Rohitha Surisetti

**Live app:** _not deployed (optional); run it locally using the steps below._

## Tech stack

| Part | Technology |
|---|---|
| Backend | Python, FastAPI, SQLAlchemy |
| Database | SQLite (file database, `event_booking.db`) |
| Auth | JWT (PyJWT) and bcrypt password hashing |
| Backend tests | pytest, pytest-cov |
| Frontend | React (Vite), Tailwind CSS, React Router |
| Frontend tests | Vitest, React Testing Library |

I chose Python for the backend because it is the language I already know.

## Screenshots

**Login page**

![Login](screenshots/Login.png)

**Events page: search, filters and a Sold out event**

![Events](screenshots/events.png)

**Choosing how many tickets to book**

![Booking modal](screenshots/booking-modal.png)

**My Bookings: confirmed and cancelled bookings**

![My bookings](screenshots/my-bookings.png)

**Admin page: add, edit, delete events and add seats**

![Admin](screenshots/admin.png)

## Features

**Users**
- Register and log in (JWT token based)
- See all upcoming events, soonest first
- Search by name, venue, category, date range and price range (filters can be combined)
- Book tickets: choose how many; the Book button is disabled if the event is sold out or has started
- "My Bookings" page with a Cancel button on bookings that can still be cancelled

**Admins**
- Add, update and delete events
- Add seats to an event

## How to run it locally

You need Python 3.10+ and Node.js 18+.

### 1. Backend

```bash
cd backend
python -m venv venv
venv\Scripts\activate          # Windows  (Mac/Linux: source venv/bin/activate)
pip install -r requirements.txt
python seed.py                 # creates the admin account and 5 sample events
uvicorn app.main:app --reload
```

The API runs at http://127.0.0.1:8000 and the interactive API docs are at http://127.0.0.1:8000/docs.

Seeded admin login (for local use only): `admin@example.com` / `admin123`.
Anyone who registers through the app is a normal user.

### 2. Frontend (in a second terminal)

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173.

### Optional environment variables

| Variable | Used by | Default |
|---|---|---|
| `DATABASE_URL` | backend | `sqlite:///./event_booking.db` |
| `JWT_SECRET_KEY` | backend | a development-only key (set your own in production) |
| `CORS_ORIGINS` | backend | `http://localhost:5173` |
| `VITE_API_URL` | frontend | `http://localhost:8000` |

## Running the tests

```bash
# backend (from the backend folder)
python -m pytest -v --cov=app --cov-report=term-missing

# frontend (from the frontend folder)
npm test
```

## Test report

| Suite | Result |
|---|---|
| Backend (pytest) | **62 passed**, **97% coverage** |
| Frontend (Vitest) | **8 passed** |

Full output: [backend report](test-reports/backend-test-report.txt) and [frontend report](test-reports/frontend-test-report.txt).

## API endpoints

| Method | URL | Who | Purpose |
|---|---|---|---|
| POST | `/api/auth/register` | public | Register a user |
| POST | `/api/auth/login` | public | Log in, returns a JWT |
| POST | `/api/events` | admin | Add an event |
| GET | `/api/events` | logged in | List upcoming events |
| GET | `/api/events/search` | logged in | Search by name, venue, category, date range, price range |
| PUT | `/api/events/{id}` | admin | Update an event |
| DELETE | `/api/events/{id}` | admin | Delete an event |
| POST | `/api/events/{id}/book` | logged in | Book tickets, body `{ "tickets": 2 }` |
| POST | `/api/events/{id}/add-seats` | admin | Add seats, body `{ "seats": 50 }` |
| GET | `/api/bookings/me` | logged in | My bookings |
| POST | `/api/bookings/{id}/cancel` | booking owner | Cancel a booking |

## How the code is organised

```
backend/app
├── routers/       URLs only: read the request, return the response
├── services/      business rules (this is where the TDD focus is)
├── models.py