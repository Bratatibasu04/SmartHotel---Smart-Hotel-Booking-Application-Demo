"""Payment service: simulate payment processing."""
from sqlalchemy.orm import Session
from fastapi import HTTPException
from app.repositories.booking_repository import booking_repository
from app.repositories.payment_repository import payment_repository
from app.schemas.schemas import PaymentCreate, PaymentOut


class PaymentService:

    def process_payment(self, db: Session, user_id: int, data: PaymentCreate) -> PaymentOut:
        booking = booking_repository.get_by_id(db, data.booking_id)
        if not booking:
            raise HTTPException(status_code=404, detail="Booking not found")
        if booking.user_id != user_id:
            raise HTTPException(status_code=403, detail="Not authorized")
        if booking.status.value != "confirmed":
            raise HTTPException(status_code=400, detail="Booking is not in a payable state")

        # Prevent double payment
        existing = payment_repository.get_by_booking_id(db, data.booking_id)
        if existing:
            return PaymentOut.model_validate(existing)

        payment = payment_repository.create(
            db,
            booking_id=data.booking_id,
            amount=booking.total_amount,
            payment_method=data.payment_method,
        )
        return PaymentOut.model_validate(payment)

    def get_payment(self, db: Session, booking_id: int) -> PaymentOut:
        payment = payment_repository.get_by_booking_id(db, booking_id)
        if not payment:
            raise HTTPException(status_code=404, detail="Payment not found")
        return PaymentOut.model_validate(payment)


payment_service = PaymentService()
