"""Payment repository: create and retrieve payment records."""
from sqlalchemy.orm import Session
from app.models.models import Payment, PaymentStatus
from typing import Optional
import uuid


class PaymentRepository:

    def get_by_booking_id(self, db: Session, booking_id: int) -> Optional[Payment]:
        return db.query(Payment).filter(Payment.booking_id == booking_id).first()

    def create(
        self,
        db: Session,
        booking_id: int,
        amount: float,
        payment_method: str,
    ) -> Payment:
        payment = Payment(
            booking_id=booking_id,
            amount=amount,
            payment_method=payment_method,
            transaction_id=f"TXN-{uuid.uuid4().hex[:12].upper()}",
            status=PaymentStatus.PAID,
        )
        db.add(payment)
        db.commit()
        db.refresh(payment)
        return payment

    def refund(self, db: Session, payment: Payment) -> Payment:
        payment.status = PaymentStatus.REFUNDED
        db.commit()
        db.refresh(payment)
        return payment


payment_repository = PaymentRepository()
