"""
Payment endpoint tests.
Room assignments (no overlap with booking tests):
  test_payment_success        : room 30, days 170–173
  test_payment_idempotent     : room 31, days 175–178
  test_payment_wrong_user     : room 32, days 180–183
  test_payment_methods        : room 33, days 185–188
  test_txn_unique             : rooms 34 & 35, days 190–193
"""
import pytest
from tests.conftest import future_date


def _make_booking(client, headers, room_id, start, end):
    """Helper: create a confirmed booking and return its ID."""
    r = client.post("/book", headers=headers, json={
        "room_id": room_id,
        "check_in": future_date(start),
        "check_out": future_date(end),
        "guests": 1,
    })
    assert r.status_code == 201, r.text
    return r.json()["id"]


class TestProcessPayment:

    def test_payment_success_returns_201(self, client, auth_headers):
        """Positive: pay for a confirmed booking → 201 with transaction_id."""
        bid = _make_booking(client, auth_headers, 30, 170, 173)
        r = client.post("/payment", headers=auth_headers, json={
            "booking_id": bid,
            "payment_method": "Credit Card",
        })
        assert r.status_code == 201
        data = r.json()
        assert "transaction_id" in data
        assert data["transaction_id"].startswith("TXN-")
        assert data["status"] == "paid"
        assert data["amount"] > 0

    def test_payment_amount_matches_booking_total(self, client, auth_headers):
        """Positive: payment amount equals booking total_amount."""
        bid = _make_booking(client, auth_headers, 31, 175, 178)
        booking_total = client.get("/bookings", headers=auth_headers).json()
        # find the booking
        booking = next(b for b in booking_total if b["id"] == bid)
        pay_r = client.post("/payment", headers=auth_headers, json={
            "booking_id": bid, "payment_method": "UPI",
        })
        assert pay_r.status_code == 201
        assert pay_r.json()["amount"] == booking["total_amount"]

    def test_payment_idempotent_returns_existing_record(self, client, auth_headers):
        """Edge: paying the same booking twice returns the same payment record."""
        bid = _make_booking(client, auth_headers, 32, 180, 183)
        r1 = client.post("/payment", headers=auth_headers, json={
            "booking_id": bid, "payment_method": "Debit Card",
        })
        r2 = client.post("/payment", headers=auth_headers, json={
            "booking_id": bid, "payment_method": "Net Banking",  # method ignored on 2nd call
        })
        assert r1.status_code == 201
        assert r2.status_code == 201
        assert r1.json()["transaction_id"] == r2.json()["transaction_id"]

    def test_payment_unauthenticated_returns_401(self, fresh_client):
        """Negative: no auth token → 401 (fresh client with no cookies)."""
        r = fresh_client.post("/payment", json={"booking_id": 1, "payment_method": "UPI"})
        assert r.status_code == 401

    def test_payment_nonexistent_booking_returns_404(self, client, auth_headers):
        """Negative: booking id 99999 → 404."""
        r = client.post("/payment", headers=auth_headers, json={
            "booking_id": 99999, "payment_method": "UPI",
        })
        assert r.status_code == 404

    def test_payment_wrong_user_returns_403(
        self, client, auth_headers, second_user_headers
    ):
        """Negative: user B attempts to pay for user A's booking → 403."""
        bid = _make_booking(client, auth_headers, 33, 185, 188)
        r = client.post("/payment", headers=second_user_headers, json={
            "booking_id": bid, "payment_method": "UPI",
        })
        assert r.status_code == 403

    def test_payment_all_methods_accepted(self, client, auth_headers):
        """Positive: all supported payment methods return 201."""
        methods = ["Credit Card", "Debit Card", "Net Banking", "UPI", "Wallet"]
        start = 190
        for i, method in enumerate(methods):
            bid = _make_booking(client, auth_headers, 36 + i, start + i * 5, start + i * 5 + 3)
            r = client.post("/payment", headers=auth_headers, json={
                "booking_id": bid, "payment_method": method,
            })
            assert r.status_code == 201, f"Method {method} failed: {r.text}"

    def test_transaction_ids_are_unique(self, client, auth_headers, second_user_headers):
        """Edge: two separate payments must have different transaction IDs."""
        bid1 = _make_booking(client, auth_headers, 34, 215, 218)
        bid2 = _make_booking(client, second_user_headers, 35, 215, 218)
        r1 = client.post("/payment", headers=auth_headers, json={
            "booking_id": bid1, "payment_method": "UPI",
        })
        r2 = client.post("/payment", headers=second_user_headers, json={
            "booking_id": bid2, "payment_method": "UPI",
        })
        assert r1.json()["transaction_id"] != r2.json()["transaction_id"]


class TestGetPayment:

    def test_get_payment_by_booking_id(self, client, auth_headers):
        """Positive: retrieve an existing payment record."""
        bid = _make_booking(client, auth_headers, 42, 220, 223)
        client.post("/payment", headers=auth_headers, json={
            "booking_id": bid, "payment_method": "Credit Card",
        })
        r = client.get(f"/payment/{bid}", headers=auth_headers)
        assert r.status_code == 200
        assert r.json()["booking_id"] == bid

    def test_get_payment_nonexistent_returns_404(self, client, auth_headers):
        """Negative: no payment for a high booking ID → 404."""
        r = client.get("/payment/99998", headers=auth_headers)
        assert r.status_code == 404

    def test_get_payment_unauthenticated_returns_401(self, fresh_client):
        """Negative: no token → 401 (fresh client with no cookies)."""
        r = fresh_client.get("/payment/1")
        assert r.status_code == 401

    def test_cancel_triggers_refund_status(self, client, auth_headers):
        """Positive: cancel a paid booking → payment status becomes 'refunded'."""
        bid = _make_booking(client, auth_headers, 43, 225, 228)
        client.post("/payment", headers=auth_headers, json={
            "booking_id": bid, "payment_method": "Net Banking",
        })
        client.delete(f"/bookings/{bid}", headers=auth_headers)

        r = client.get(f"/payment/{bid}", headers=auth_headers)
        assert r.status_code == 200
        assert r.json()["status"] == "refunded"
