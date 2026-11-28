"""SQLAlchemy ORM models for the News & Stock Market Risk Alert System."""

from datetime import datetime, timezone
from sqlalchemy import (
    Column, Integer, String, Text, Float, Boolean, DateTime, JSON,
    ForeignKey, UniqueConstraint,
)
from sqlalchemy.orm import relationship
from app.db.database import Base


def _utcnow():
    return datetime.now(timezone.utc)


class Company(Base):
    __tablename__ = "companies"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(255), nullable=False)
    ticker = Column(String(10), nullable=False)
    sector = Column(String(255), nullable=True)
    exchange = Column(String(50), nullable=True)
    aliases = Column(JSON, default=list)

    matches = relationship("ArticleCompanyMatch", back_populates="company")
    watchlist_entry = relationship("Watchlist", back_populates="company", uselist=False)
    alerts = relationship("Alert", back_populates="company")


class Article(Base):
    __tablename__ = "articles"

    id = Column(Integer, primary_key=True, autoincrement=True)
    title = Column(String(500), nullable=False)
    content = Column(Text, nullable=False)
    source_name = Column(String(255), nullable=True)
    source_url = Column(String(1000), nullable=True)
    published_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=_utcnow)
    is_demo = Column(Boolean, default=False)
    content_hash = Column(String(64), unique=True, nullable=False)
    sentiment = Column(String(20), nullable=True)
    positive_prob = Column(Float, nullable=True)
    neutral_prob = Column(Float, nullable=True)
    negative_prob = Column(Float, nullable=True)
    model_name = Column(String(100), nullable=True)
    analyzed_at = Column(DateTime, nullable=True)

    matches = relationship("ArticleCompanyMatch", back_populates="article")
    alerts = relationship("Alert", back_populates="article")


class ArticleCompanyMatch(Base):
    __tablename__ = "article_company_matches"
    __table_args__ = (
        UniqueConstraint("article_id", "company_id", name="uq_article_company"),
    )

    id = Column(Integer, primary_key=True, autoincrement=True)
    article_id = Column(Integer, ForeignKey("articles.id"), nullable=False)
    company_id = Column(Integer, ForeignKey("companies.id"), nullable=False)
    matched_text = Column(String(255), nullable=False)
    match_type = Column(String(50), nullable=False)
    match_confidence = Column(Float, nullable=False)
    attention_score = Column(Integer, nullable=False, default=0)
    attention_band = Column(String(20), nullable=False, default="Low")

    article = relationship("Article", back_populates="matches")
    company = relationship("Company", back_populates="matches")


class Watchlist(Base):
    __tablename__ = "watchlist"
    __table_args__ = (
        UniqueConstraint("company_id", name="uq_watchlist_company"),
    )

    id = Column(Integer, primary_key=True, autoincrement=True)
    company_id = Column(Integer, ForeignKey("companies.id"), nullable=False, unique=True)
    created_at = Column(DateTime, default=_utcnow)

    company = relationship("Company", back_populates="watchlist_entry")


class Setting(Base):
    __tablename__ = "settings"

    id = Column(Integer, primary_key=True, autoincrement=True)
    key = Column(String(100), unique=True, nullable=False)
    value = Column(String(500), nullable=False)


class Alert(Base):
    __tablename__ = "alerts"
    __table_args__ = (
        UniqueConstraint("article_id", "company_id", name="uq_alert_article_company"),
    )

    id = Column(Integer, primary_key=True, autoincrement=True)
    article_id = Column(Integer, ForeignKey("articles.id"), nullable=False)
    company_id = Column(Integer, ForeignKey("companies.id"), nullable=False)
    attention_score = Column(Integer, nullable=False)
    message = Column(Text, nullable=False)
    is_read = Column(Boolean, default=False)
    created_at = Column(DateTime, default=_utcnow)

    article = relationship("Article", back_populates="alerts")
    company = relationship("Company", back_populates="alerts")
