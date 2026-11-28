"""FastAPI router — all API endpoints."""

from __future__ import annotations

import hashlib
import logging
from datetime import datetime, timezone
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func
from sqlalchemy.orm import Session, joinedload

from app.db.database import get_db
from app.db.models import (
    Article, ArticleCompanyMatch, Company, Alert, Watchlist, Setting,
)
from app.api.schemas import (
    ArticleCreate, ArticleResponse, MatchResponse, CompanyResponse,
    AlertResponse, AlertUpdate, SettingsUpdate, SettingsResponse,
    DashboardResponse, AnalysisResponse,
)
from app.services.company_matcher import match_companies
from app.services.sentiment_service import SentimentService
from app.services.risk_service import calculate_attention_score, generate_explanation
from app.services.alert_service import check_and_create_alerts

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api")


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _content_hash(title: str, content: str) -> str:
    normalized = (title.strip().lower() + "|" + content.strip().lower())
    return hashlib.sha256(normalized.encode("utf-8")).hexdigest()


def _match_to_response(m: ArticleCompanyMatch, explanation: str | None = None) -> MatchResponse:
    return MatchResponse(
        id=m.id,
        company_id=m.company_id,
        company_name=m.company.name if m.company else "",
        ticker=m.company.ticker if m.company else "",
        matched_text=m.matched_text,
        match_type=m.match_type,
        match_confidence=m.match_confidence,
        attention_score=m.attention_score,
        attention_band=m.attention_band,
        explanation=explanation,
    )


def _article_to_response(article: Article) -> ArticleResponse:
    matches = []
    for m in article.matches:
        explanation = generate_explanation(
            company_name=m.company.name if m.company else "",
            ticker=m.company.ticker if m.company else "",
            negative_prob=article.negative_prob or 0.0,
            match_confidence=m.match_confidence,
            score=m.attention_score,
            band=m.attention_band,
        )
        matches.append(_match_to_response(m, explanation))

    return ArticleResponse(
        id=article.id,
        title=article.title,
        content=article.content,
        source_name=article.source_name,
        source_url=article.source_url,
        published_at=article.published_at,
        created_at=article.created_at,
        is_demo=article.is_demo,
        content_hash=article.content_hash,
        sentiment=article.sentiment,
        positive_prob=article.positive_prob,
        neutral_prob=article.neutral_prob,
        negative_prob=article.negative_prob,
        model_name=article.model_name,
        analyzed_at=article.analyzed_at,
        matches=matches,
    )


def _alert_to_response(alert: Alert) -> AlertResponse:
    return AlertResponse(
        id=alert.id,
        article_id=alert.article_id,
        company_id=alert.company_id,
        company_name=alert.company.name if alert.company else None,
        ticker=alert.company.ticker if alert.company else None,
        article_title=alert.article.title if alert.article else None,
        attention_score=alert.attention_score,
        message=alert.message,
        is_read=alert.is_read,
        created_at=alert.created_at,
    )


# ---------------------------------------------------------------------------
# Full analysis pipeline (used by POST /news and seed)
# ---------------------------------------------------------------------------

def run_analysis_pipeline(db: Session, article: Article) -> tuple[list, list]:
    """Run sentiment + matching + scoring + alerts on an article.

    Returns (match_dicts, new_alerts).
    """
    text = f"{article.title}. {article.content}"

    # 1. Sentiment
    svc = SentimentService.get_instance()
    sentiment = svc.analyze(text)
    article.sentiment = sentiment["sentiment"]
    article.positive_prob = sentiment["positive_prob"]
    article.neutral_prob = sentiment["neutral_prob"]
    article.negative_prob = sentiment["negative_prob"]
    article.model_name = sentiment["model_name"]
    article.analyzed_at = datetime.now(timezone.utc)
    db.commit()

    # 2. Company matching
    companies = db.query(Company).all()
    raw_matches = match_companies(text, companies)

    # 3. Persist matches with attention scores
    match_dicts: list[dict] = []
    for rm in raw_matches:
        neg_prob = article.negative_prob or 0.0
        score, band = calculate_attention_score(neg_prob, rm["match_confidence"])

        acm = ArticleCompanyMatch(
            article_id=article.id,
            company_id=rm["company_id"],
            matched_text=rm["matched_text"],
            match_type=rm["match_type"],
            match_confidence=rm["match_confidence"],
            attention_score=score,
            attention_band=band,
        )
        db.add(acm)

        match_dicts.append({
            **rm,
            "attention_score": score,
            "attention_band": band,
        })

    db.commit()

    # 4. Alerts
    new_alerts = check_and_create_alerts(db, article.id, match_dicts)

    return match_dicts, new_alerts


