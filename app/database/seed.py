"""Seed the database with 5 hotels and 10 rooms each."""
import json
from sqlalchemy.orm import Session
from app.models.models import Hotel, Room, RoomType


HOTELS = [
    {
        "id": 1,
        "name": "The Grand Azure",
        "location": "Mumbai, Maharashtra",
        "description": "Nestled in the heart of Mumbai, The Grand Azure offers breathtaking sea views, world-class dining, and unrivalled luxury that redefines the art of hospitality.",
        "star_rating": 5,
        "amenities": json.dumps(["Infinity Pool", "Spa & Wellness", "Fine Dining", "Rooftop Bar", "Gym", "Business Centre", "Valet Parking", "Concierge"]),
        "image_url": "https://images.unsplash.com/photo-1566073771259-6a8506099945?w=800&q=80",
    },
    {
        "id": 2,
        "name": "Royal Heritage Palace",
        "location": "Jaipur, Rajasthan",
        "description": "Experience the grandeur of Rajasthan royalty in a restored 18th-century palace. Every corner tells a story of opulence, culture, and timeless elegance.",
        "star_rating": 5,
        "amenities": json.dumps(["Heritage Pool", "Ayurvedic Spa", "Rajasthani Cuisine", "Cultural Shows", "Elephant Rides", "Royal Garden", "Butler Service"]),
        "image_url": "https://images.unsplash.com/photo-1578683010236-d716f9a3f461?w=800&q=80",
    },
    {
        "id": 3,
        "name": "Serenity Hills Resort",
        "location": "Manali, Himachal Pradesh",
        "description": "Perched at 7,000 feet in the Himalayas, Serenity Hills is your perfect mountain escape. Wake up to snow-capped peaks and alpine meadows every morning.",
        "star_rating": 4,
        "amenities": json.dumps(["Mountain View Rooms", "Bonfire Nights", "Trekking Guides", "Ski Rentals", "Hot Spring Tub", "Café Lounge", "Helipad"]),
        "image_url": "https://images.unsplash.com/photo-1571896349842-33c89424de2d?w=800&q=80",
    },
    {
        "id": 4,
        "name": "Coastal Breeze Inn",
        "location": "Goa, India",
        "description": "Just steps from the golden sands of North Goa, Coastal Breeze Inn blends laid-back beach vibes with modern comfort for an unforgettable tropical getaway.",
        "star_rating": 4,
        "amenities": json.dumps(["Private Beach Access", "Water Sports", "Beach Bar", "Pool", "Sunbed Lounge", "Live Music", "Water Scooter Rental"]),
        "image_url": "https://images.unsplash.com/photo-1520250497591-112f2f40a3f4?w=800&q=80",
    },
    {
        "id": 5,
        "name": "Metro Business Suites",
        "location": "Bengaluru, Karnataka",
        "description": "The smart choice for corporate travellers in India's Silicon Valley. Metro Business Suites offers cutting-edge facilities, high-speed connectivity, and seamless comfort.",
        "star_rating": 4,
        "amenities": json.dumps(["High-Speed WiFi", "Conference Rooms", "Airport Shuttle", "Rooftop Restaurant", "Fitness Centre", "Laundry", "Co-working Space"]),
        "image_url": "https://images.unsplash.com/photo-1564501049412-61c2a3083791?w=800&q=80",
    },
]


def _make_rooms(hotel_id: int, base_price: float):
    rooms = []
    configs = [
        # (room_number, type, price_mult, capacity, description)
        ("101", RoomType.STANDARD, 1.0,   2, "Cosy standard room with city view and modern amenities."),
        ("102", RoomType.STANDARD, 1.0,   2, "Bright and airy standard room with queen bed."),
        ("103", RoomType.STANDARD, 1.05,  2, "Standard room on upper floor with partial view."),
        ("201", RoomType.DELUXE,   1.5,   2, "Spacious deluxe room with premium furnishings and garden view."),
        ("202", RoomType.DELUXE,   1.5,   3, "Deluxe double room ideal for families or colleagues."),
        ("203", RoomType.DELUXE,   1.6,   2, "Corner deluxe room flooded with natural light."),
        ("301", RoomType.SUITE,    2.5,   4, "Luxurious suite with separate living area, jacuzzi and panoramic view."),
        ("302", RoomType.SUITE,    2.5,   2, "Romantic suite with king bed and private balcony."),
        ("401", RoomType.SUITE,    3.0,   6, "Presidential suite — the pinnacle of luxury with butler service."),
        ("402", RoomType.DELUXE,   1.55,  3, "Deluxe triple room perfect for small groups."),
    ]
    amenity_map = {
        RoomType.STANDARD: json.dumps(["Air Conditioning", "Free WiFi", "Flat-Screen TV", "Tea/Coffee Maker", "En-suite Bathroom"]),
        RoomType.DELUXE:   json.dumps(["Air Conditioning", "Free WiFi", "Smart TV", "Mini Bar", "Sitting Area", "Rainfall Shower", "Bathrobe & Slippers"]),
        RoomType.SUITE:    json.dumps(["Air Conditioning", "Free WiFi", "Smart TV", "Mini Bar", "Jacuzzi", "Living Room", "Kitchenette", "Butler Service", "Complimentary Breakfast"]),
    }
    image_map = {
        RoomType.STANDARD: "https://images.unsplash.com/photo-1631049307264-da0ec9d70304?w=600&q=80",
        RoomType.DELUXE:   "https://images.unsplash.com/photo-1591088398332-8a7791972843?w=600&q=80",
        RoomType.SUITE:    "https://images.unsplash.com/photo-1582719478250-c89cae4dc85b?w=600&q=80",
    }
    for number, rtype, mult, cap, desc in configs:
        rooms.append(Room(
            hotel_id=hotel_id,
            room_number=number,
            room_type=rtype,
            price_per_night=round(base_price * mult, 2),
            capacity=cap,
            description=desc,
            amenities=amenity_map[rtype],
            image_url=image_map[rtype],
        ))
    return rooms


BASE_PRICES = {1: 8000, 2: 9000, 3: 5500, 4: 6000, 5: 4500}


def seed_database(db: Session):
    """Seed hotels and rooms if not already present."""
    if db.query(Hotel).count() > 0:
        return  # Already seeded

    for data in HOTELS:
        hotel = Hotel(**data)
        db.add(hotel)
        db.flush()  # get the id
        for room in _make_rooms(hotel.id, BASE_PRICES[hotel.id]):
            db.add(room)

    db.commit()
    print("✅ Database seeded with 5 hotels and 50 rooms.")
