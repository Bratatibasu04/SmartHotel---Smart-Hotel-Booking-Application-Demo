"""Hotel service: business logic for hotels and rooms."""
from sqlalchemy.orm import Session
from fastapi import HTTPException
from app.repositories.hotel_repository import hotel_repository
from app.schemas.schemas import HotelOut, RoomOut, RoomWithHotel
from typing import List, Optional


class HotelService:

    def list_hotels(self, db: Session) -> List[HotelOut]:
        hotels = hotel_repository.get_all(db)
        return [HotelOut.model_validate(h) for h in hotels]

    def get_hotel(self, db: Session, hotel_id: int) -> HotelOut:
        hotel = hotel_repository.get_by_id(db, hotel_id)
        if not hotel:
            raise HTTPException(status_code=404, detail="Hotel not found")
        return HotelOut.model_validate(hotel)

    def get_rooms(self, db: Session, hotel_id: int) -> List[RoomWithHotel]:
        self.get_hotel(db, hotel_id)  # validate hotel exists
        rooms = hotel_repository.get_rooms(db, hotel_id)
        return [RoomWithHotel.model_validate(r) for r in rooms]

    def get_room(self, db: Session, room_id: int) -> RoomWithHotel:
        room = hotel_repository.get_room_by_id(db, room_id)
        if not room:
            raise HTTPException(status_code=404, detail="Room not found")
        return RoomWithHotel.model_validate(room)


hotel_service = HotelService()
