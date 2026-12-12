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
| CI | GitHub Actions |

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

Tests also run automatically on every push with GitHub Actions
([workflow](.github/workflows/ci.yml)): backend tests with coverage, frontend tests and the production build.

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
├── models.py      database tables
├── schemas.py     request and response validation
├── dependencies.py  login and admin checks
└── security.py    password hashing and JWT
frontend/src
├── api/           one place that knows every backend URL
├── context/       who is logged in
├── components/    reusable pieces (EventCard, BookingModal, ...)
├── pages/         Login, Register, Events, My Bookings, Admin
└── utils/         date, price and booking-status rules
```

Each layer has one job (Single Responsibility). Routers never contain business rules, and
services know nothing about HTTP; they raise their own errors, which the router turns into
status codes.

## Business rules and how they are handled

- **Unique event code:** adding or updating an event with an existing code is rejected (409).
  An event may keep its own code when it is updated.
- **Ticket count:** must be a whole number of at least 1 and not more than the seats available.
  Invalid requests are rejected and the seats do not change.
- **No past events:** an event whose date has passed cannot be booked.
- **Booking record:** stores the user, event, number of tickets, total price
  (price at the time of booking x tickets), booking time and status (confirmed or cancelled).
- **Cancellation:** only the user who made the booking, only before the event starts,
  tickets return to the seats available, and a booking cannot be cancelled twice.

## Design decisions and assumptions

- **No overbooking:** seats are reduced with one conditional database update
  (`WHERE seats_available >= tickets`), so two people booking the last seat at the same
  moment cannot both succeed. Cancelling only flips a booking that is still confirmed, so
  seats can never be returned twice.
- **Dates are stored in UTC.** The API sends them without a "Z", so the frontend treats them as
  UTC (`parseApiDate`) and shows them in the user's local time. This has its own tests.
- **Price at booking time:** a later price change does not change old bookings (tested).
- **Admin accounts:** registration always creates a normal user. The admin is created by `seed.py`,
  so nobody can make themselves admin.
- **Login errors:** a wrong email and a wrong password give the same message, so the API does not
  reveal which emails are registered.
- **Events with bookings cannot be deleted** (409), so bookings never point to a missing event.
- **Editing an event does not overwrite its seats.** Seats are changed only through "Add seats".
- **The events list and search show upcoming events only.** Search filters are combined with AND.
- Security and validation are enforced on the backend as well as in the UI.

## Test-Driven Development

The backend was built test-first. The git history follows Red, Green, Refactor:
a `test:` commit with failing tests, then a `feat:` commit that makes them pass.
For example: `test: add failing tests for booking tickets`, then
`feat: book tickets with atomic seat reservation`.

## My AI Usage

> This section describes honestly how I used AI. Please read it together with the
> `prompts/` folder, which has my complete, unedited chat history.

**Tools:** I used **Claude** (Anthropic, in the claude.ai chat) for this whole assessment.
I did not use any other AI tool.

**How I used it**
- I uploaded the assessment, the Incubyte FAQ and the job description, and asked Claude to
  help me plan the work step by step.
- I am a beginner, so I built the project **one small step at a time**. For each step Claude wrote
  the failing tests first, then the code that makes them pass. I copied the files into VS Code,
  ran the tests myself, pasted the results back, and made the red and green commits.
- Every commit where AI helped has a `Co-authored-by: Claude` trailer.
- Claude explained each file in simple words, and I used those explanations to understand
  JWT, password hashing, the layered structure, and why seat changes must be atomic.
- Claude generated the React components, which I tested by hand in the browser.

**What I did myself**
- Set up my laptop, the GitHub repository and the whole project, and ran every command.
- Chose Python for the backend because it is the language I know.
- Ran all tests, checked the app in the browser, fixed my own mistakes (wrong folders,
  files not saved) and took the screenshots.
- Decided to use fake test data and not my real email or password in  the public repository.
- Asked for a gender-coloured seat-selection feature; Claude advised that it was outside the
  assessment and too big for the time, so I moved it to "Future improvements".

**Reflection**

Before this assessment I knew only a little Python and I had never built a full-stack
application or written tests first. I built this project step by step with Claude. First I
wrote a failing test, then the code to make it pass, and I ran every test myself. This is how
I learned Test-Driven Development, JWT login, the layered structure (router, service, model)
and why seats must be updated in one atomic step to avoid overbooking.

I checked the AI's work by running the tests, trying the app in the browser and fixing my own
mistakes, such as wrong folders and unsaved files. Some parts were difficult for me, like
Git commands and understanding the date and time zone problem. I want to practise writing
this kind of code myself, without help, and I understand that I must be able to explain every
file in this project.

## Known limitations and future improvements

- Seat-level selection (choosing specific seats) instead of only a ticket count
- Pagination for long event lists
- Database migrations (Alembic) instead of creating tables on start-up
- Deployment of a live version
- Rate limiting on login

## AI chat history

The complete, unedited conversation is in the [`prompts/`](prompts/) folder.