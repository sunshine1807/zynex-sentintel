"""Risk scoring — attention score and human-readable explanation."""


def calculate_attention_score(
    negative_prob: float,
    match_confidence: float,
) -> tuple[int, str]:
    """Compute an attention score (0-100) and its band label.

    score = round(100 * negative_prob * match_confidence), clamped [0, 100].
    band : "Low" (0-39), "Medium" (40-69), "High" (70-100).
    """
    raw = 100.0 * negative_prob * match_confidence
    score = max(0, min(100, round(raw)))

    if score >= 70:
        band = "High"
    elif score >= 40:
        band = "Medium"
    else:
        band = "Low"

    return score, band


def generate_explanation(
    company_name: str,
    ticker: str,
    negative_prob: float,
    match_confidence: float,
    score: int,
    band: str,
) -> str:
    """Return a one-paragraph human-readable risk explanation."""
    neg_pct = round(negative_prob * 100, 1)
    conf_pct = round(match_confidence * 100, 1)

    if band == "High":
        urgency = "This warrants immediate attention."
    elif band == "Medium":
        urgency = "This should be monitored closely."
    else:
        urgency = "No immediate action is required, but keep an eye on developments."

    return (
        f"Attention Score {score}/100 ({band}) for {company_name} ({ticker}). "
        f"The article carries a {neg_pct}% negative sentiment probability with "
        f"{conf_pct}% match confidence. {urgency}"
    )