# ---------------------------------------------------------------------------
# Dashboard
# ---------------------------------------------------------------------------

@router.get("/dashboard", response_model=DashboardResponse)
def get_dashboard(db: Session = Depends(get_db)):
    total_articles = db.query(func.count(Article.id)).scalar() or 0

    companies_matched = (
        db.query(func.count(func.distinct(ArticleCompanyMatch.company_id))).scalar() or 0
    )

    pos_count = db.query(func.count(Article.id)).filter(Article.sentiment == "positive").scalar() or 0
    neu_count = db.query(func.count(Article.id)).filter(Article.sentiment == "neutral").scalar() or 0
    neg_count = db.query(func.count(Article.id)).filter(Article.sentiment == "negative").scalar() or 0

    high_attention = (
        db.query(func.count(ArticleCompanyMatch.id))
        .filter(ArticleCompanyMatch.attention_band == "High")
        .scalar() or 0
    )

    recent = (
        db.query(Alert)
        .options(joinedload(Alert.company), joinedload(Alert.article))
        .order_by(Alert.created_at.desc())
        .limit(10)
        .all()
    )

    return DashboardResponse(
        total_articles=total_articles,
        companies_matched=companies_matched,
        positive_count=pos_count,
        neutral_count=neu_count,
        negative_count=neg_count,
        high_attention_count=high_attention,
        recent_alerts=[_alert_to_response(a) for a in recent],
    )


# ---------------------------------------------------------------------------
# News / Articles
# ---------------------------------------------------------------------------

@router.get("/news", response_model=list[ArticleResponse])
def list_articles(
    search: Optional[str] = Query(None),
    sentiment: Optional[str] = Query(None),
    company_id: Optional[int] = Query(None),
    watchlist_only: bool = Query(False),
    db: Session = Depends(get_db),
):
    q = (
        db.query(Article)
        .options(
            joinedload(Article.matches).joinedload(ArticleCompanyMatch.company),
        )
    )

    if search:
        pattern = f"%{search}%"
        # Search in title or in matched company names
        q = q.filter(
            Article.title.ilike(pattern)
            | Article.id.in_(
                db.query(ArticleCompanyMatch.article_id)
                .join(Company)
                .filter(Company.name.ilike(pattern) | Company.ticker.ilike(pattern))
            )
        )

    if sentiment:
        q = q.filter(Article.sentiment == sentiment.lower())

    if company_id:
        q = q.filter(
            Article.id.in_(
                db.query(ArticleCompanyMatch.article_id).filter(
                    ArticleCompanyMatch.company_id == company_id
                )
            )
        )

    if watchlist_only:
        watched_ids = db.query(Watchlist.company_id).subquery()
        q = q.filter(
            Article.id.in_(
                db.query(ArticleCompanyMatch.article_id).filter(
                    ArticleCompanyMatch.company_id.in_(
                        db.query(Watchlist.company_id)
                    )
                )
            )
        )

    articles = q.order_by(Article.created_at.desc()).all()

    # Deduplicate due to joinedload
    seen: set[int] = set()
    unique: list[Article] = []
    for a in articles:
        if a.id not in seen:
            seen.add(a.id)
            unique.append(a)

    return [_article_to_response(a) for a in unique]


@router.post("/news", response_model=AnalysisResponse, status_code=201)
def submit_article(payload: ArticleCreate, db: Session = Depends(get_db)):
    chash = _content_hash(payload.title, payload.content)

    existing = db.query(Article).filter(Article.content_hash == chash).first()
    if existing:
        raise HTTPException(status_code=409, detail="Duplicate article (content hash already exists).")

    article = Article(
        title=payload.title,
        content=payload.content,
        source_name=payload.source_name,
        source_url=payload.source_url,
        published_at=payload.published_at,
        content_hash=chash,
        is_demo=False,
    )
    db.add(article)
    db.commit()
    db.refresh(article)

    match_dicts, new_alerts = run_analysis_pipeline(db, article)

    # Reload with relationships
    db.refresh(article)
    article = (
        db.query(Article)
        .options(joinedload(Article.matches).joinedload(ArticleCompanyMatch.company))
        .filter(Article.id == article.id)
        .first()
    )

    article_resp = _article_to_response(article)
    alert_responses = [_alert_to_response(a) for a in new_alerts]

    return AnalysisResponse(
        article=article_resp,
        matches=article_resp.matches,
        alerts=alert_responses,
        sentiment=article.sentiment,
    )


