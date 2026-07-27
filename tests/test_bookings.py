"""
Availability, Booking creation, listing, and cancellation tests.
Room assignment (to avoid cross-test conflicts):
  Availability tests  : any room (no booking made)
  Basic booking       : room 1   (days 60–63)
  Total calc          : room 2   (days 65–67, 2 nights)
  Unauthenticated     : room 3   (no booking made)
  Past date           : room 3   (rejected, no DB write)
  Invalid range       : room 3   (rejected, no DB write)
  Over capacity       : room 1   (Standard, cap=2, try guests=5 → rejected)
  Double booking      : room 10  (days 80–83, two users)
  Adjacent booking    : room 11  (days 90–93 then 93–96)
  Cancelled rebook    : room 12  (days 100–103)
  Cancel tests        : room 13  (days 110–113)
  Not-owner cancel    : room 14  (days 120–123)
"""
import pytest
from tests.conftest import future_date, past_date


# ═══════════════════════════════════════════════════════════════════════════
# AVAILABILITY  GET /availability
# ═══════════════════════════════════════════════════════════════════════════

class TestAvailability:

    def test_availability_returns_200(self, client):
        """Positive: valid future dates always return 200."""
        r = client.get("/availability", params={
            "check_in": future_date(5),
            "check_out": future_date(8),
        })
        assert r.status_code == 200

    def test_availability_returns_all_50_rooms_when_nothing_booked(self, client):
        """Positive: no bookings yet → all 50 rooms available."""
        r = client.get("/availability", params={
            "check_in": future_date(200),
            "check_out": future_date(203),
        })
        assert r.status_code == 200
        assert len(r.json()) == 50

    def test_availability_filter_by_hotel(self, client):
        """Positive: filter by hotel_id returns only that hotel's rooms."""
        r = client.get("/availability", params={
            "check_in": future_date(210),
            "check_out": future_date(213),
            "hotel_id": 3,
        })
        assert r.status_code == 200
        rooms = r.json()
        assert len(rooms) == 10
        assert all(room["hotel"]["id"] == 3 for room in rooms)

    def test_availability_filter_by_room_type_standard(self, client):
        """Positive: filter by room_type=Standard returns only Standard rooms."""
        r = client.get("/availability", params={
            "check_in": future_date(220),
            "check_out": future_date(223),
            "room_type": "Standard",
        })
        assert r.status_code == 200
        rooms = r.json()
        assert len(rooms) > 0
        assert all(room["room_type"] == "Standard" for room in rooms)

    def test_availability_filter_by_room_type_suite(self, client):
        """Positive: filter by room_type=Suite returns only Suite rooms."""
        r = client.get("/availability", params={
            "check_in": future_date(225),
            "check_out": future_date(228),
            "room_type": "Suite",
        })
        rooms = r.json()
        assert all(room["room_type"] == "Suite" for room in rooms)

    def test_availability_decreases_after_booking(self, client, auth_headers):
        """Positive: booked room no longer appears in availability results."""
        ci, co = future_date(230), future_date(233)
        # Book room 20
        client.post("/book", headers=auth_headers, json={
            "room_id": 20, "check_in": ci, "check_out": co, "guests": 1,
        })
        r = client.get("/availability", params={"check_in": ci, "check_out": co})
        room_ids = [room["id"] for room in r.json()]
        assert 20 not in room_ids

    def test_availability_past_checkin_returns_400(self, client):
        """Negative: check-in in the past → 400."""
        r = client.get("/availability", params={
            "check_in": past_date(3),
            "check_out": future_date(2),
        })
        assert r.status_code == 400

    def test_availability_checkout_before_checkin_returns_400(self, client):
        """Negative: checkout < check-in → 400."""
        r = client.get("/availability", params={
            "check_in": future_date(10),
            "check_out": future_date(7),
        })
        assert r.status_code == 400

    def test_availability_same_day_returns_400(self, client):
        """Edge: check-in == check-out → 400."""
        same = future_date(5)
        r = client.get("/availability", params={"check_in": same, "check_out": same})
        assert r.status_code == 400

    def test_availability_invalid_date_format_returns_400(self, client):
        """Negative: date in wrong format → 400."""
        r = client.get("/availability", params={
            "check_in": "22-07-2027",
            "check_out": "25-07-2027",
        })
        assert r.status_code == 400


