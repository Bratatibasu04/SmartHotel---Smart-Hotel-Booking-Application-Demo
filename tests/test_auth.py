"""
Authentication tests — register, login, logout, /me
Covers: positive paths, negative paths, and edge cases.
"""
import pytest
from tests.conftest import future_date


# ═══════════════════════════════════════════════════════════════════════════
# REGISTER
# ═══════════════════════════════════════════════════════════════════════════

class TestRegister:

    def test_register_success_returns_201(self, client, unique_email):
        """Positive: valid payload creates user and returns 201."""
        r = client.post("/register", json={
            "full_name": "Alice Smith",
            "email": unique_email,
            "password": "secure99",
        })
        assert r.status_code == 201
        data = r.json()
        assert data["email"] == unique_email
        assert data["full_name"] == "Alice Smith"
        assert "id" in data
        assert "hashed_password" not in data  # password never exposed

    def test_register_with_phone(self, client, unique_email):
        """Positive: optional phone field is stored."""
        r = client.post("/register", json={
            "full_name": "Bob Jones",
            "email": unique_email,
            "password": "secure99",
            "phone": "+91 9876543210",
        })
        assert r.status_code == 201
        assert r.json()["phone"] == "+91 9876543210"

    def test_register_duplicate_email_returns_400(self, client, registered_user):
        """Negative: same e-mail twice → 400 Bad Request."""
        r = client.post("/register", json={
            "full_name": "Duplicate",
            "email": registered_user["email"],
            "password": "secure99",
        })
        assert r.status_code == 400
        assert "already registered" in r.json()["detail"].lower()

    def test_register_password_too_short_returns_422(self, client, unique_email):
        """Negative: password shorter than 6 chars → 422 Unprocessable."""
        r = client.post("/register", json={
            "full_name": "Short",
            "email": unique_email,
            "password": "abc",
        })
        assert r.status_code == 422

    def test_register_invalid_email_format_returns_422(self, client):
        """Negative: malformed email → 422."""
        r = client.post("/register", json={
            "full_name": "Bad Email",
            "email": "not-an-email",
            "password": "secure99",
        })
        assert r.status_code == 422

    def test_register_missing_required_fields_returns_422(self, client):
        """Edge: missing full_name and password → 422."""
        r = client.post("/register", json={"email": "x@x.com"})
        assert r.status_code == 422

    def test_register_empty_full_name(self, client, unique_email):
        """Edge: empty string full_name — accepted by model (no min_length set)."""
        r = client.post("/register", json={
            "full_name": "",
            "email": unique_email,
            "password": "secure99",
        })
        # Model has no min_length on full_name; application allows it
        assert r.status_code in (201, 422)


# ═══════════════════════════════════════════════════════════════════════════
# LOGIN
# ═══════════════════════════════════════════════════════════════════════════

class TestLogin:

    def test_login_success_returns_token(self, client, registered_user):
        """Positive: correct credentials return token + user object."""
        r = client.post("/login", json={
            "email": registered_user["email"],
            "password": registered_user["password"],
        })
        assert r.status_code == 200
        data = r.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"
        assert data["user"]["email"] == registered_user["email"]

    def test_login_sets_httponly_cookie(self, client, registered_user):
        """Positive: login response sets access_token cookie."""
        r = client.post("/login", json={
            "email": registered_user["email"],
            "password": registered_user["password"],
        })
        assert r.status_code == 200
        assert "access_token" in r.cookies

    def test_login_wrong_password_returns_401(self, client, registered_user):
        """Negative: wrong password → 401 Unauthorized."""
        r = client.post("/login", json={
            "email": registered_user["email"],
            "password": "wrongpassword",
        })
        assert r.status_code == 401
        assert "invalid" in r.json()["detail"].lower()

    def test_login_nonexistent_email_returns_401(self, client):
        """Negative: email that was never registered → 401."""
        r = client.post("/login", json={
            "email": "nobody@nowhere.com",
            "password": "secure99",
        })
        assert r.status_code == 401

    def test_login_invalid_email_format_returns_422(self, client):
        """Negative: malformed email in login body → 422."""
        r = client.post("/login", json={"email": "bad", "password": "abc"})
        assert r.status_code == 422

    def test_login_missing_password_returns_422(self, client, unique_email):
        """Edge: password field absent → 422."""
        r = client.post("/login", json={"email": unique_email})
        assert r.status_code == 422


# ═══════════════════════════════════════════════════════════════════════════
# LOGOUT
# ═══════════════════════════════════════════════════════════════════════════

class TestLogout:

    def test_logout_returns_200(self, client):
        """Positive: logout always succeeds (even when not logged in)."""
        r = client.post("/logout")
        assert r.status_code == 200
        assert "logged out" in r.json()["message"].lower()


# ═══════════════════════════════════════════════════════════════════════════
# /me  (current user profile)
# ═══════════════════════════════════════════════════════════════════════════

class TestGetMe:

    def test_get_me_authenticated(self, client, registered_user, auth_headers):
        """Positive: valid token returns user profile."""
        r = client.get("/me", headers=auth_headers)
        assert r.status_code == 200
        assert r.json()["email"] == registered_user["email"]

    def test_get_me_no_token_returns_401(self, fresh_client):
        """Negative: no token at all → 401 (uses fresh client with no cookies)."""
        r = fresh_client.get("/me")
        assert r.status_code == 401

    def test_get_me_invalid_token_returns_401(self, fresh_client):
        """Negative: garbage token → 401."""
        r = fresh_client.get("/me", headers={"Authorization": "Bearer this.is.fake"})
        assert r.status_code == 401

    def test_get_me_malformed_header_returns_401(self, fresh_client):
        """Edge: Authorization header without 'Bearer' prefix → 401."""
        r = fresh_client.get("/me", headers={"Authorization": "Token somethingelse"})
        assert r.status_code == 401
