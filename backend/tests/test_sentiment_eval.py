"""Sentiment analysis evaluation script.

Runs the SentimentService against 30+ labeled financial headlines and reports
accuracy, per-class precision/recall/F1, macro-F1, and a confusion matrix.

Run with:
    python -m pytest tests/test_sentiment_eval.py -s
"""

import os
import sys

# Ensure backend package is importable
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from app.services.sentiment_service import SentimentService

# ---------------------------------------------------------------------------
# Labeled evaluation dataset  (title, content, expected_sentiment)
# ---------------------------------------------------------------------------

EVAL_DATASET = [
    # ── POSITIVE (10+) ────────────────────────────────────────────────────
    (
        "Apple reports record quarterly revenue of $124 billion",
        "Apple exceeded analyst expectations with record revenue driven by iPhone and Services growth.",
        "positive",
    ),
    (
        "NVIDIA stock surges 15% on blowout earnings beat",
        "NVIDIA reported earnings per share of $5.16, far exceeding the $4.59 consensus. Revenue growth was 122% year over year.",
        "positive",
    ),
    (
        "Tesla deliveries hit all-time high in Q4",
        "Tesla delivered 484,000 vehicles in the fourth quarter, surpassing Wall Street forecasts and marking a new record.",
        "positive",
    ),
    (
        "Microsoft Azure revenue growth accelerates to 29%",
        "Microsoft reported strong cloud results with Azure revenue up 29%, beating estimates. Analysts raised price targets.",
        "positive",
    ),
    (
        "Amazon Web Services posts record profit margins",
        "AWS operating income reached $7.2 billion, expanding margins and driving optimistic outlook for cloud spending.",
        "positive",
    ),
    (
        "JPMorgan posts record annual profit of $50 billion",
        "JPMorgan Chase reported the highest annual profit in banking history, rewarded by strong trading and investment banking gains.",
        "positive",
    ),
    (
        "Alphabet beats expectations with Search and YouTube gains",
        "Google parent Alphabet exceeded revenue estimates as advertising revenue surges. Shares rallied 8% after hours.",
        "positive",
    ),
    (
        "Meta stock doubles in value after cost-cutting success",
        "Meta Platforms shares have doubled this year as Zuckerberg's efficiency drive boosted confidence and profit.",
        "positive",
    ),
    (
        "S&P 500 rallied to new all-time high on strong jobs data",
        "Equities surged after the Labor Department reported 303,000 new jobs, exceeding expectations and signaling growth.",
        "positive",
    ),
    (
        "Broadcom shares jump on bullish AI chip demand forecast",
        "Broadcom raised its annual revenue guidance, citing expanding demand for AI networking chips and strong growth.",
        "positive",
    ),
    (
        "Bank of America upgraded to outperform by Goldman Sachs",
        "Analysts at Goldman Sachs upgraded BofA citing improving net interest income and strong capital reserves.",
        "positive",
    ),

    # ── NEGATIVE (10+) ────────────────────────────────────────────────────
    (
        "Boeing recalls 737 MAX jets over critical fuselage defect",
        "Boeing issued an emergency recall affecting 171 aircraft after a door plug blew out mid-flight, raising serious safety liability.",
        "negative",
    ),
    (
        "Credit Suisse collapses, acquired by UBS in emergency deal",
        "Credit Suisse shares plunged to near zero as the bank's crisis worsened, forcing a government-brokered takeover.",
        "negative",
    ),
    (
        "Tesla faces massive recall of 2 million vehicles over Autopilot defect",
        "NHTSA ordered Tesla to recall nearly all US vehicles due to an Autopilot defect linked to multiple crashes.",
        "negative",
    ),
    (
        "Meta fined $1.3 billion by EU over data privacy violations",
        "European regulators imposed the largest GDPR fine ever on Meta for illegally transferring user data to the US.",
        "negative",
    ),
    (
        "SVB collapse triggers banking crisis fears",
        "Silicon Valley Bank's sudden failure sent shockwaves through the financial system, with depositors rushing to withdraw funds.",
        "negative",
    ),
    (
        "Intel reports massive quarterly loss and announces layoffs",
        "Intel posted a $7 billion loss and announced plans to cut 15,000 jobs as the chipmaker struggles with declining market share.",
        "negative",
    ),
    (
        "Pfizer stock drops 10% after drug trial failure",
        "Pfizer shares fell sharply after a late-stage obesity drug trial failed to meet primary endpoints, a major setback.",
        "negative",
    ),
    (
        "FTX fraud trial reveals billions in missing customer funds",
        "Prosecutors presented evidence showing FTX diverted $8 billion in customer deposits, worsening the cryptocurrency crisis.",
        "negative",
    ),
    (
        "Apple warns of significant revenue decline in China",
        "Apple issued a rare revenue warning citing a slowdown in Chinese demand. Shares dropped 5% on the news.",
        "negative",
    ),
    (
        "Oil prices crash 8% as OPEC deal collapses",
        "Crude oil plunged after Saudi Arabia and Russia failed to agree on production cuts, threatening further economic disruption.",
        "negative",
    ),
    (
        "Citigroup faces $400 million penalty for risk management failures",
        "Regulators fined Citigroup for persistent deficiencies in its risk controls and data governance, a major penalty.",
        "negative",
    ),

    # ── NEUTRAL (10+) ─────────────────────────────────────────────────────
    (
        "Federal Reserve holds interest rates steady at 5.25%",
        "The Fed kept rates unchanged as expected, noting progress on inflation but signaling data-dependent future decisions.",
        "neutral",
    ),
    (
        "Microsoft announces date for annual Build developer conference",
        "Microsoft confirmed its Build conference will take place May 21-23 in Seattle, covering developer tools and Azure updates.",
        "neutral",
    ),
    (
        "Apple schedules product launch event for September 10",
        "Apple sent invitations for its annual fall event, expected to feature the next iPhone and Apple Watch models.",
        "neutral",
    ),
    (
        "Amazon opens new fulfillment center in Ohio",
        "Amazon announced a new 1-million-square-foot warehouse near Columbus, expected to create 1,500 full-time jobs.",
        "neutral",
    ),
    (
        "NVIDIA CEO Jensen Huang keynotes at CES 2025",
        "NVIDIA's CEO will deliver the opening keynote at CES, expected to discuss the company's AI hardware roadmap.",
        "neutral",
    ),
    (
        "Treasury yields hold near 4.3% ahead of jobs report",
        "Bond markets were quiet on Thursday as traders awaited the monthly non-farm payrolls data due Friday morning.",
        "neutral",
    ),
    (
        "Google restructures cloud division under new leadership",
        "Alphabet reorganized its Google Cloud unit, appointing a new president. No layoffs or changes to strategy were announced.",
        "neutral",
    ),
    (
        "SEC proposes new climate disclosure rules for public companies",
        "The Securities and Exchange Commission released a proposal requiring firms to disclose climate-related financial data.",
        "neutral",
    ),
    (
        "Bank of America relocates headquarters within Charlotte",
        "Bank of America confirmed it will move its corporate offices to a new tower in uptown Charlotte by 2027.",
        "neutral",
    ),
    (
        "JPMorgan names new head of consumer banking division",
        "JPMorgan Chase appointed Jennifer Roberts as head of its consumer and community banking segment effective next quarter.",
        "neutral",
    ),
]


