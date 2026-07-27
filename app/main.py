"""FastAPI application entry point."""
from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import os

from app.core.config import settings
from app.database.db import engine, SessionLocal
from app.models.models import Base
from app.database.seed import seed_database
from app.api import auth, hotels, bookings, payments, pages

# Create all tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="Smart Hotel Booking Platform – REST API",
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files
static_dir = os.path.join(os.path.dirname(__file__), "static")
app.mount("/static", StaticFiles(directory=static_dir), name="static")

# Include routers
app.include_router(pages.router)           # HTML pages
app.include_router(auth.router)            # /register, /login, /logout, /me
app.include_router(hotels.router)          # /hotels, /rooms
app.include_router(bookings.router)        # /availability, /book, /bookings
app.include_router(payments.router)        # /payment


@app.on_event("startup")
def startup_event():
    """Seed database with initial hotel data on first run."""
    db = SessionLocal()
    try:
        seed_database(db)
    finally:
        db.close()


# API path prefixes that must always return JSON (never redirect)
_API_PREFIXES = (
    "/hotels", "/rooms", "/availability", "/book", "/bookings",
    "/payment", "/register", "/login", "/logout", "/me",
    "/static", "/docs", "/redoc", "/openapi.json",
)


@app.exception_handler(404)
async def not_found_handler(request: Request, exc):
    is_api = any(request.url.path.startswith(p) for p in _API_PREFIXES)
    # Only redirect browsers navigating page routes (they send Accept: text/html)
    if not is_api and request.method == "GET" and "text/html" in request.headers.get("accept", ""):
        from fastapi.responses import RedirectResponse
        return RedirectResponse(url="/")
    return JSONResponse(status_code=404, content={"detail": "Not found"})