# ═══════════════════════════════════════════════════════════════════════════
# CREATE BOOKING  POST /book
# ═══════════════════════════════════════════════════════════════════════════

class TestCreateBooking:

    def test_create_booking_success(self, client, auth_headers):
        """Positive: authenticated user books an available room."""
        r = client.post("/book", headers=auth_headers, json={
            "room_id": 1,
            "check_in": future_date(60),
            "check_out": future_date(63),
            "guests": 1,
        })
        assert r.status_code == 201
        data = r.json()
        assert data["status"] == "confirmed"
        assert data["room"]["id"] == 1
        assert data["total_amount"] > 0

    def test_create_booking_calculates_total_correctly(self, client, auth_headers):
        """Positive: 2 nights × room price = total_amount."""
        # Room 2 is Standard for hotel 1, price = 8000/night
        price_per_night = client.get("/rooms/2").json()["price_per_night"]
        r = client.post("/book", headers=auth_headers, json={
            "room_id": 2,
            "check_in": future_date(65),
            "check_out": future_date(67),  # exactly 2 nights
            "guests": 1,
        })
        assert r.status_code == 201
        assert r.json()["total_amount"] == round(2 * price_per_night, 2)

    def test_create_booking_with_special_requests(self, client, auth_headers):
        """Positive: special_requests field is stored."""
        r = client.post("/book", headers=auth_headers, json={
            "room_id": 3,
            "check_in": future_date(68),
            "check_out": future_date(71),
            "guests": 1,
            "special_requests": "Extra pillows please",
        })
        assert r.status_code == 201
        assert r.json()["special_requests"] == "Extra pillows please"

    def test_create_booking_unauthenticated_returns_401(self, fresh_client):
        """Negative: no auth token → 401 (fresh client has no cookies)."""
        r = fresh_client.post("/book", json={
            "room_id": 6,
            "check_in": future_date(60),
            "check_out": future_date(63),
            "guests": 1,
        })
        assert r.status_code == 401

    def test_create_booking_past_checkin_returns_400(self, client, auth_headers):
        """Negative: check-in in the past → 400."""
        r = client.post("/book", headers=auth_headers, json={
            "room_id": 4,
            "check_in": past_date(3),
            "check_out": future_date(2),
            "guests": 1,
        })
        assert r.status_code == 400
        assert "past" in r.json()["detail"].lower()

    def test_create_booking_checkout_before_checkin_returns_400(self, client, auth_headers):
        """Negative: check-out before check-in → 400."""
        r = client.post("/book", headers=auth_headers, json={
            "room_id": 4,
            "check_in": future_date(15),
            "check_out": future_date(10),
            "guests": 1,
        })
        assert r.status_code == 400

    def test_create_booking_same_checkin_checkout_returns_400(self, client, auth_headers):
        """Edge: zero-night booking (check-in == check-out) → 400."""
        same = future_date(20)
        r = client.post("/book", headers=auth_headers, json={
            "room_id": 4,
            "check_in": same,
            "check_out": same,
            "guests": 1,
        })
        assert r.status_code == 400

    def test_create_booking_nonexistent_room_returns_404(self, client, auth_headers):
        """Negative: room_id 9999 does not exist → 404."""
        r = client.post("/book", headers=auth_headers, json={
            "room_id": 9999,
            "check_in": future_date(25),
            "check_out": future_date(28),
            "guests": 1,
        })
        assert r.status_code == 404

    def test_create_booking_exceeds_capacity_returns_400(self, client, auth_headers):
        """Negative: guests > room capacity → 400."""
        # Room 1 is Standard with capacity 2; request 5 guests
        r = client.post("/book", headers=auth_headers, json={
            "room_id": 1,
            "check_in": future_date(30),
            "check_out": future_date(33),
            "guests": 5,
        })
        assert r.status_code == 400
        assert "capacity" in r.json()["detail"].lower()

    def test_create_booking_invalid_date_format_returns_400(self, client, auth_headers):
        """Negative: wrong date format → 400."""
        r = client.post("/book", headers=auth_headers, json={
            "room_id": 4,
            "check_in": "31/12/2027",
            "check_out": "02/01/2028",
            "guests": 1,
        })
        assert r.status_code == 400