@router.get("/news/{article_id}", response_model=ArticleResponse)
def get_article(article_id: int, db: Session = Depends(get_db)):
    article = (
        db.query(Article)
        .options(joinedload(Article.matches).joinedload(ArticleCompanyMatch.company))
        .filter(Article.id == article_id)
        .first()
    )
    if not article:
        raise HTTPException(status_code=404, detail="Article not found.")
    return _article_to_response(article)


# ---------------------------------------------------------------------------
# Companies
# ---------------------------------------------------------------------------

@router.get("/companies", response_model=list[CompanyResponse])
def list_companies(db: Session = Depends(get_db)):
    companies = db.query(Company).order_by(Company.name).all()
    watched_ids: set[int] = {w.company_id for w in db.query(Watchlist).all()}

    return [
        CompanyResponse(
            id=c.id,
            name=c.name,
            ticker=c.ticker,
            sector=c.sector,
            exchange=c.exchange,
            aliases=c.aliases or [],
            is_watched=c.id in watched_ids,
        )
        for c in companies
    ]


# ---------------------------------------------------------------------------
# Watchlist
# ---------------------------------------------------------------------------

@router.post("/watchlist/{company_id}", status_code=201)
def add_to_watchlist(company_id: int, db: Session = Depends(get_db)):
    company = db.query(Company).filter(Company.id == company_id).first()
    if not company:
        raise HTTPException(status_code=404, detail="Company not found.")

    existing = db.query(Watchlist).filter(Watchlist.company_id == company_id).first()
    if existing:
        raise HTTPException(status_code=409, detail="Company already on watchlist.")

    entry = Watchlist(company_id=company_id)
    db.add(entry)
    db.commit()
    return {"message": f"{company.name} added to watchlist."}


@router.delete("/watchlist/{company_id}")
def remove_from_watchlist(company_id: int, db: Session = Depends(get_db)):
    entry = db.query(Watchlist).filter(Watchlist.company_id == company_id).first()
    if not entry:
        raise HTTPException(status_code=404, detail="Company not on watchlist.")
    db.delete(entry)
    db.commit()
    return {"message": "Removed from watchlist."}


# ---------------------------------------------------------------------------
# Alerts
# ---------------------------------------------------------------------------

@router.get("/alerts", response_model=list[AlertResponse])
def list_alerts(db: Session = Depends(get_db)):
    alerts = (
        db.query(Alert)
        .options(joinedload(Alert.company), joinedload(Alert.article))
        .order_by(Alert.created_at.desc())
        .all()
    )
    return [_alert_to_response(a) for a in alerts]


@router.patch("/alerts/{alert_id}", response_model=AlertResponse)
def update_alert(alert_id: int, payload: AlertUpdate, db: Session = Depends(get_db)):
    alert = (
        db.query(Alert)
        .options(joinedload(Alert.company), joinedload(Alert.article))
        .filter(Alert.id == alert_id)
        .first()
    )
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found.")
    alert.is_read = payload.is_read
    db.commit()
    db.refresh(alert)
    return _alert_to_response(alert)


# ---------------------------------------------------------------------------
# Settings
# ---------------------------------------------------------------------------

@router.get("/settings", response_model=list[SettingsResponse])
def get_settings(db: Session = Depends(get_db)):
    settings = db.query(Setting).all()
    return [SettingsResponse(key=s.key, value=s.value) for s in settings]


@router.patch("/settings", response_model=SettingsResponse)
def update_setting(payload: SettingsUpdate, db: Session = Depends(get_db)):
    setting = db.query(Setting).filter(Setting.key == payload.key).first()
    if not setting:
        setting = Setting(key=payload.key, value=payload.value)
        db.add(setting)
    else:
        setting.value = payload.value
    db.commit()
    db.refresh(setting)
    return SettingsResponse(key=setting.key, value=setting.value)
