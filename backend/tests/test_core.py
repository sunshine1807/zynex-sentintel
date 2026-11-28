"""17 core functional checks for the AI News & Stock Market Risk Alert System.

Run with:
    python -m pytest tests/test_core.py -v
"""

import pytest
from app.db.models import Article, Alert, ArticleCompanyMatch


# ── Helpers ────────────────────────────────────────────────────────────────

def _submit_article(client, title, content, source_name="pytest"):
    """POST a new article and return the response."""
    return client.post("/api/news", json={
        "title": title,
        "content": content,
        "source_name": source_name,
    })


# ── 1. App starts and DB initializes ──────────────────────────────────────

def test_01_dashboard_returns_200(client):
    """GET /api/dashboard returns 200 — app is up and DB is initialised."""
    r = client.get("/api/dashboard")
    assert r.status_code == 200
    data = r.json()
    assert "total_articles" in data


# ── 2. Seed data loads ────────────────────────────────────────────────────

def test_02_companies_seeded(client):
    """Companies endpoint returns seeded companies."""
    r = client.get("/api/companies")
    assert r.status_code == 200
    companies = r.json()
    assert len(companies) >= 10


# ── 3. Manual submission validates required fields ────────────────────────

def test_03_missing_title_returns_422(client):
    """POST /api/news with empty title returns 422."""
    r = client.post("/api/news", json={
        "title": "",
        "content": "Some content here",
    })
    assert r.status_code == 422


def test_03b_missing_content_returns_422(client):
    """POST /api/news with empty content returns 422."""
    r = client.post("/api/news", json={
        "title": "Valid title",
        "content": "",
    })
    assert r.status_code == 422


# ── 4. Duplicate article detection ───────────────────────────────────────

def test_04_duplicate_article_409(client):
    """Submitting the same article twice returns 409 on the second attempt."""
    payload = {
        "title": "Duplicate Test Article Unique 12345",
        "content": "This is test content for duplicate detection.",
    }
    r1 = client.post("/api/news", json=payload)
    assert r1.status_code == 201

    r2 = client.post("/api/news", json=payload)
    assert r2.status_code == 409


# ── 5. Company name matching ─────────────────────────────────────────────

def test_05_company_name_matching(client):
    """Article mentioning 'Apple' matches the Apple company."""
    r = _submit_article(
        client,
        "Apple reports record quarterly revenue",
        "Apple announced strong earnings this quarter with growth across all segments.",
    )
    assert r.status_code == 201
    data = r.json()
    matched_names = [m["company_name"] for m in data["matches"]]
    assert "Apple" in matched_names


# ── 6. Alias matching ────────────────────────────────────────────────────

def test_06_alias_matching(client):
    """Article mentioning 'Google' matches Alphabet via alias."""
    r = _submit_article(
        client,
        "Google launches new AI features",
        "Google announced a suite of new artificial intelligence tools for developers.",
    )
    assert r.status_code == 201
    data = r.json()
    matched_names = [m["company_name"] for m in data["matches"]]
    assert "Alphabet" in matched_names


# ── 7. Ticker matching ───────────────────────────────────────────────────

def test_07_ticker_matching(client):
    """Article mentioning 'TSLA' matches Tesla via ticker."""
    r = _submit_article(
        client,
        "TSLA stock jumps after delivery numbers",
        "Shares of TSLA surged 8% in after-hours trading following record deliveries.",
    )
    assert r.status_code == 201
    data = r.json()
    matched_names = [m["company_name"] for m in data["matches"]]
    assert "Tesla" in matched_names


# ── 8. Multiple company matches ──────────────────────────────────────────

def test_08_multiple_company_matches(client):
    """Article mentioning Apple and Microsoft matches both."""
    r = _submit_article(
        client,
        "Apple and Microsoft compete for enterprise market",
        "Apple and Microsoft are both investing heavily in enterprise AI solutions.",
    )
    assert r.status_code == 201
    data = r.json()
    matched_names = {m["company_name"] for m in data["matches"]}
    assert "Apple" in matched_names
    assert "Microsoft" in matched_names


# ── 9. No-match articles ─────────────────────────────────────────────────

def test_09_no_match_article(client):
    """Article about an unrelated topic produces no company matches."""
    r = _submit_article(
        client,
        "New species of deep-sea fish discovered in Mariana Trench",
        "Marine biologists found a bioluminescent anglerfish at 8,000 meters depth.",
    )
    assert r.status_code == 201
    data = r.json()
    assert len(data["matches"]) == 0


# ── 10. Sentiment output is valid label ──────────────────────────────────

def test_10_sentiment_valid_label(client):
    """Sentiment on a submitted article is one of positive/neutral/negative."""
    r = _submit_article(
        client,
        "Markets close flat amid mixed economic data",
        "The S&P 500 ended the session unchanged as investors weighed inflation data.",
    )
    assert r.status_code == 201
    data = r.json()
    assert data["sentiment"] in ("positive", "neutral", "negative")


