"""Pydantic schemas for request/response validation."""
from pydantic import BaseModel, EmailStr, field_validator
from typing import Optional, List
from datetime import datetime
from app.models.models import RoomType, BookingStatus, PaymentStatus


# ─── User Schemas ────────────────────────────────────────────────────────────

class UserCreate(BaseModel):
    full_name: str
    email: EmailStr
    password: str
    phone: Optional[str] = None

    @field_validator("password")
    @classmethod
    def password_min_length(cls, v):
        if len(v) < 6:
            raise ValueError("Password must be at least 6 characters")
        return v


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserOut(BaseModel):
    id: int
    full_name: str
    email: str
    phone: Optional[str]
    is_active: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class Token(BaseModel):
    access_token: str
    token_type: str
    user: UserOut


# ─── Hotel Schemas ────────────────────────────────────────────────────────────

class HotelOut(BaseModel):
    id: int
    name: str
    location: str
    description: Optional[str]
    star_rating: int
    amenities: Optional[str]
    image_url: Optional[str]

    model_config = {"from_attributes": True}


# ─── Room Schemas ─────────────────────────────────────────────────────────────

class RoomOut(BaseModel):
    id: int
    hotel_id: int
    room_number: str
    room_type: RoomType
    price_per_night: float
    capacity: int
    description: Optional[str]
    amenities: Optional[str]
    is_available: bool
    image_url: Optional[str]

    model_config = {"from_attributes": True}


class RoomWithHotel(RoomOut):
    hotel: HotelOut


# ─── Availability Schemas ────────────────────────────────────────────────────

class AvailabilityQuery(BaseModel):
    hotel_id: Optional[int] = None
    check_in: str   # ISO date string "YYYY-MM-DD"
    check_out: str  # ISO date string "YYYY-MM-DD"
    room_type: Optional[RoomType] = None


# ─── Booking Schemas ──────────────────────────────────────────────────────────

class BookingCreate(BaseModel):
    room_id: int
    check_in: str
    check_out: str
    guests: int = 1
    special_requests: Optional[str] = None


class BookingOut(BaseModel):
    id: int
    user_id: int
    room_id: int
    check_in: datetime
    check_out: datetime
    total_amount: float
    status: BookingStatus
    guests: int
    special_requests: Optional[str]
    created_at: datetime
    room: Optional[RoomOut] = None

    model_config = {"from_attributes": True}


class BookingWithDetails(BookingOut):
    room: RoomWithHotel
    payment: Optional["PaymentOut"] = None


# ─── Payment Schemas ──────────────────────────────────────────────────────────

class PaymentCreate(BaseModel):
    booking_id: int
    payment_method: str = "Credit Card"
    card_number: Optional[str] = None   # Simulated – never stored
    card_holder: Optional[str] = None


class PaymentOut(BaseModel):
    id: int
    booking_id: int
    amount: float
    payment_method: str
    transaction_id: str
    status: PaymentStatus
    paid_at: datetime

    model_config = {"from_attributes": True}


BookingWithDetails.model_rebuild()
