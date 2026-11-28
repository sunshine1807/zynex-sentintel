"""Shared test fixtures — in-memory SQLite database, seeded companies, watchlist, settings."""

import os
import sys
import pytest

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Ensure the backend package is importable
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from app.db.database import Base, get_db
from app.db.models import Company, Watchlist, Setting
from app.main import app

from fastapi.testclient import TestClient

# ---------------------------------------------------------------------------
# Engine & session factory (file-based SQLite so the same DB survives across
# requests within a single test module).
# ---------------------------------------------------------------------------

TEST_DB_URL = "sqlite:///./test.db"
engine = create_engine(TEST_DB_URL, connect_args={"check_same_thread": False})
TestSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    db = TestSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db

# ---------------------------------------------------------------------------
# Seed data used across tests
# ---------------------------------------------------------------------------

SEED_COMPANIES = [
    {"name": "Apple", "ticker": "AAPL", "sector": "Technology", "exchange": "NASDAQ",
     "aliases": ["Apple Inc", "Apple Inc."]},
    {"name": "Microsoft", "ticker": "MSFT", "sector": "Technology", "exchange": "NASDAQ",
     "aliases": ["Microsoft Corporation", "Microsoft Corp"]},
    {"name": "NVIDIA", "ticker": "NVDA", "sector": "Technology", "exchange": "NASDAQ",
     "aliases": ["NVIDIA Corporation", "NVIDIA Corp"]},
    {"name": "Tesla", "ticker": "TSLA", "sector": "Automotive/Energy", "exchange": "NASDAQ",
     "aliases": ["Tesla Inc", "Tesla Motors"]},
    {"name": "Amazon", "ticker": "AMZN", "sector": "E-Commerce/Cloud", "exchange": "NASDAQ",
     "aliases": ["Amazon.com", "Amazon Inc"]},
    {"name": "Alphabet", "ticker": "GOOGL", "sector": "Technology", "exchange": "NASDAQ",
     "aliases": ["Google", "Alphabet Inc", "GOOG"]},
    {"name": "Meta", "ticker": "META", "sector": "Technology", "exchange": "NASDAQ",
     "aliases": ["Meta Platforms", "Facebook", "Meta Platforms Inc"]},
    {"name": "JPMorgan Chase", "ticker": "JPM", "sector": "Financial Services", "exchange": "NYSE",
     "aliases": ["JPMorgan", "JP Morgan", "JPMorgan Chase & Co"]},
    {"name": "Johnson & Johnson", "ticker": "JNJ", "sector": "Healthcare", "exchange": "NYSE",
     "aliases": ["J&J"]},
    {"name": "Bank of America", "ticker": "BAC", "sector": "Financial Services", "exchange": "NYSE",
     "aliases": ["BofA", "Bank of America Corp"]},
]


# ---------------------------------------------------------------------------
# Module-scoped fixture — creates tables, seeds companies & watchlist & settings
# ---------------------------------------------------------------------------

@pytest.fixture(scope="module", autouse=True)
def setup_database():
    """Create all tables, seed companies, add watchlist entries, set threshold."""
    # Create tables
    Base.metadata.create_all(bind=engine)

    db = TestSessionLocal()
    try:
        # Only seed if companies table is empty (idempotent across modules)
        if db.query(Company).count() == 0:
            for data in SEED_COMPANIES:
                db.add(Company(**data))
            db.commit()

            # Add first 5 companies to watchlist (Apple, Microsoft, NVIDIA, Tesla, Amazon)
            companies = db.query(Company).order_by(Company.id).limit(5).all()
            for c in companies:
                db.add(Watchlist(company_id=c.id))
            db.commit()

            # Set alert threshold to 60
            db.add(Setting(key="alert_threshold", value="60"))
            db.commit()
    finally:
        db.close()

    yield

    # Teardown — drop all tables and remove test db file
    Base.metadata.drop_all(bind=engine)
    engine.dispose()
    if os.path.exists("./test.db"):
        os.remove("./test.db")


@pytest.fixture(scope="module")
def client():
    """Provide a TestClient bound to the app with DB overrides."""
    with TestClient(app, raise_server_exceptions=False) as c:
        yield c


@pytest.fixture()
def db_session():
    """Provide a raw DB session for direct queries in tests."""
    db = TestSessionLocal()
    try:
        yield db
    finally:
        db.close()
