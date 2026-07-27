"""Hotel and room endpoints."""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database.db import get_db
from app.schemas.schemas import HotelOut, RoomWithHotel
from app.services.hotel_service import hotel_service
from typing import List

router = APIRouter(tags=["Hotels"])


@router.get("/hotels", response_model=List[HotelOut])
def list_hotels(db: Session = Depends(get_db)):
    """Return all hotels."""
    return hotel_service.list_hotels(db)


@router.get("/hotels/{hotel_id}", response_model=HotelOut)
def get_hotel(hotel_id: int, db: Session = Depends(get_db)):
    """Return a single hotel by ID."""
    return hotel_service.get_hotel(db, hotel_id)


@router.get("/hotels/{hotel_id}/rooms", response_model=List[RoomWithHotel])
def get_hotel_rooms(hotel_id: int, db: Session = Depends(get_db)):
    """Return all rooms for a specific hotel."""
    return hotel_service.get_rooms(db, hotel_id)


@router.get("/rooms/{room_id}", response_model=RoomWithHotel)
def get_room(room_id: int, db: Session = Depends(get_db)):
    """Return details of a specific room."""
    return hotel_service.get_room(db, room_id)
