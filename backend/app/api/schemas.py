"""Pydantic request / response schemas."""

from __future__ import annotations

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


# ---------------------------------------------------------------------------
# Requests
# ---------------------------------------------------------------------------

class ArticleCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=500)
    content: str = Field(..., min_length=1)
    source_name: Optional[str] = None
    source_url: Optional[str] = None
    published_at: Optional[datetime] = None


class SettingsUpdate(BaseModel):
    key: str
    value: str


class AlertUpdate(BaseModel):
    is_read: bool


# ---------------------------------------------------------------------------
# Responses — nested helpers
# ---------------------------------------------------------------------------

class CompanyBrief(BaseModel):
    id: int
    name: str
    ticker: str
    sector: Optional[str] = None
    exchange: Optional[str] = None

    model_config = {"from_attributes": True}


class MatchResponse(BaseModel):
    id: int
    company_id: int
    company_name: str
    ticker: str
    matched_text: str
    match_type: str
    match_confidence: float
    attention_score: int
    attention_band: str
    explanation: Optional[str] = None

    model_config = {"from_attributes": True}


# ---------------------------------------------------------------------------
# Responses — top-level
# ---------------------------------------------------------------------------

class ArticleResponse(BaseModel):
    id: int
    title: str
    content: str
    source_name: Optional[str] = None
    source_url: Optional[str] = None
    published_at: Optional[datetime] = None
    created_at: Optional[datetime] = None
    is_demo: bool = False
    content_hash: str
    sentiment: Optional[str] = None
    positive_prob: Optional[float] = None
    neutral_prob: Optional[float] = None
    negative_prob: Optional[float] = None
    model_name: Optional[str] = None
    analyzed_at: Optional[datetime] = None
    matches: list[MatchResponse] = []

    model_config = {"from_attributes": True}


class CompanyResponse(BaseModel):
    id: int
    name: str
    ticker: str
    sector: Optional[str] = None
    exchange: Optional[str] = None
    aliases: list[str] = []
    is_watched: bool = False

    model_config = {"from_attributes": True}


class AlertResponse(BaseModel):
    id: int
    article_id: int
    company_id: int
    company_name: Optional[str] = None
    ticker: Optional[str] = None
    article_title: Optional[str] = None
    attention_score: int
    message: str
    is_read: bool
    created_at: Optional[datetime] = None

    model_config = {"from_attributes": True}


class SettingsResponse(BaseModel):
    key: str
    value: str


class DashboardResponse(BaseModel):
    total_articles: int
    companies_matched: int
    positive_count: int
    neutral_count: int
    negative_count: int
    high_attention_count: int
    recent_alerts: list[AlertResponse] = []


class AnalysisResponse(BaseModel):
    article: ArticleResponse
    matches: list[MatchResponse]
    alerts: list[AlertResponse]
    sentiment: Optional[str] = None
