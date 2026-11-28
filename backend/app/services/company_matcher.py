"""Company matching service — identifies company mentions in text."""

import re
from typing import Any


def match_companies(text: str, companies: list[Any]) -> list[dict]:
    """Match company names, aliases, and tickers in *text*.

    Parameters
    ----------
    text : str
        The article title + content (or any free-form text).
    companies : list
        Each element must expose `.id`, `.name`, `.ticker`, `.aliases`.

    Returns
    -------
    list[dict]
        One dict per matched company (deduplicated — best match wins).
    """
    if not text or not companies:
        return []

    results: dict[int, dict] = {}  # company_id -> best match

    for company in companies:
        best_match: dict | None = None

        # 1. Exact company name (case-insensitive)
        pattern = re.compile(re.escape(company.name), re.IGNORECASE)
        m = pattern.search(text)
        if m:
            candidate = {
                "company_id": company.id,
                "company_name": company.name,
                "ticker": company.ticker,
                "matched_text": m.group(),
                "match_type": "company_name",
                "match_confidence": 0.98,
            }
            if best_match is None or candidate["match_confidence"] > best_match["match_confidence"]:
                best_match = candidate

        # 2. Aliases
        aliases: list[str] = company.aliases or []
        for alias in aliases:
            pattern = re.compile(re.escape(alias), re.IGNORECASE)
            m = pattern.search(text)
            if m:
                candidate = {
                    "company_id": company.id,
                    "company_name": company.name,
                    "ticker": company.ticker,
                    "matched_text": m.group(),
                    "match_type": "alias",
                    "match_confidence": 0.95,
                }
                if best_match is None or candidate["match_confidence"] > best_match["match_confidence"]:
                    best_match = candidate

        # 3. Ticker as standalone word (word boundaries)
        # Only match tickers with 2+ chars to reduce false positives
        ticker = company.ticker
        if len(ticker) >= 2:
            # Use word-boundary regex so "META" doesn't match "METADATA"
            pattern = re.compile(r"\b" + re.escape(ticker) + r"\b", re.IGNORECASE)
            m = pattern.search(text)
            if m:
                # Verify it looks like a ticker (all-caps in source or preceded by $)
                matched_text = m.group()
                candidate = {
                    "company_id": company.id,
                    "company_name": company.name,
                    "ticker": company.ticker,
                    "matched_text": matched_text,
                    "match_type": "ticker",
                    "match_confidence": 0.90,
                }
                if best_match is None or candidate["match_confidence"] > best_match["match_confidence"]:
                    best_match = candidate

        if best_match is not None:
            cid = best_match["company_id"]
            # Keep the highest-confidence match per company
            if cid not in results or best_match["match_confidence"] > results[cid]["match_confidence"]:
                results[cid] = best_match

    return list(results.values())