# ---------------------------------------------------------------------------
# Metric helpers (avoid hard dependency on sklearn)
# ---------------------------------------------------------------------------

def _compute_metrics(y_true, y_pred, labels):
    """Compute per-class precision, recall, F1 and macro-F1."""
    metrics = {}
    f1_scores = []

    for label in labels:
        tp = sum(1 for t, p in zip(y_true, y_pred) if t == label and p == label)
        fp = sum(1 for t, p in zip(y_true, y_pred) if t != label and p == label)
        fn = sum(1 for t, p in zip(y_true, y_pred) if t == label and p != label)

        precision = tp / (tp + fp) if (tp + fp) else 0.0
        recall = tp / (tp + fn) if (tp + fn) else 0.0
        f1 = 2 * precision * recall / (precision + recall) if (precision + recall) else 0.0
        f1_scores.append(f1)

        metrics[label] = {
            "precision": round(precision, 4),
            "recall": round(recall, 4),
            "f1": round(f1, 4),
            "support": sum(1 for t in y_true if t == label),
        }

    metrics["macro_f1"] = round(sum(f1_scores) / len(f1_scores), 4) if f1_scores else 0.0
    return metrics


def _confusion_matrix(y_true, y_pred, labels):
    """Return a dict-of-dicts confusion matrix."""
    matrix = {t: {p: 0 for p in labels} for t in labels}
    for t, p in zip(y_true, y_pred):
        if t in matrix and p in matrix[t]:
            matrix[t][p] += 1
    return matrix


