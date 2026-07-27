"""
Shared pytest fixtures for all test modules.
Uses a separate SQLite test database so the real smarthotel.db is never touched.
"""
import os
import uuid
import pytest
from datetime import datetime, timedelta
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from fastapi.testclient import TestClient

# ── Test database setup ────────────────────────────────────────────────────
TEST_DB_PATH = "test_smarthotel.db"
TEST_DATABASE_URL = f"sqlite:///./{TEST_DB_PATH}"

engine = create_engine(TEST_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSession = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Import AFTER engine is ready so the app can be patched
from app.database.db import Base, get_db          # noqa: E402
from app.main import app                            # noqa: E402
from app.database.seed import seed_database         # noqa: E402

# Override get_db for every request in tests
def override_get_db():
    db = TestingSession()
    try:
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

# Create schema + seed hotels/rooms once before any test module is collected
Base.metadata.create_all(bind=engine)
_seed_db = TestingSession()
seed_database(_seed_db)
_seed_db.close()


# ── Session-scoped client (shared across all tests) ───────────────────────
@pytest.fixture(scope="session")
def client():
    """One TestClient shared across the whole test session."""
    with TestClient(app, raise_server_exceptions=False) as c:
        yield c


# ── Fresh client (no cookies — for unauthenticated tests) ─────────────────
@pytest.fixture
def fresh_client():
    """A brand-new TestClient with no cookies for each unauthenticated test."""
    with TestClient(app, raise_server_exceptions=False) as c:
        yield c


# ── Helper fixtures ────────────────────────────────────────────────────────
@pytest.fixture
def unique_email():
    return f"u{uuid.uuid4().hex[:10]}@test.com"


@pytest.fixture
def registered_user(client, unique_email):
    """Register a fresh user and return its data + plain password."""
    r = client.post("/register", json={
        "full_name": "Test User",
        "email": unique_email,
        "password": "Pass1234",
    })
    assert r.status_code == 201, r.text
    data = r.json()
    data["password"] = "Pass1234"
    return data


@pytest.fixture
def auth_headers(client, registered_user):
    """Bearer token headers for an authenticated request."""
    r = client.post("/login", json={
        "email": registered_user["email"],
        "password": registered_user["password"],
    })
    assert r.status_code == 200, r.text
    token = r.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def second_user_headers(client):
    """A separate user's auth headers (for ownership tests)."""
    email = f"u2{uuid.uuid4().hex[:8]}@test.com"
    client.post("/register", json={"full_name": "Other User", "email": email, "password": "Pass1234"})
    r = client.post("/login", json={"email": email, "password": "Pass1234"})
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


def future_date(offset_days: int) -> str:
    """Return an ISO date string offset_days from today."""
    return str((datetime.utcnow() + timedelta(days=offset_days)).date())


def past_date(offset_days: int = 2) -> str:
    return str((datetime.utcnow() - timedelta(days=offset_days)).date())


# ── Teardown: remove test DB after all tests finish ───────────────────────
def pytest_sessionfinish(session, exitstatus):
    engine.dispose()
    if os.path.exists(TEST_DB_PATH):
        try:
            os.remove(TEST_DB_PATH)
        except OSError:
            pass
