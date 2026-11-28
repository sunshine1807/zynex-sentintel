"""Seed data for demo articles."""

import hashlib


def _hash(title: str, content: str) -> str:
    normalized = (title.strip().lower() + "|" + content.strip().lower())
    return hashlib.sha256(normalized.encode("utf-8")).hexdigest()


SEED_ARTICLES = [
    # --- Positive ---
    {
        "title": "Apple Reports Record Q4 Revenue Driven by iPhone and Services Growth",
        "content": (
            "Apple Inc reported record fourth-quarter revenue of $94.9 billion, "
            "beating analyst expectations by a wide margin. Services revenue hit an "
            "all-time high as the installed base of active devices continued to grow. "
            "CEO Tim Cook expressed confidence in the company's product pipeline."
        ),
        "source_name": "Reuters",
        "is_demo": True,
    },
    {
        "title": "NVIDIA Surges After Data Center Revenue Doubles Year-Over-Year",
        "content": (
            "NVIDIA Corporation posted blowout earnings with data center revenue "
            "doubling compared to the same quarter last year. The chipmaker's GPUs "
            "continue to dominate AI training and inference workloads. Analysts have "
            "raised price targets across the board."
        ),
        "source_name": "Bloomberg",
        "is_demo": True,
    },
    {
        "title": "Microsoft Cloud Business Hits $40 Billion Annual Run Rate",
        "content": (
            "Microsoft's Azure cloud platform and broader commercial cloud offerings "
            "have surpassed a $40 billion annual run rate. The company saw strong "
            "enterprise adoption of its AI-powered Copilot tools. Investors rewarded "
            "the stock with a 5% after-hours gain."
        ),
        "source_name": "CNBC",
        "is_demo": True,
    },
    {
        "title": "Amazon Web Services Expands With New AI-Optimized Data Centers",
        "content": (
            "Amazon.com announced plans to invest $15 billion in new AI-optimized "
            "data centers across three continents. AWS remains the dominant cloud "
            "infrastructure provider with steady market share gains. The expansion "
            "signals growing enterprise demand for generative AI workloads."
        ),
        "source_name": "TechCrunch",
        "is_demo": True,
    },
    # --- Neutral ---
    {
        "title": "Federal Reserve Holds Interest Rates Steady at September Meeting",
        "content": (
            "The Federal Reserve held its benchmark interest rate unchanged at its "
            "September policy meeting, in line with market expectations. Chair Powell "
            "signaled the central bank remains data-dependent on future decisions. "
            "Bond and equity markets showed muted reaction to the announcement."
        ),
        "source_name": "Wall Street Journal",
        "is_demo": True,
    },
    {
        "title": "Alphabet Restructures AI Research Division Under DeepMind Leadership",
        "content": (
            "Alphabet Inc is consolidating its AI research efforts under the DeepMind "
            "umbrella in a strategic reorganization. Google Brain researchers will "
            "transition to DeepMind teams over the coming months. The move is intended "
            "to reduce duplication and accelerate product integration."
        ),
        "source_name": "The Verge",
        "is_demo": True,
    },
    {
        "title": "Global Semiconductor Industry Sees Mixed Signals in Q3 Data",
        "content": (
            "The global semiconductor industry reported mixed results in the third "
            "quarter with memory chip demand recovering while analog chips remained "
            "weak. NVIDIA and other AI-focused chipmakers outperformed while legacy "
            "node manufacturers faced inventory headwinds."
        ),
        "source_name": "Semiconductor Engineering",
        "is_demo": True,
    },
    {
        "title": "JPMorgan Analysts Publish 2027 S&P 500 Outlook Report",
        "content": (
            "JPMorgan Chase released its annual market outlook forecasting moderate "
            "returns for the S&P 500 over the next 12 months. The bank's strategists "
            "highlighted valuation concerns but noted supportive earnings growth. "
            "Sector rotation into value stocks was a key theme."
        ),
        "source_name": "Financial Times",
        "is_demo": True,
    },
    # --- Negative ---
    {
        "title": "Tesla Faces Massive Recall Over Autopilot Software Defect",
        "content": (
            "Tesla Inc is recalling 1.8 million vehicles due to a critical defect in "
            "its Autopilot software that may fail to detect obstacles at highway speeds. "
            "The NHTSA investigation found multiple accidents linked to the issue. "
            "Shares dropped 8% in pre-market trading on the news."
        ),
        "source_name": "Associated Press",
        "is_demo": True,
    },
    {
        "title": "Meta Platforms Hit With Record $2.5 Billion EU Antitrust Fine",
        "content": (
            "Meta Platforms was fined a record $2.5 billion by European regulators "
            "for anti-competitive practices in the social media advertising market. "
            "The European Commission found Facebook leveraged its dominant position to "
            "unfairly crush smaller rivals. Meta said it will appeal the decision."
        ),
        "source_name": "Reuters",
        "is_demo": True,
    },
    {
        "title": "Bank of America Reports Surge in Loan Defaults Amid Economic Slowdown",
        "content": (
            "Bank of America disclosed a sharp increase in consumer and commercial "
            "loan defaults in its latest quarterly filing. The bank set aside an "
            "additional $3.2 billion in credit loss reserves, far exceeding analyst "
            "estimates. Executives warned the deterioration could worsen if the "
            "economy continues to slow."
        ),
        "source_name": "Bloomberg",
        "is_demo": True,
    },
    {
        "title": "Johnson & Johnson Loses Landmark Talc Lawsuit, Faces $6 Billion Liability",
        "content": (
            "Johnson & Johnson suffered a major legal defeat as a jury ordered the "
            "company to pay $6 billion in damages in a talc-related cancer lawsuit. "
            "J&J's attempt to resolve claims through bankruptcy was rejected by the "
            "court. Shares fell 6% as analysts reassessed total litigation exposure."
        ),
        "source_name": "CNBC",
        "is_demo": True,
    },
    {
        "title": "Apple Supplier Crisis Threatens Holiday iPhone Production Targets",
        "content": (
            "Apple Inc is facing severe supply chain disruptions as a key Asian "
            "semiconductor supplier halted production at two major facilities. "
            "Industry sources estimate iPhone production could fall 20% short of "
            "holiday quarter targets. Apple shares declined 4% on the report."
        ),
        "source_name": "Nikkei Asia",
        "is_demo": True,
    },
    # --- Mixed / No company ---
    {
        "title": "Oil Prices Spike After OPEC+ Announces Surprise Production Cuts",
        "content": (
            "Crude oil prices surged over 7% after OPEC+ members agreed to an "
            "unexpected 1.5 million barrel per day production cut. Energy stocks "
            "rallied broadly while airlines and transportation companies fell on "
            "higher fuel cost expectations."
        ),
        "source_name": "Reuters",
        "is_demo": True,
    },
    {
        "title": "Tech Giants Face Bipartisan Congressional Push for AI Regulation",
        "content": (
            "A bipartisan group of senators introduced legislation that would impose "
            "new safety and transparency requirements on AI systems developed by "
            "companies including Google, Microsoft, Meta, and Amazon. The bill would "
            "create a federal AI oversight body with enforcement powers."
        ),
        "source_name": "Politico",
        "is_demo": True,
    },
]

# Pre-compute content hashes
for article in SEED_ARTICLES:
    article["content_hash"] = _hash(article["title"], article["content"])
