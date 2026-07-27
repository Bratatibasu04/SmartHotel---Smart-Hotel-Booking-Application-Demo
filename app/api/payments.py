"""Payment endpoints."""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database.db import get_db
from app.schemas.schemas import PaymentCreate, PaymentOut
from app.services.payment_service import payment_service
from app.utils.auth_deps import get_current_user
from app.models.models import User

router = APIRouter(tags=["Payments"])


@router.post("/payment", response_model=PaymentOut, status_code=201)
def process_payment(
    data: PaymentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Process a simulated payment for a booking."""
    return payment_service.process_payment(db, current_user.id, data)


@router.get("/payment/{booking_id}", response_model=PaymentOut)
def get_payment(
    booking_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get payment details for a booking."""
    return payment_service.get_payment(db, booking_id)
