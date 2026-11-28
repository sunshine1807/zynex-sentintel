"""FastAPI application entry-point."""

from __future__ import annotations

import logging
import os
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.db.database import init_db, SessionLocal
from app.db.models import Company, Article, Setting, Watchlist
from app.seed.companies import SEED_COMPANIES
from app.seed.articles import SEED_ARTICLES
from app.api.routes import router, run_analysis_pipeline

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")
logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Lifespan (startup / shutdown)
# ---------------------------------------------------------------------------

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Run startup tasks before the app begins serving requests."""
    logger.info("Running startup tasks …")

    # 1. Create tables
    init_db()
    logger.info("Database tables ensured.")

    db = SessionLocal()
    try:
        # 2. Seed companies if empty
        if db.query(Company).count() == 0:
            logger.info("Seeding companies …")
            for data in SEED_COMPANIES:
                db.add(Company(**data))
            db.commit()
            logger.info(f"Seeded {len(SEED_COMPANIES)} companies.")

            # Add first 5 companies to watchlist by default for demo
            companies = db.query(Company).order_by(Company.id).limit(5).all()
            for c in companies:
                db.add(Watchlist(company_id=c.id))
            db.commit()
            logger.info("Added first 5 companies to watchlist for demo.")

        # 3. Default settings
        if not db.query(Setting).filter(Setting.key == "alert_threshold").first():
            db.add(Setting(key="alert_threshold", value="60"))
            db.commit()
            logger.info("Default alert_threshold set to 60.")

        # 4. Seed articles if empty
        if db.query(Article).count() == 0:
            logger.info("Seeding demo articles and running analysis pipeline …")
            for idx, data in enumerate(SEED_ARTICLES, 1):
                article = Article(
                    title=data["title"],
                    content=data["content"],
                    source_name=data.get("source_name"),
                    source_url=data.get("source_url"),
                    is_demo=data.get("is_demo", True),
                    content_hash=data["content_hash"],
                )
                db.add(article)
                db.commit()
                db.refresh(article)

                # Run full pipeline (sentiment + matching + scoring + alerts)
                run_analysis_pipeline(db, article)
                logger.info(f"  [{idx}/{len(SEED_ARTICLES)}] Analyzed: {article.title[:60]}…")

            logger.info("Demo article seeding complete.")

    except Exception:
        logger.exception("Error during startup seeding.")
        db.rollback()
    finally:
        db.close()

    logger.info("Startup complete — ready to serve.")
    yield
    logger.info("Shutting down.")


# ---------------------------------------------------------------------------
# App
# ---------------------------------------------------------------------------

app = FastAPI(
    title="AI News & Stock Market Risk Alert System",
    description="Analyze financial news for sentiment and company-specific risk.",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS — allow all origins for development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# API routes
app.include_router(router)

# Serve frontend build if it exists
_frontend_dist = os.path.join(os.path.dirname(os.path.dirname(__file__)), "..", "frontend", "dist")
if os.path.isdir(_frontend_dist):
    app.mount("/", StaticFiles(directory=_frontend_dist, html=True), name="frontend")