# ---------------------------------------------------------------------------
# The evaluation test
# ---------------------------------------------------------------------------

def test_sentiment_evaluation():
    """Run the full sentiment evaluation and print results."""
    svc = SentimentService.get_instance()
    labels = ["positive", "neutral", "negative"]

    y_true = []
    y_pred = []
    details = []

    print("\n" + "=" * 90)
    print("SENTIMENT MODEL EVALUATION")
    print("=" * 90)
    print(f"{'#':<4} {'Expected':<10} {'Predicted':<10} {'OK':<4} {'Title':<60}")
    print("-" * 90)

    for idx, (title, content, expected) in enumerate(EVAL_DATASET, 1):
        text = f"{title}. {content}"
        result = svc.analyze(text)
        predicted = result["sentiment"]

        y_true.append(expected)
        y_pred.append(predicted)

        ok = "Y" if predicted == expected else "N"
        short_title = title[:58] + ".." if len(title) > 58 else title
        print(f"{idx:<4} {expected:<10} {predicted:<10} {ok:<4} {short_title}")
        details.append({
            "title": title,
            "expected": expected,
            "predicted": predicted,
            "probs": {
                "pos": result["positive_prob"],
                "neu": result["neutral_prob"],
                "neg": result["negative_prob"],
            },
        })

    # Accuracy
    correct = sum(1 for t, p in zip(y_true, y_pred) if t == p)
    accuracy = correct / len(y_true)

    print("\n" + "=" * 90)
    print(f"ACCURACY: {correct}/{len(y_true)} = {accuracy:.2%}")
    print("=" * 90)

    # Per-class metrics
    metrics = _compute_metrics(y_true, y_pred, labels)
    print(f"\n{'Class':<12} {'Precision':>10} {'Recall':>10} {'F1':>10} {'Support':>10}")
    print("-" * 54)
    for label in labels:
        m = metrics[label]
        print(f"{label:<12} {m['precision']:>10.4f} {m['recall']:>10.4f} {m['f1']:>10.4f} {m['support']:>10}")
    print("-" * 54)
    print(f"{'Macro F1':<12} {'':>10} {'':>10} {metrics['macro_f1']:>10.4f}")

    # Confusion matrix
    cm = _confusion_matrix(y_true, y_pred, labels)
    print(f"\nConfusion Matrix (rows=actual, cols=predicted):")
    header = f"{'':>12}" + "".join(f"{l:>12}" for l in labels)
    print(header)
    for true_label in labels:
        row = f"{true_label:>12}" + "".join(f"{cm[true_label][p]:>12}" for p in labels)
        print(row)

    print("\n" + "=" * 90)
    print(f"Model used: {details[0]['probs'] and svc.analyze('test')['model_name']}")
    print("=" * 90 + "\n")

    # Also try sklearn if available for cross-check
    try:
        from sklearn.metrics import classification_report
        print("\n[sklearn classification_report]")
        print(classification_report(y_true, y_pred, labels=labels, digits=4))
    except ImportError:
        pass

    # Assert minimum quality bar — the model should be better than random
    assert accuracy >= 0.40, f"Accuracy {accuracy:.2%} is below minimum threshold of 40%"
    assert metrics["macro_f1"] >= 0.35, f"Macro F1 {metrics['macro_f1']:.4f} is below minimum threshold of 0.35"