# ═══════════════════════════════════════════════════════════════════════════
# DOUBLE BOOKING  (same room, overlapping dates)
# ═══════════════════════════════════════════════════════════════════════════

class TestDoubleBooking:

    def test_double_booking_same_room_same_dates_returns_409(
        self, client, auth_headers, second_user_headers
    ):
        """Negative: two users try to book room 10 on the same dates; second gets 409."""
        payload = {
            "room_id": 10,
            "check_in": future_date(80),
            "check_out": future_date(83),
            "guests": 1,
        }
        r1 = client.post("/book", headers=auth_headers, json=payload)
        assert r1.status_code == 201  # first user succeeds

        r2 = client.post("/book", headers=second_user_headers, json=payload)
        assert r2.status_code == 409  # second user conflicts

    def test_double_booking_partially_overlapping_dates_returns_409(
        self, client, auth_headers, second_user_headers
    ):
        """Edge: partial overlap (days 85–88 vs 87–90) → 409."""
        r1 = client.post("/book", headers=auth_headers, json={
            "room_id": 15, "check_in": future_date(85), "check_out": future_date(88), "guests": 1,
        })
        assert r1.status_code == 201

        r2 = client.post("/book", headers=second_user_headers, json={
            "room_id": 15, "check_in": future_date(87), "check_out": future_date(90), "guests": 1,
        })
        assert r2.status_code == 409

    def test_adjacent_dates_no_conflict(
        self, client, auth_headers, second_user_headers
    ):
        """Edge: checkout of first = check-in of second → allowed (no overlap)."""
        r1 = client.post("/book", headers=auth_headers, json={
            "room_id": 11, "check_in": future_date(90), "check_out": future_date(93), "guests": 1,
        })
        assert r1.status_code == 201

        # Next guest checks in exactly when previous guest checks out — valid
        r2 = client.post("/book", headers=second_user_headers, json={
            "room_id": 11, "check_in": future_date(93), "check_out": future_date(96), "guests": 1,
        })
        assert r2.status_code == 201

    def test_different_rooms_same_dates_no_conflict(
        self, client, auth_headers, second_user_headers
    ):
        """Positive: two bookings on different rooms, same dates → both succeed."""
        r1 = client.post("/book", headers=auth_headers, json={
            "room_id": 16, "check_in": future_date(100), "check_out": future_date(103), "guests": 1,
        })
        r2 = client.post("/book", headers=second_user_headers, json={
            "room_id": 17, "check_in": future_date(100), "check_out": future_date(103), "guests": 1,
        })
        assert r1.status_code == 201
        assert r2.status_code == 201


# ═══════════════════════════════════════════════════════════════════════════
# GET BOOKINGS  GET /bookings
# ═══════════════════════════════════════════════════════════════════════════