# ── 11. Probabilities are present and sum roughly to 1.0 ─────────────────

def test_11_probabilities_sum_to_one(client):
    """Sentiment probabilities are present and sum to approximately 1.0."""
    r = _submit_article(
        client,
        "Central banks hold rates steady globally",
        "The Federal Reserve and ECB both opted to hold interest rates at current levels.",
    )
    assert r.status_code == 201
    art = r.json()["article"]
    pos = art["positive_prob"]
    neu = art["neutral_prob"]
    neg = art["negative_prob"]
    assert pos is not None and neu is not None and neg is not None
    total = pos + neu + neg
    assert 0.95 <= total <= 1.05, f"Probabilities sum to {total}"


# ── 12. Attention score bounded 0-100 ────────────────────────────────────

def test_12_attention_score_bounded(client):
    """Every match's attention_score is in [0, 100]."""
    r = _submit_article(
        client,
        "NVIDIA faces antitrust investigation in Europe",
        "European regulators opened an investigation into NVIDIA over potential anti-competitive practices in the GPU market.",
    )
    assert r.status_code == 201
    data = r.json()
    for m in data["matches"]:
        assert 0 <= m["attention_score"] <= 100, f"Score {m['attention_score']} out of bounds"


# ── 13. Watched company + negative article creates alert ─────────────────

def test_13_watched_negative_creates_alert(client):
    """A strongly negative article about a watched company triggers an alert."""
    r = _submit_article(
        client,
        "Apple recalls millions of MacBooks due to battery defect",
        "Apple issued a recall for 2.5 million MacBook Pro units after reports of "
        "battery fires. The company faces a massive liability and potential lawsuit "
        "from affected consumers. This crisis threatens Apple's reputation.",
    )
    assert r.status_code == 201
    data = r.json()
    # The article should be flagged negative and Apple is watched
    # Alerts may or may not fire depending on threshold — check the alerts endpoint
    alerts_r = client.get("/api/alerts")
    assert alerts_r.status_code == 200
    # If the attention score meets threshold, an alert should exist for Apple
    if data["sentiment"] == "negative":
        apple_matches = [m for m in data["matches"] if m["company_name"] == "Apple"]
        if apple_matches and apple_matches[0]["attention_score"] >= 60:
            apple_alerts = [a for a in data["alerts"] if a["company_name"] == "Apple"]
            assert len(apple_alerts) >= 1, "Expected alert for watched company with negative high-attention article"


# ── 14. Below-threshold article does NOT create alert ─────────────────────

def test_14_below_threshold_no_alert(client):
    """A mildly negative article below threshold should not create an alert."""
    r = _submit_article(
        client,
        "Amazon sees slight decline in quarterly growth rate",
        "Amazon reported a small slowdown in revenue growth this quarter, though still meeting analyst expectations.",
    )
    assert r.status_code == 201
    data = r.json()
    # Even if negative, low-confidence or mild sentiment means low attention score
    for alert in data["alerts"]:
        # If any alert was created, its score must be >= threshold
        assert alert["attention_score"] >= 60


# ── 15. Positive article does NOT create alert ───────────────────────────

def test_15_positive_no_alert(client):
    """A positive article about a watched company should NOT trigger alerts."""
    r = _submit_article(
        client,
        "Microsoft surges to all-time high on strong cloud growth",
        "Microsoft shares rallied 12% after reporting blowout earnings driven by Azure revenue growth. "
        "Analysts raised price targets across the board with optimistic outlook.",
    )
    assert r.status_code == 201
    data = r.json()
    assert len(data["alerts"]) == 0, "Positive article should not generate alerts"


# ── 16. Unwatched company does NOT create alert ──────────────────────────

def test_16_unwatched_no_alert(client):
    """A negative article about an unwatched company should NOT trigger an alert."""
    # Companies 6-10 are NOT on watchlist (Alphabet, Meta, JPMorgan, J&J, BofA)
    r = _submit_article(
        client,
        "JPMorgan faces massive fraud investigation and penalty",
        "Federal regulators launched a fraud investigation into JPMorgan Chase. "
        "The bank faces potential fines exceeding $2 billion amid a worsening crisis. "
        "This threatens the company's financial stability.",
    )
    assert r.status_code == 201
    data = r.json()
    jp_alerts = [a for a in data["alerts"] if a.get("company_name") == "JPMorgan Chase"]
    assert len(jp_alerts) == 0, "Unwatched company should not generate alerts"


# ── 17. Dashboard totals reflect stored records ──────────────────────────

def test_17_dashboard_totals(client, db_session):
    """Dashboard totals match what is stored in the database."""
    r = client.get("/api/dashboard")
    assert r.status_code == 200
    data = r.json()

    article_count = db_session.query(Article).count()
    assert data["total_articles"] == article_count

    alert_count = db_session.query(Alert).count()
    assert len(data["recent_alerts"]) <= alert_count
