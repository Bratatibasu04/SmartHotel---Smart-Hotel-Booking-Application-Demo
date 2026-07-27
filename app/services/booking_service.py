"""Booking service: availability search, create, cancel bookings."""
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from datetime import datetime
from app.repositories.booking_repository import booking_repository
from app.repositories.hotel_repository import hotel_repository
from app.schemas.schemas import BookingCreate, BookingOut, BookingWithDetails, AvailabilityQuery, RoomWithHotel
from typing import List


def _parse_date(date_str: str) -> datetime:
    try:
        return datetime.strptime(date_str, "%Y-%m-%d")
    except ValueError:
        raise HTTPException(status_code=400, detail=f"Invalid date format: {date_str}. Use YYYY-MM-DD")


class BookingService:

    def check_availability(self, db: Session, query: AvailabilityQuery) -> List[RoomWithHotel]:
        check_in = _parse_date(query.check_in)
        check_out = _parse_date(query.check_out)
        if check_in >= check_out:
            raise HTTPException(status_code=400, detail="Check-out must be after check-in")
        if check_in < datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0):
            raise HTTPException(status_code=400, detail="Check-in date cannot be in the past")

        rooms = booking_repository.get_available_rooms(
            db,
            check_in=check_in,
            check_out=check_out,
            hotel_id=query.hotel_id,
            room_type=query.room_type,
        )
        return [RoomWithHotel.model_validate(r) for r in rooms]

    def create_booking(self, db: Session, user_id: int, data: BookingCreate) -> BookingWithDetails:
        check_in = _parse_date(data.check_in)
        check_out = _parse_date(data.check_out)

        if check_in >= check_out:
            raise HTTPException(status_code=400, detail="Check-out must be after check-in")
        if check_in < datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0):
            raise HTTPException(status_code=400, detail="Check-in date cannot be in the past")

        # Validate room exists
        room = hotel_repository.get_room_by_id(db, data.room_id)
        if not room:
            raise HTTPException(status_code=404, detail="Room not found")

        # Validate capacity
        if data.guests > room.capacity:
            raise HTTPException(
                status_code=400,
                detail=f"Room capacity is {room.capacity} guests",
            )

        # Double booking prevention
        if booking_repository.has_conflict(db, data.room_id, check_in, check_out):
            raise HTTPException(
                status_code=409,
                detail="Room is already booked for the selected dates",
            )

        nights = (check_out - check_in).days
        total = round(nights * room.price_per_night, 2)

        booking = booking_repository.create(
            db,
            user_id=user_id,
            room_id=data.room_id,
            check_in=check_in,
            check_out=check_out,
            total_amount=total,
            guests=data.guests,
            special_requests=data.special_requests,
        )

        # Reload with relations
        booking = booking_repository.get_by_id(db, booking.id)
        return BookingWithDetails.model_validate(booking)

    def get_user_bookings(self, db: Session, user_id: int) -> List[BookingWithDetails]:
        # Release expired bookings first
        booking_repository.release_expired(db)
        bookings = booking_repository.get_user_bookings(db, user_id)
        return [BookingWithDetails.model_validate(b) for b in bookings]

    def cancel_booking(self, db: Session, booking_id: int, user_id: int) -> BookingWithDetails:
        booking = booking_repository.get_by_id(db, booking_id)
        if not booking:
            raise HTTPException(status_code=404, detail="Booking not found")
        if booking.user_id != user_id:
            raise HTTPException(status_code=403, detail="Not authorized to cancel this booking")
        if booking.status.value != "confirmed":
            raise HTTPException(status_code=400, detail="Only confirmed bookings can be cancelled")

        booking = booking_repository.cancel(db, booking)
        # Trigger refund on payment
        if booking.payment and booking.payment.status.value == "paid":
            from app.repositories.payment_repository import payment_repository
            payment_repository.refund(db, booking.payment)

        booking = booking_repository.get_by_id(db, booking.id)
        return BookingWithDetails.model_validate(booking)


booking_service = BookingService()