class TestGetBookings:

    def test_get_bookings_authenticated(self, client, auth_headers):
        """Positive: authenticated user sees their own bookings."""
        # Create a booking first
        client.post("/book", headers=auth_headers, json={
            "room_id": 18, "check_in": future_date(110), "check_out": future_date(112), "guests": 1,
        })
        r = client.get("/bookings", headers=auth_headers)
        assert r.status_code == 200
        assert isinstance(r.json(), list)
        assert len(r.json()) >= 1

    def test_get_bookings_unauthenticated_returns_401(self, fresh_client):
        """Negative: no token → 401 (fresh client with no cookies)."""
        r = fresh_client.get("/bookings")
        assert r.status_code == 401

    def test_user_sees_only_own_bookings(
        self, client, auth_headers, second_user_headers
    ):
        """Positive: user A's bookings are not visible to user B."""
        # User A makes a booking
        client.post("/book", headers=auth_headers, json={
            "room_id": 19, "check_in": future_date(115),
            "check_out": future_date(117), "guests": 1,
        })
        user_a_bookings = client.get("/bookings", headers=auth_headers).json()
        user_b_bookings = client.get("/bookings", headers=second_user_headers).json()
        user_a_ids = {b["id"] for b in user_a_bookings}
        user_b_ids = {b["id"] for b in user_b_bookings}
        # user B should have no bookings from user A
        assert user_a_ids.isdisjoint(user_b_ids)

    def test_booking_includes_room_and_hotel_details(self, client, auth_headers):
        """Positive: booking response includes nested room + hotel."""
        client.post("/book", headers=auth_headers, json={
            "room_id": 5, "check_in": future_date(118), "check_out": future_date(120), "guests": 1,
        })
        bookings = client.get("/bookings", headers=auth_headers).json()
        recent = bookings[0]
        assert "room" in recent
        assert "hotel" in recent["room"]


# ═══════════════════════════════════════════════════════════════════════════
# CANCEL BOOKING  DELETE /bookings/{id}
# ═══════════════════════════════════════════════════════════════════════════

class TestCancelBooking:

    def _create_booking(self, client, headers, room_id, start_days, end_days):
        r = client.post("/book", headers=headers, json={
            "room_id": room_id,
            "check_in": future_date(start_days),
            "check_out": future_date(end_days),
            "guests": 1,
        })
        assert r.status_code == 201, r.text
        return r.json()["id"]

    def test_cancel_booking_success(self, client, auth_headers):
        """Positive: cancel a confirmed booking → status becomes cancelled."""
        bid = self._create_booking(client, auth_headers, 21, 130, 133)
        r = client.delete(f"/bookings/{bid}", headers=auth_headers)
        assert r.status_code == 200
        assert r.json()["status"] == "cancelled"

    def test_cancel_booking_not_owner_returns_403(
        self, client, auth_headers, second_user_headers
    ):
        """Negative: user B tries to cancel user A's booking → 403."""
        bid = self._create_booking(client, auth_headers, 22, 140, 143)
        r = client.delete(f"/bookings/{bid}", headers=second_user_headers)
        assert r.status_code == 403

    def test_cancel_already_cancelled_booking_returns_400(self, client, auth_headers):
        """Negative: cancel a booking that is already cancelled → 400."""
        bid = self._create_booking(client, auth_headers, 23, 150, 153)
        client.delete(f"/bookings/{bid}", headers=auth_headers)   # first cancel
        r = client.delete(f"/bookings/{bid}", headers=auth_headers)  # second attempt
        assert r.status_code == 400

    def test_cancel_nonexistent_booking_returns_404(self, client, auth_headers):
        """Negative: booking id 99999 does not exist → 404."""
        r = client.delete("/bookings/99999", headers=auth_headers)
        assert r.status_code == 404

    def test_cancel_unauthenticated_returns_401(self, fresh_client):
        """Negative: no token → 401 (fresh client with no cookies)."""
        r = fresh_client.delete("/bookings/1")
        assert r.status_code == 401

    def test_cancelled_room_becomes_available_again(
        self, client, auth_headers, second_user_headers
    ):
        """Edge: after cancellation, the same room/dates can be rebooked."""
        ci, co = future_date(160), future_date(163)
        # User A books room 12
        bid = self._create_booking(client, auth_headers, 12, 160, 163)
        # Verify room 12 is NOT available
        avail = client.get("/availability", params={"check_in": ci, "check_out": co}).json()
        assert 12 not in [r["id"] for r in avail]

        # User A cancels
        client.delete(f"/bookings/{bid}", headers=auth_headers)

        # Now room 12 should be available again
        avail_after = client.get("/availability", params={"check_in": ci, "check_out": co}).json()
        assert 12 in [r["id"] for r in avail_after]

        # User B can now book it
        r2 = client.post("/book", headers=second_user_headers, json={
            "room_id": 12, "check_in": ci, "check_out": co, "guests": 1,
        })
        assert r2.status_code == 201
