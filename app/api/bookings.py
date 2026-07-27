"""Availability, booking creation, listing, and cancellation endpoints."""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database.db import get_db
from app.schemas.schemas import (
    AvailabilityQuery, BookingCreate, BookingWithDetails, RoomWithHotel
)
from app.services.booking_service import booking_service
from app.utils.auth_deps import get_current_user
from app.models.models import User
from typing import List

router = APIRouter(tags=["Bookings"])


@router.get("/availability", response_model=List[RoomWithHotel])
def check_availability(
    check_in: str,
    check_out: str,
    hotel_id: int = None,
    room_type: str = None,
    db: Session = Depends(get_db),
):
    """Search for available rooms between two dates."""
    query = AvailabilityQuery(
        check_in=check_in,
        check_out=check_out,
        hotel_id=hotel_id,
        room_type=room_type,
    )
    return booking_service.check_availability(db, query)


@router.post("/book", response_model=BookingWithDetails, status_code=201)
def create_booking(
    data: BookingCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Book a room (requires authentication)."""
    return booking_service.create_booking(db, current_user.id, data)


@router.get("/bookings", response_model=List[BookingWithDetails])
def list_bookings(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get all bookings for the authenticated user."""
    return booking_service.get_user_bookings(db, current_user.id)


@router.delete("/bookings/{booking_id}", response_model=BookingWithDetails)
def cancel_booking(
    booking_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Cancel a booking (requires authentication and ownership)."""
    return booking_service.cancel_booking(db, booking_id, current_user.id)
