"""
Hotel & Room endpoint tests.
Covers: listing, detail, rooms per hotel, edge cases.
"""
import pytest


class TestListHotels:

    def test_returns_200(self, client):
        """Positive: /hotels always returns 200."""
        r = client.get("/hotels")
        assert r.status_code == 200

    def test_returns_exactly_5_hotels(self, client):
        """Positive: seed data has exactly 5 hotels."""
        r = client.get("/hotels")
        assert len(r.json()) == 5

    def test_hotel_fields_present(self, client):
        """Positive: each hotel has required fields."""
        hotels = client.get("/hotels").json()
        required = {"id", "name", "location", "star_rating", "description"}
        for hotel in hotels:
            assert required.issubset(hotel.keys()), f"Missing fields in: {hotel}"

    def test_all_hotels_have_valid_star_rating(self, client):
        """Positive: star_rating is between 1 and 5."""
        hotels = client.get("/hotels").json()
        for h in hotels:
            assert 1 <= h["star_rating"] <= 5

    def test_hotels_have_unique_ids(self, client):
        """Edge: no duplicate hotel IDs."""
        hotels = client.get("/hotels").json()
        ids = [h["id"] for h in hotels]
        assert len(ids) == len(set(ids))


class TestGetHotel:

    def test_get_hotel_1_returns_200(self, client):
        """Positive: hotel id=1 exists."""
        r = client.get("/hotels/1")
        assert r.status_code == 200
        assert r.json()["id"] == 1

    def test_get_hotel_returns_correct_name(self, client):
        """Positive: hotel 1 is 'The Grand Azure'."""
        r = client.get("/hotels/1")
        assert "Grand Azure" in r.json()["name"]

    def test_get_hotel_all_5_hotels(self, client):
        """Positive: every seeded hotel (1–5) returns 200."""
        for hotel_id in range(1, 6):
            r = client.get(f"/hotels/{hotel_id}")
            assert r.status_code == 200, f"Hotel {hotel_id} returned {r.status_code}"

    def test_get_nonexistent_hotel_returns_404(self, client):
        """Negative: hotel id=999 does not exist."""
        r = client.get("/hotels/999")
        assert r.status_code == 404

    def test_get_hotel_id_zero_returns_404(self, client):
        """Edge: id=0 is not a valid hotel."""
        r = client.get("/hotels/0")
        assert r.status_code == 404

    def test_get_hotel_negative_id_returns_422_or_404(self, client):
        """Edge: negative id is invalid."""
        r = client.get("/hotels/-1")
        assert r.status_code in (404, 422)


class TestGetHotelRooms:

    def test_hotel_1_has_10_rooms(self, client):
        """Positive: each hotel has exactly 10 rooms."""
        r = client.get("/hotels/1/rooms")
        assert r.status_code == 200
        assert len(r.json()) == 10

    def test_all_hotels_have_10_rooms(self, client):
        """Positive: all 5 hotels each have 10 rooms."""
        for hotel_id in range(1, 6):
            r = client.get(f"/hotels/{hotel_id}/rooms")
            assert r.status_code == 200
            assert len(r.json()) == 10, f"Hotel {hotel_id} has {len(r.json())} rooms"

    def test_room_fields_present(self, client):
        """Positive: rooms have required fields."""
        rooms = client.get("/hotels/1/rooms").json()
        required = {"id", "room_number", "room_type", "price_per_night", "capacity"}
        for room in rooms:
            assert required.issubset(room.keys())

    def test_hotel_rooms_contain_all_three_types(self, client):
        """Positive: each hotel has Standard, Deluxe, and Suite rooms."""
        rooms = client.get("/hotels/1/rooms").json()
        types = {r["room_type"] for r in rooms}
        assert "Standard" in types
        assert "Deluxe" in types
        assert "Suite" in types

    def test_rooms_nested_hotel_info(self, client):
        """Positive: each room includes its parent hotel's info."""
        rooms = client.get("/hotels/1/rooms").json()
        for room in rooms:
            assert "hotel" in room
            assert room["hotel"]["id"] == 1

    def test_get_rooms_for_nonexistent_hotel_returns_404(self, client):
        """Negative: hotel 999 has no rooms."""
        r = client.get("/hotels/999/rooms")
        assert r.status_code == 404

    def test_rooms_price_is_positive(self, client):
        """Edge: all room prices must be > 0."""
        rooms = client.get("/hotels/1/rooms").json()
        for room in rooms:
            assert room["price_per_night"] > 0

    def test_rooms_capacity_is_at_least_one(self, client):
        """Edge: capacity must be >= 1."""
        rooms = client.get("/hotels/1/rooms").json()
        for room in rooms:
            assert room["capacity"] >= 1


class TestGetRoom:

    def test_get_room_valid(self, client):
        """Positive: room id=1 returns 200 with hotel details."""
        r = client.get("/rooms/1")
        assert r.status_code == 200
        data = r.json()
        assert data["id"] == 1
        assert "hotel" in data
        assert data["hotel"]["id"] == 1

    def test_get_room_invalid_returns_404(self, client):
        """Negative: room 9999 does not exist."""
        r = client.get("/rooms/9999")
        assert r.status_code == 404

    def test_get_room_50_is_valid(self, client):
        """Edge: last seeded room (id=50) is accessible."""
        r = client.get("/rooms/50")
        assert r.status_code == 200
