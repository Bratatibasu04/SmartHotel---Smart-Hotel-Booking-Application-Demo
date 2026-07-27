"""Hotel and Room repository: database operations."""
from sqlalchemy.orm import Session, joinedload
from app.models.models import Hotel, Room, RoomType
from typing import Optional, List


class HotelRepository:

    def get_all(self, db: Session) -> List[Hotel]:
        return db.query(Hotel).all()

    def get_by_id(self, db: Session, hotel_id: int) -> Optional[Hotel]:
        return db.query(Hotel).filter(Hotel.id == hotel_id).first()

    def get_rooms(self, db: Session, hotel_id: int) -> List[Room]:
        return (
            db.query(Room)
            .filter(Room.hotel_id == hotel_id)
            .options(joinedload(Room.hotel))
            .all()
        )

    def get_room_by_id(self, db: Session, room_id: int) -> Optional[Room]:
        return (
            db.query(Room)
            .filter(Room.id == room_id)
            .options(joinedload(Room.hotel))
            .first()
        )


hotel_repository = HotelRepository()
