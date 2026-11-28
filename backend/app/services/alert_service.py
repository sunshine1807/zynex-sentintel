"""Alert generation service."""

from __future__ import annotations

import logging
from sqlalchemy.orm import Session

from app.db.models import Alert, Watchlist, Setting, Article
from app.services.risk_service import generate_explanation

logger = logging.getLogger(__name__)

DEFAULT_THRESHOLD = 60


def _get_threshold(db: Session) -> int:
    setting = db.query(Setting).filter(Setting.key == "alert_threshold").first()
    if setting:
        try:
            return int(setting.value)
        except (ValueError, TypeError):
            pass
    return DEFAULT_THRESHOLD


def check_and_create_alerts(
    db: Session,
    article_id: int,
    matches: list[dict],
) -> list[Alert]:
    """Create alerts for watched companies when risk exceeds threshold.

    Parameters
    ----------
    db : Session
    article_id : int
    matches : list[dict]
        Each dict must contain: company_id, company_name, ticker,
        attention_score, attention_band, match_confidence,
        and the article's negative_prob.

    Returns
    -------
    list[Alert]
        Newly created Alert rows.
    """
    threshold = _get_threshold(db)

    # Watched company IDs
    watched_ids: set[int] = {
        w.company_id for w in db.query(Watchlist).all()
    }

    # Get article sentiment
    article = db.query(Article).filter(Article.id == article_id).first()
    if not article:
        return []

    new_alerts: list[Alert] = []

    for match in matches:
        company_id = match["company_id"]

        # Must be on watchlist
        if company_id not in watched_ids:
            continue

        # Must be negative sentiment
        if article.sentiment != "negative":
            continue

        # Must meet threshold
        score = match.get("attention_score", 0)
        if score < threshold:
            continue

        # Dedup check
        existing = (
            db.query(Alert)
            .filter(Alert.article_id == article_id, Alert.company_id == company_id)
            .first()
        )
        if existing:
            continue

        explanation = generate_explanation(
            company_name=match["company_name"],
            ticker=match["ticker"],
            negative_prob=article.negative_prob or 0.0,
            match_confidence=match.get("match_confidence", 0.0),
            score=score,
            band=match.get("attention_band", "Low"),
        )

        alert = Alert(
            article_id=article_id,
            company_id=company_id,
            attention_score=score,
            message=explanation,
        )
        db.add(alert)
        new_alerts.append(alert)

    if new_alerts:
        db.commit()
        for a in new_alerts:
            db.refresh(a)

    return new_alerts
