"""
HTML page route tests.
Verifies that every page returns HTTP 200 with valid HTML content.
No auth required for most pages; dashboard is accessible but shows login prompt.
"""
import pytest


class TestPublicPages:

    def test_home_page_returns_200(self, client):
        """Positive: home page loads."""
        r = client.get("/")
        assert r.status_code == 200
        assert "text/html" in r.headers["content-type"]

    def test_home_page_contains_brand(self, client):
        """Positive: home page contains SmartHotel branding."""
        r = client.get("/")
        assert "SmartHotel" in r.text

    def test_home_page_lists_hotels(self, client):
        """Positive: home page renders hotel cards (hotel names appear)."""
        r = client.get("/")
        assert "Grand Azure" in r.text

    def test_hotels_listing_page_returns_200(self, client):
        """Positive: /hotels-page loads."""
        r = client.get("/hotels-page")
        assert r.status_code == 200
        assert "text/html" in r.headers["content-type"]

    def test_hotels_page_shows_all_5_hotels(self, client):
        """Positive: hotels page renders all 5 hotel names."""
        r = client.get("/hotels-page")
        for name in ["Grand Azure", "Royal Heritage", "Serenity Hills", "Coastal Breeze", "Metro Business"]:
            assert name in r.text, f"'{name}' not found on hotels page"

    def test_hotel_detail_page_returns_200(self, client):
        """Positive: hotel detail for id=1 loads."""
        r = client.get("/hotel/1")
        assert r.status_code == 200

    def test_hotel_detail_page_shows_hotel_name(self, client):
        """Positive: hotel detail page renders the correct hotel name."""
        r = client.get("/hotel/2")
        assert "Royal Heritage" in r.text

    def test_hotel_detail_all_5_hotels(self, client):
        """Positive: all 5 hotel detail pages return 200."""
        for hid in range(1, 6):
            r = client.get(f"/hotel/{hid}")
            assert r.status_code == 200, f"Hotel {hid} detail page returned {r.status_code}"

    def test_hotel_detail_nonexistent_hotel_returns_404(self, client):
        """Negative: non-existent hotel page → 404 (test client doesn't send text/html Accept)."""
        r = client.get("/hotel/999")
        assert r.status_code == 404

    def test_room_detail_page_returns_200(self, client):
        """Positive: room detail for id=1 loads."""
        r = client.get("/room/1")
        assert r.status_code == 200

    def test_room_detail_shows_room_type(self, client):
        """Positive: room detail page renders room type value in badge."""
        r = client.get("/room/1")
        # The badge renders room_type.value explicitly
        assert any(t in r.text for t in ("Standard", "Deluxe", "Suite"))

    def test_room_detail_nonexistent_room_returns_404(self, client):
        """Negative: room 9999 → 404."""
        r = client.get("/room/9999")
        assert r.status_code == 404

    def test_booking_page_returns_200(self, client):
        """Positive: booking page for room 1 loads."""
        r = client.get("/booking/1")
        assert r.status_code == 200

    def test_booking_page_contains_confirm_button(self, client):
        """Positive: booking page has the Confirm & Pay button."""
        r = client.get("/booking/1")
        assert "Confirm" in r.text

    def test_booking_page_nonexistent_room_returns_404(self, client):
        """Negative: booking page for room 9999 → 404."""
        r = client.get("/booking/9999")
        assert r.status_code == 404

    def test_dashboard_page_returns_200(self, client):
        """Positive: dashboard page loads (shows login prompt if unauthenticated)."""
        r = client.get("/dashboard")
        assert r.status_code == 200

    def test_dashboard_shows_login_prompt_when_not_authenticated(self, fresh_client):
        """Positive: unauthenticated dashboard (fresh client, no cookies) shows login prompt."""
        r = fresh_client.get("/dashboard")
        assert "login" in r.text.lower()

    def test_login_page_returns_200(self, client):
        """Positive: login page loads."""
        r = client.get("/login-page")
        assert r.status_code == 200

    def test_login_page_has_form(self, client):
        """Positive: login page contains email and password fields."""
        r = client.get("/login-page")
        assert "email" in r.text.lower()
        assert "password" in r.text.lower()

    def test_register_page_returns_200(self, client):
        """Positive: register page loads."""
        r = client.get("/register-page")
        assert r.status_code == 200

    def test_register_page_has_form(self, client):
        """Positive: register page contains name, email, password fields."""
        r = client.get("/register-page")
        assert "full" in r.text.lower() or "name" in r.text.lower()
        assert "email" in r.text.lower()

    def test_all_pages_use_bootstrap(self, client):
        """Positive: every page loads Bootstrap CSS."""
        pages = ["/", "/hotels-page", "/login-page", "/register-page", "/dashboard"]
        for page in pages:
            r = client.get(page)
            assert "bootstrap" in r.text.lower(), f"Bootstrap not found on {page}"

    def test_navbar_present_on_all_pages(self, client):
        """Positive: navigation bar present on all public pages."""
        pages = ["/", "/hotels-page", "/hotel/1", "/room/1", "/login-page", "/register-page"]
        for page in pages:
            r = client.get(page)
            assert "navbar" in r.text.lower(), f"Navbar missing on {page}"
