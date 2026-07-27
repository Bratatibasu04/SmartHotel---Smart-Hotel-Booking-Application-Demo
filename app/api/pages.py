"""Page router: serves HTML template pages."""
from fastapi import APIRouter, Request, Depends
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from app.database.db import get_db
from app.utils.auth_deps import get_optional_user
from app.services.hotel_service import hotel_service
from app.models.models import User
from typing import Optional
import json
import os

templates = Jinja2Templates(directory=os.path.join(os.path.dirname(__file__), "..", "templates"))
# Register custom Jinja2 filter to parse JSON strings in templates
templates.env.filters["from_json"] = json.loads
router = APIRouter(tags=["Pages"])


@router.get("/", response_class=HTMLResponse)
def home(request: Request, db: Session = Depends(get_db), user: Optional[User] = Depends(get_optional_user)):
    hotels = hotel_service.list_hotels(db)
    return templates.TemplateResponse(request, "index.html", {"hotels": hotels, "user": user})


@router.get("/hotels-page", response_class=HTMLResponse)
def hotels_page(request: Request, db: Session = Depends(get_db), user: Optional[User] = Depends(get_optional_user)):
    hotels = hotel_service.list_hotels(db)
    return templates.TemplateResponse(request, "hotels.html", {"hotels": hotels, "user": user})


@router.get("/hotel/{hotel_id}", response_class=HTMLResponse)
def hotel_detail(hotel_id: int, request: Request, db: Session = Depends(get_db), user: Optional[User] = Depends(get_optional_user)):
    hotel = hotel_service.get_hotel(db, hotel_id)
    rooms = hotel_service.get_rooms(db, hotel_id)
    return templates.TemplateResponse(request, "hotel_detail.html", {"hotel": hotel, "rooms": rooms, "user": user})


@router.get("/room/{room_id}", response_class=HTMLResponse)
def room_detail(room_id: int, request: Request, db: Session = Depends(get_db), user: Optional[User] = Depends(get_optional_user)):
    room = hotel_service.get_room(db, room_id)
    return templates.TemplateResponse(request, "room_detail.html", {"room": room, "user": user})


@router.get("/booking/{room_id}", response_class=HTMLResponse)
def booking_page(room_id: int, request: Request, db: Session = Depends(get_db), user: Optional[User] = Depends(get_optional_user)):
    room = hotel_service.get_room(db, room_id)
    return templates.TemplateResponse(request, "booking.html", {"room": room, "user": user})


@router.get("/dashboard", response_class=HTMLResponse)
def dashboard(request: Request, db: Session = Depends(get_db), user: Optional[User] = Depends(get_optional_user)):
    return templates.TemplateResponse(request, "dashboard.html", {"user": user})


@router.get("/login-page", response_class=HTMLResponse)
def login_page(request: Request, user: Optional[User] = Depends(get_optional_user)):
    return templates.TemplateResponse(request, "login.html", {"user": user})


@router.get("/register-page", response_class=HTMLResponse)
def register_page(request: Request, user: Optional[User] = Depends(get_optional_user)):
    return templates.TemplateResponse(request, "register.html", {"user": user})
