"""Booking repository: CRUD and conflict detection."""
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import and_, or_
from app.models.models import Booking, BookingStatus, Room
from datetime import datetime
from typing import Optional, List


class BookingRepository:

    def get_by_id(self, db: Session, booking_id: int) -> Optional[Booking]:
        return (
            db.query(Booking)
            .filter(Booking.id == booking_id)
            .options(
                joinedload(Booking.room).joinedload(Room.hotel),
                joinedload(Booking.payment),
            )
            .first()
        )

    def get_user_bookings(self, db: Session, user_id: int) -> List[Booking]:
        return (
            db.query(Booking)
            .filter(Booking.user_id == user_id)
            .options(
                joinedload(Booking.room).joinedload(Room.hotel),
                joinedload(Booking.payment),
            )
            .order_by(Booking.created_at.desc())
            .all()
        )

    def has_conflict(
        self, db: Session, room_id: int, check_in: datetime, check_out: datetime,
        exclude_booking_id: Optional[int] = None
    ) -> bool:
        """Returns True if room is already booked for the given date range."""
        query = db.query(Booking).filter(
            Booking.room_id == room_id,
            Booking.status == BookingStatus.CONFIRMED,
            or_(
                and_(Booking.check_in < check_out, Booking.check_out > check_in)
            )
        )
        if exclude_booking_id:
            query = query.filter(Booking.id != exclude_booking_id)
        return query.count() > 0

    def create(
        self,
        db: Session,
        user_id: int,
        room_id: int,
        check_in: datetime,
        check_out: datetime,
        total_amount: float,
        guests: int,
        special_requests: Optional[str],
    ) -> Booking:
        booking = Booking(
            user_id=user_id,
            room_id=room_id,
            check_in=check_in,
            check_out=check_out,
            total_amount=total_amount,
            guests=guests,
            special_requests=special_requests,
            status=BookingStatus.CONFIRMED,
        )
        db.add(booking)
        db.commit()
        db.refresh(booking)
        return booking

    def cancel(self, db: Session, booking: Booking) -> Booking:
        booking.status = BookingStatus.CANCELLED
        db.commit()
        db.refresh(booking)
        return booking

    def release_expired(self, db: Session) -> int:
        """Mark completed all confirmed bookings whose checkout has passed."""
        now = datetime.utcnow()
        expired = (
            db.query(Booking)
            .filter(
                Booking.status == BookingStatus.CONFIRMED,
                Booking.check_out < now,
            )
            .all()
        )
        for b in expired:
            b.status = BookingStatus.COMPLETED
        db.commit()
        return len(expired)

    def get_available_rooms(
        self,
        db: Session,
        check_in: datetime,
        check_out: datetime,
        hotel_id: Optional[int] = None,
        room_type: Optional[str] = None,
    ) -> List[Room]:
        """Return rooms that have no confirmed booking conflicts."""
        conflicting_room_ids = (
            db.query(Booking.room_id)
            .filter(
                Booking.status == BookingStatus.CONFIRMED,
                Booking.check_in < check_out,
                Booking.check_out > check_in,
            )
            .subquery()
        )
        query = (
            db.query(Room)
            .filter(Room.id.notin_(conflicting_room_ids))
            .options(joinedload(Room.hotel))
        )
        if hotel_id:
            query = query.filter(Room.hotel_id == hotel_id)
        if room_type:
            query = query.filter(Room.room_type == room_type)
        return query.all()


booking_repository = BookingRepository()
