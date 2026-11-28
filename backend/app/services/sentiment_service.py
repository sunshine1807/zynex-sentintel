"""Sentiment analysis service using ProsusAI/finbert with keyword fallback."""

from __future__ import annotations

import logging
import re
import threading
from datetime import datetime, timezone
from typing import Any

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Keyword-based fallback
# ---------------------------------------------------------------------------

_POSITIVE_KEYWORDS = {
    "record revenue", "beats expectations", "surges", "rallied", "growth",
    "blowout earnings", "raised price targets", "strong", "gains",
    "optimistic", "upgrade", "outperform", "bullish", "profit",
    "exceeded", "positive", "confidence", "expanding", "rewarded",
    "all-time high", "doubling", "dominat",
}

_NEGATIVE_KEYWORDS = {
    "recall", "defect", "fine", "fined", "lawsuit", "defaults",
    "dropped", "fell", "decline", "crisis", "threatens", "loss",
    "investigation", "anti-competitive", "crush", "worsen",
    "rejected", "liability", "deterioration", "slow", "disruption",
    "warns", "penalty", "crash", "fraud", "bankruptcy", "plunge",
    "downgrade", "bearish", "risk", "shortfall",
}


def _keyword_fallback(text: str) -> dict:
    lower = text.lower()
    pos_hits = sum(1 for kw in _POSITIVE_KEYWORDS if kw in lower)
    neg_hits = sum(1 for kw in _NEGATIVE_KEYWORDS if kw in lower)
    total = pos_hits + neg_hits or 1

    if neg_hits > pos_hits:
        sentiment = "negative"
        neg_prob = round(neg_hits / total, 4)
        pos_prob = round(pos_hits / total, 4)
        neu_prob = round(max(0, 1.0 - neg_prob - pos_prob), 4)
    elif pos_hits > neg_hits:
        sentiment = "positive"
        pos_prob = round(pos_hits / total, 4)
        neg_prob = round(neg_hits / total, 4)
        neu_prob = round(max(0, 1.0 - pos_prob - neg_prob), 4)
    else:
        sentiment = "neutral"
        pos_prob = 0.25
        neg_prob = 0.25
        neu_prob = 0.50

    return {
        "sentiment": sentiment,
        "positive_prob": pos_prob,
        "neutral_prob": neu_prob,
        "negative_prob": neg_prob,
        "model_name": "keyword-fallback",
    }


# ---------------------------------------------------------------------------
# FinBERT-backed service
# ---------------------------------------------------------------------------

class SentimentService:
    """Lazy-loading FinBERT sentiment analyser (singleton)."""

    _instance: SentimentService | None = None
    _lock = threading.Lock()

    def __init__(self) -> None:
        self._pipeline: Any | None = None
        self._model_loaded = False
        self._model_error = False

    # -- singleton -----------------------------------------------------------
    @classmethod
    def get_instance(cls) -> SentimentService:
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = cls()
        return cls._instance

    # -- lazy load -----------------------------------------------------------
    def _load_model(self) -> None:
        if self._model_loaded or self._model_error:
            return
        with self._lock:
            if self._model_loaded or self._model_error:
                return
            try:
                from transformers import pipeline as hf_pipeline

                logger.info("Loading ProsusAI/finbert model …")
                self._pipeline = hf_pipeline(
                    "sentiment-analysis",
                    model="ProsusAI/finbert",
                    tokenizer="ProsusAI/finbert",
                    top_k=None,          # return all label scores
                    truncation=True,
                    max_length=512,
                )
                self._model_loaded = True
                logger.info("FinBERT model loaded successfully.")
            except Exception:
                logger.exception("Failed to load FinBERT model; falling back to keywords.")
                self._model_error = True

    # -- public API ----------------------------------------------------------
    def analyze(self, text: str) -> dict:
        """Return sentiment dict for *text*."""
        self._load_model()

        if self._model_error or self._pipeline is None:
            return _keyword_fallback(text)

        try:
            # Truncate to ~512 tokens (rough char estimate to stay safe)
            truncated = text[:2048]
            results = self._pipeline(truncated)

            # `results` is a list of lists when top_k=None
            scores = results[0] if results and isinstance(results[0], list) else results

            prob_map: dict[str, float] = {}
            for item in scores:
                label = item["label"].lower()
                prob_map[label] = round(item["score"], 4)

            positive_prob = prob_map.get("positive", 0.0)
            neutral_prob = prob_map.get("neutral", 0.0)
            negative_prob = prob_map.get("negative", 0.0)

            # Dominant sentiment
            best_label = max(prob_map, key=prob_map.get)  # type: ignore[arg-type]

            return {
                "sentiment": best_label,
                "positive_prob": positive_prob,
                "neutral_prob": neutral_prob,
                "negative_prob": negative_prob,
                "model_name": "ProsusAI/finbert",
            }
        except Exception:
            logger.exception("FinBERT inference failed; using keyword fallback.")
            return _keyword_fallback(text)
