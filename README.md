# SmartHotel – Smart Hotel Booking Application

A **production-quality, full-stack hotel booking platform** built with **FastAPI, SQLite, Bootstrap 5, and Jinja2 templates**.

---

## Features

- **5 premium hotels** across India (Mumbai, Jaipur, Manali, Goa, Bengaluru)
- **10 rooms per hotel** with Standard, Deluxe, and Suite categories
- User **Registration & Login** with JWT authentication (cookie-based)
- **Availability search** with date-range filtering and room-type filter
- **Double-booking prevention** via conflict detection
- **Simulated payment** with transaction ID generation
- **Booking cancellation** with automatic refund
- **Automatic room release** when checkout date passes (completed status)
- User **Dashboard** with booking history and stats
- Fully **responsive UI** using Bootstrap 5 + custom CSS
- **Toast notifications** for all user actions
- **REST API** with Swagger docs at `/docs`

---

## Project Structure

```
app/
├── api/                    # Route handlers
│   ├── auth.py             # POST /register, /login, /logout, /me
│   ├── hotels.py           # GET /hotels, /hotels/{id}/rooms, /rooms/{id}
│   ├── bookings.py         # GET /availability, POST /book, GET /bookings, DELETE /bookings/{id}
│   ├── payments.py         # POST /payment, GET /payment/{booking_id}
│   └── pages.py            # HTML page routes (Jinja2 templates)
├── core/
│   ├── config.py           # App settings
│   └── security.py         # JWT + password hashing
├── database/
│   ├── db.py               # SQLAlchemy engine & session
│   └── seed.py             # Initial hotel/room data seeder
├── models/
│   └── models.py           # SQLAlchemy ORM models
├── repositories/
│   ├── user_repository.py
│   ├── hotel_repository.py
│   ├── booking_repository.py
│   └── payment_repository.py
├── schemas/
│   └── schemas.py          # Pydantic request/response models
├── services/
│   ├── user_service.py
│   ├── hotel_service.py
│   ├── booking_service.py
│   └── payment_service.py
├── static/
│   ├── css/style.css
│   └── js/app.js
├── templates/              # Jinja2 HTML templates
│   ├── base.html
│   ├── index.html
│   ├── hotels.html
│   ├── hotel_detail.html
│   ├── room_detail.html
│   ├── booking.html
│   ├── dashboard.html
│   ├── login.html
│   └── register.html
└── main.py                 # Application entry point
```

---

## Setup & Run

### Prerequisites
- Python 3.9+

### Installation

```bash
# 1. Clone or navigate to the project folder
cd New_assign

# 2. Create a virtual environment (recommended)
python -m venv venv

# Windows
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Start the application
uvicorn app.main:app --reload
```

### Access the Application

| URL | Description |
|-----|-------------|
| http://localhost:8000 | Home Page |
| http://localhost:8000/hotels-page | All Hotels |
| http://localhost:8000/dashboard | User Dashboard |
| http://localhost:8000/login-page | Login |
| http://localhost:8000/register-page | Register |
| http://localhost:8000/docs | Swagger API Docs |
| http://localhost:8000/redoc | ReDoc API Docs |

---

## REST API Reference

| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| POST | `/register` | Create user account | No |
| POST | `/login` | Login and receive JWT token | No |
| POST | `/logout` | Clear auth cookie | No |
| GET | `/me` | Current user profile | Yes |
| GET | `/hotels` | List all hotels | No |
| GET | `/hotels/{id}` | Get hotel details | No |
| GET | `/hotels/{id}/rooms` | Get rooms for a hotel | No |
| GET | `/rooms/{id}` | Get room details | No |
| GET | `/availability` | Search available rooms by date | No |
| POST | `/book` | Create a booking | Yes |
| GET | `/bookings` | Get user's bookings | Yes |
| DELETE | `/bookings/{id}` | Cancel a booking | Yes |
| POST | `/payment` | Process payment for booking | Yes |
| GET | `/payment/{booking_id}` | Get payment record | Yes |

---

## Architecture

The application follows **Clean Architecture** principles:

```
HTTP Request
    → FastAPI Router (api/)
        → Service Layer (services/) – Business logic
            → Repository Layer (repositories/) – Data access
                → SQLAlchemy ORM (models/) + SQLite DB
```

- **Repository Pattern**: All database queries isolated in repositories
- **Service Layer**: Business rules and orchestration in services
- **SOLID Principles**: Single responsibility, dependency injection via FastAPI's `Depends()`
- **Pydantic Validation**: All inputs validated before processing
- **JWT Security**: Stateless authentication via HttpOnly cookies

---

## Security Notes

- Passwords hashed with **bcrypt** via passlib
- JWT tokens signed with **HS256** and expire after 24 hours
- Tokens stored as **HttpOnly cookies** (not accessible by JavaScript)
- SQL injection prevented by **SQLAlchemy ORM** parameterized queries
- Input validation via **Pydantic** schemas
- Simulated payment — **no real card data is stored**

---

## License

MIT License – Free to use and modify.
