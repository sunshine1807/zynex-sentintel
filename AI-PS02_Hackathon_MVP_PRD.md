# Product Requirements Document (PRD)

# AI-PS02: AI-Powered News & Stock Market Risk Alert System

| Document field | Value |
|---|---|
| Version | 1.1 — Hackathon MVP |
| Delivery constraint | 24-hour hackathon |
| Product type | Demonstrable web application / prototype |
| Primary objective | Link financial news to companies, classify sentiment, explain negative-news signals, and display alerts |
| Intended implementers | Claude Code, OpenCode, or a human development team |
| Scope status | MVP only; stretch goals are explicitly separated |

---

## 1. Executive Summary

Build a small, working web application that demonstrates how NLP can turn financial news into company-specific information and potential negative-news attention signals.

A user should be able to open the dashboard, inspect preloaded news or submit an article, see which supported companies are mentioned, view an AI sentiment classification (Positive, Neutral, or Negative), understand a simple and explainable risk score, and receive an in-app alert when a followed company crosses a configured threshold.

This is a **24-hour hackathon prototype**, not a production fintech platform. The priority is a complete, reliable end-to-end demonstration. Use local/sample data and simple implementations wherever possible. Do not spend time on infrastructure or features that are not needed to demonstrate the core idea.

### 1.1 Core product flow

**News article → company matching → sentiment analysis → negative-news score → dashboard → in-app alert**

### 1.2 Success in one sentence

A judge can submit or select a financial-news article and clearly see the system identify relevant companies, classify the article's sentiment, explain its attention score, and create an alert for a watched company when the configured threshold is met.

---

## 2. Problem Statement and Objective

Financial news is published continuously and may discuss several companies or sectors. A person tracking multiple companies can find it difficult to identify relevant coverage and quickly notice potentially concerning news.

The system should:

1. Collect accessible or sample financial news.
2. Identify supported companies/stocks mentioned in each article.
3. Classify article sentiment as Positive, Neutral, or Negative using NLP.
4. Calculate and explain a potential negative-news attention signal.
5. Display the news and analysis in a dashboard.
6. Let a demo user follow companies and receive configurable in-app alerts.

The system is an **information and monitoring aid**. It does not predict future prices, recommend trades, or establish that news caused a market movement.

---

## 3. Hackathon Scope and Priorities

### 3.1 P0 — Required for the MVP

| ID | Capability | Minimum acceptable implementation |
|---|---|---|
| P0-1 | News data | Preloaded sample articles plus a manual article submission form |
| P0-2 | Company identification | Matching against a small local company directory and aliases |
| P0-3 | Sentiment | NLP classifier returning Positive, Neutral, or Negative and class probabilities where available |
| P0-4 | Attention score | Deterministic score derived from negative sentiment probability and match confidence |
| P0-5 | Explanation | Short, readable explanation of the match and score calculation |
| P0-6 | Dashboard | News feed, company matches, sentiment, scores, and basic summary counts |
| P0-7 | Watchlist | Add/remove companies for one local demo user |
| P0-8 | In-app alerts | Create an alert when a watched company has qualifying negative news |
| P0-9 | Persistence | Keep articles, analysis, watchlist, settings, and alerts across restarts |
| P0-10 | Validation | Run a small labelled sentiment evaluation and core workflow tests |

### 3.2 P1 — Only after all P0 requirements work

- Sentiment distribution chart.
- Company-specific news filter and basic company detail panel.
- Date-range filter.
- Simple sentiment counts over time, if timestamps are available.

### 3.3 P2 — Stretch goals; do not start early

- Live RSS/news ingestion.
- Advanced named-entity recognition (NER).
- Indirect company/sector impact mapping.
- Company-specific alert thresholds.
- Historical price data displayed beside news.
- More sophisticated trend analytics.

### 3.4 Explicitly out of scope

Do **not** build these for the 24-hour MVP:

- User registration, login, password reset, or role-based access.
- Multiple real users or multi-tenant permissions.
- Paid news or market-data APIs.
- Real-time stock exchange integration or trading functionality.
- Stock-price prediction, buy/sell recommendations, or portfolio management.
- Custom model training or fine-tuning.
- Complex distributed architecture, message queues, microservices, or cloud infrastructure.
- Email, SMS, browser-push, or mobile notifications.
- Production-grade observability, deployment automation, or security program.
- Full NER pipeline if a curated alias matcher is sufficient.

**Scope rule:** Do not add a feature unless it directly supports a P0 requirement or is a quick P1 improvement after P0 is complete.

---

## 4. Target User and Primary Demo Scenario

### 4.1 Target user

A hackathon judge or investor who wants to monitor selected companies and understand the tone and relevance of financial news.

### 4.2 Primary user journey

1. User opens the dashboard and sees preloaded sample articles.
2. User selects an article or submits a headline and article text.
3. The application analyzes the article.
4. The application displays the matched company or companies, the text that triggered each match, sentiment, model confidence/probabilities, and the attention score.
5. User adds one matched company to the watchlist.
6. User sets a negative-news threshold (default: 60).
7. User submits or processes another article about that company.
8. If the new article is Negative and its score meets the threshold, an in-app alert is created once.
9. User opens the alert and navigates to the article analysis.

The complete flow must work with local sample data and without credentials for an external service.

---

## 5. Functional Requirements

### FR-01 — News collection and article management (P0)

The MVP must support two input paths:

1. **Seeded sample data:** Load a small curated set of demonstration articles at setup or first run.
2. **Manual input:** Let the user submit an article through the UI.

Each article should store:

- `id`
- `title` (required)
- `content` or `summary` (required for analysis; allow either)
- `source_name` (optional; use a clear value such as `Demo input` when user-entered)
- `source_url` (optional)
- `published_at` (optional)
- `created_at` / ingestion timestamp
- `is_demo` (boolean)
- `content_hash` or equivalent deduplication key

Requirements:

- Validate that a title and some analyzable text are supplied.
- Do not require a live feed or external API.
- Mark synthetic/demo articles visibly as demo data. Do not invent a publisher or imply synthetic content is real reporting.
- Prevent the same article from being unnecessarily inserted and analyzed repeatedly. A practical MVP approach is URL matching when a URL exists, otherwise a normalized title/content hash.
- Store article input and analysis results so refreshing the page does not trigger inference again.

**Acceptance criteria**

- A user can view seeded articles after startup.
- A user can submit an article from the UI.
- Missing title or missing article text produces a useful validation message.
- The application identifies likely duplicates and avoids duplicate alert generation.
- The dashboard still works with external network access disabled.

### FR-02 — Company directory and matching (P0)

Use a small local company directory. Include at least 8–10 familiar companies across multiple sectors so the demo can show different matches. The directory should contain:

- Company display name.
- Ticker symbol.
- Sector.
- Exchange, if known and useful.
- Aliases / alternative names.

Suggested seed companies include Apple (AAPL), Microsoft (MSFT), NVIDIA (NVDA), Tesla (TSLA), Amazon (AMZN), Alphabet/Google (GOOGL/GOOG), Meta (META), and JPMorgan Chase (JPM). These are examples; use consistent identifiers in the seed file/database.

Matching behavior:

1. Match exact company names and configured aliases, case-insensitively.
2. Match ticker symbols only as standalone tokens and only when the symbol is unambiguous in the configured directory.
3. Return zero, one, or multiple company matches.
4. Store the matched phrase and match method (`company_name`, `alias`, or `ticker`).
5. Store a deterministic match-confidence value for score calculation.
6. Avoid guessing a company from a vague sector reference. Sector-only impact mapping is a stretch goal.

Suggested deterministic confidence values (keep these consistent and document any changes):

| Match method | Match confidence |
|---|---:|
| Exact full company name | 0.98 |
| Configured alias | 0.95 |
| Standalone ticker token | 0.90 |

These are rule-based match-strength values, not statistically calibrated probabilities. In the UI call them **match confidence** or **match strength**, and explain that they are heuristic.

**Acceptance criteria**

- An article mentioning `NVIDIA` matches NVIDIA / NVDA.
- An article mentioning two supported companies returns both matches.
- A common word or partial ticker does not create an obvious false match.
- The UI shows the matched company, ticker, matched phrase, and match method.
- An article with no supported company match is still saved and can show `No supported company match found`.

### FR-03 — Sentiment classification (P0)

Classify the article text into exactly one of:

- `Positive`
- `Neutral`
- `Negative`

Use a pretrained financial sentiment model when practical. A suitable starting point is a FinBERT-family model such as `ProsusAI/finbert`, provided it can be loaded and run in the hackathon environment. Do not train a model from scratch.

Implementation requirements:

- Put model loading and inference behind one small service/module so the rest of the application does not depend on a particular model library.
- Run inference on the headline plus available article text/summary. Avoid sending only the headline when a body is available.
- Save the predicted label, model name, analysis timestamp, and class probabilities where available.
- If the model returns probabilities, ensure they are normalized/valid and preserve the mapping between labels and probabilities.
- Cache/persist results; do not re-run the model on every dashboard refresh.
- Show model loading or inference errors clearly.

Fallback policy:

- If the pretrained model cannot be downloaded or loaded, the app may use a clearly labelled local fallback only to keep the demo running.
- Never label keyword/rule-based fallback output as FinBERT or as transformer inference.
- The README and UI must make the active analysis method clear.
- Prefer a working pretrained model over a fallback whenever the environment supports it.

Example response shape (illustrative values only):

```json
{
  "sentiment": "Negative",
  "probabilities": {
    "positive": 0.03,
    "neutral": 0.06,
    "negative": 0.91
  },
  "model_name": "ProsusAI/finbert"
}
```

**Important limitation:** MVP sentiment is article-level. If an article mentions several companies, the same article-level sentiment may be associated with each matched company. The UI must not claim that the model has independently assessed sentiment toward each company unless company-level/targeted sentiment analysis is actually implemented.

**Acceptance criteria**

- Every successfully analyzed article has exactly one valid sentiment label.
- The active model/method is identifiable.
- Probabilities are displayed when supplied by the classifier.
- Model errors do not crash the entire application.
- Results persist after refresh/restart.

### FR-04 — Negative-news attention score (P0)

For each article-company match, calculate a simple score:

`attention_score = round(100 × negative_probability × match_confidence)`

Where:

- `negative_probability` is the model's negative-class probability from 0 to 1.
- `match_confidence` is the deterministic match-strength value from FR-02, from 0 to 1.
- `attention_score` is an integer from 0 to 100.

If the sentiment model does not provide class probabilities, do not silently fabricate them. In that case, either use a documented fallback score method or mark the attention score as unavailable. The preferred P0 implementation is to use a classifier that returns probabilities.

Risk/attention bands:

| Score | Display band |
|---:|---|
| 0–39 | Low |
| 40–69 | Medium |
| 70–100 | High |

Use wording such as **Negative-news attention score** in explanatory text. A compact `Risk` label may be used in the interface to match the challenge wording, but the detail/help text must clarify what it means.

The score measures the strength of a negative-news signal under this simple formula. It is **not**:

- The probability that a stock price will fall.
- A measure of expected financial loss.
- A buy/sell recommendation.
- Proof of future market movement.

For every score, display the inputs and a brief explanation, for example:

> Negative sentiment probability: 0.91. NVIDIA match strength: 0.95. Attention score: 86/100 (High).

**Acceptance criteria**

- The score is calculated from stored probabilities and match strength.
- The score is reproducible and bounded between 0 and 100.
- The interface shows the band and calculation factors.
- No score is shown as a stock-price prediction.

### FR-05 — Dashboard and article details (P0)

Build one clean, responsive dashboard. Do not build a large collection of separate pages unless it makes the UI materially simpler. A single-page layout with tabs or a compact sidebar is acceptable.

Dashboard must include:

**A. Summary cards**

- Total articles analyzed.
- Number of supported companies identified.
- Positive article count.
- Neutral article count.
- Negative article count.
- High attention-signal count.

Counts must be derived from stored records, not hardcoded demo numbers.

**B. News feed**

Each article row/card must show:

- Headline.
- Source/demo label.
- Publication time, if available.
- Matched companies/tickers or a no-match state.
- Sentiment label.
- Negative probability/confidence, when available.
- Highest or per-company attention score, clearly identified.
- Link to article details or expandable analysis.

**C. Basic filters**

At minimum:

- Search by headline/company/ticker.
- Filter by sentiment.
- Filter by company/watchlist.

A risk-band or date filter is P1 unless already trivial to add.

**D. Article detail / expanded analysis**

Show:

- Headline and available text/summary.
- Source and external URL, if present.
- Publication/ingestion time.
- Detected company matches and evidence.
- Sentiment label and probabilities.
- Model/method name.
- Each matched company's attention score and band.
- Human-readable score explanation.

**Acceptance criteria**

- Dashboard cards and news feed use database/API data.
- Search and required filters work together.
- Article details expose the underlying match and sentiment evidence.
- Empty, loading, and error states are handled.
- Layout remains usable at common desktop and mobile widths.

### FR-06 — Single-user watchlist (P0)

No authentication is required. Treat the local installation as one demo user.

Requirements:

- Show supported companies in a simple company selector/list.
- Allow add/remove from watchlist.
- Persist the watchlist locally in the database.
- Allow the dashboard/news feed to show or filter followed companies.

**Acceptance criteria**

- A user can follow and unfollow a company.
- The selection survives an application restart.
- News for followed companies can be viewed or filtered.

### FR-07 — Configurable in-app alerts (P0)

Implement only in-app alerts. No email, SMS, or push delivery.

Settings:

- One global negative-news threshold, default `60` on a 0–100 scale.
- A simple control (number input, slider, or select) to change and save it.

Alert rule:

`Create alert when: company is watched AND sentiment is Negative AND company attention_score >= configured_threshold`

Requirements:

- Evaluate the rule once after a new article's analysis has completed.
- Generate one alert per unique article-company pair for the demo user.
- Do not create alerts on every page refresh.
- Alert includes company/ticker, headline, score, band, timestamp, and link/reference to the article.
- Allow the user to mark an alert as read.
- If the threshold is changed later, do not retroactively create alerts for old articles unless the user explicitly re-runs analysis; keep MVP behavior simple and document it.

**Acceptance criteria**

- A watched company's qualifying negative article creates an alert.
- An article below the threshold does not create an alert.
- Neutral/Positive articles do not create negative-news alerts.
- An unwatched company does not trigger an alert.
- Duplicate processing does not create duplicate alerts.
- Alerts can be viewed and marked read.

### FR-08 — Basic visual report (P1)

After P0 is complete, add:

- One sentiment-distribution chart.
- One company-wise count or sentiment chart.

The chart must use real stored analysis results. Do not block P0 to build charts. Historical trend lines are optional and should be added only if time remains.

---

## 6. UX and Screen Specification

A compact app with three main areas is enough:

### 6.1 Dashboard

- App title and short description.
- Summary statistic cards.
- Recent news list.
- Visible sentiment and attention indicators.
- Quick watchlist filter.
- Recent alerts preview.

### 6.2 News analysis / submit article

- Form fields: headline, article text or summary, source name, source URL (optional), publication date (optional).
- Analyze/submit button and clear processing state.
- Result panel: matched companies, sentiment, probabilities, attention score, explanation.
- Validation and model-error messages.

The form should be usable for a live judge demonstration.

### 6.3 Watchlist and alerts

- Company list with follow/unfollow controls.
- Global negative-news threshold setting.
- Alert list with read/unread state.
- Selecting an alert opens the related article analysis.

Use consistent colors/icons for Positive, Neutral, Negative and Low/Medium/High. Do not rely on color alone; include text labels. Prioritize legibility over decorative effects.

---

## 7. Technical Approach (Pragmatic Defaults)

### 7.1 Respect the existing repository

Before creating files or choosing dependencies:

1. Inspect the current repository and identify the existing language, framework, and run commands.
2. Reuse an existing working stack if one is already present.
3. Do not rewrite or replace a working project just to match the suggested stack below.
4. If the repository is empty, use a simple stack that can be completed quickly.

### 7.2 Suggested default stack for an empty repository

| Layer | Suggested choice |
|---|---|
| Frontend | React + TypeScript + Vite |
| Styling | Tailwind CSS or existing component library |
| Charts | Recharts (P1 only) |
| Backend | Python + FastAPI |
| NLP | Hugging Face Transformers + PyTorch, if practical in the environment |
| Model | FinBERT-family pretrained financial sentiment classifier |
| Database | SQLite |
| ORM/data access | SQLAlchemy or straightforward SQLite access |
| Validation | Pydantic |
| Tests | Pytest; frontend tests only where useful/time allows |

This is a suggested path, not a requirement to replace existing technologies. Avoid Docker, Redis, Celery, Kubernetes, and other infrastructure unless the repository already uses them and they materially simplify development.

### 7.3 Logical processing flow

```text
Seeded sample data / Manual article form
                 |
                 v
        Validate and normalize
                 |
                 v
            Deduplicate
                 |
                 v
      Match companies and aliases
                 |
                 v
       Run financial sentiment NLP
                 |
                 v
    Calculate per-company attention score
                 |
                 v
       Generate qualifying alerts
                 |
                 v
          Save results to SQLite
                 |
                 v
      Dashboard / Article details / Alerts
```

### 7.4 Suggested simple project structure

Adapt to the repository; do not create needless layers.

```text
project/
  frontend/                 # React app, if separate frontend is used
    src/
      components/
      pages/                # or a single dashboard view
      services/             # API client
  backend/                  # FastAPI app, if separate backend is used
    app/
      main.py
      api/                   # route handlers
      services/
        news_service.py
        company_matcher.py
        sentiment_service.py
        risk_service.py
        alert_service.py
      db/                    # models, connection, initialization
      seed/                  # companies and demo articles
    tests/
  README.md
  .env.example
```

A single full-stack framework or a simpler folder layout is acceptable if it enables faster delivery.

---

## 8. Minimal Data Model

Use SQLite or the repository's existing local database. The data model should be small; do not build a generalized user-management system.

### 8.1 `companies`

| Field | Type | Notes |
|---|---|---|
| `id` | integer / UUID | Primary key |
| `name` | text | Display name |
| `ticker` | text | Ticker |
| `sector` | text | Optional |
| `exchange` | text | Optional |
| `aliases` | JSON/text or related table | Search aliases |

### 8.2 `articles`

| Field | Type | Notes |
|---|---|---|
| `id` | integer / UUID | Primary key |
| `title` | text | Required |
| `content` | text | Required if summary absent |
| `source_name` | text | Optional |
| `source_url` | text | Optional; unique when present where practical |
| `published_at` | datetime | Optional |
| `created_at` | datetime | Required |
| `is_demo` | boolean | Identifies synthetic/sample data |
| `content_hash` | text | Deduplication |
| `sentiment` | text | Positive / Neutral / Negative |
| `positive_probability` | real | Optional if unavailable |
| `neutral_probability` | real | Optional if unavailable |
| `negative_probability` | real | Optional if unavailable |
| `model_name` | text | Active model/method |
| `analyzed_at` | datetime | Optional until analyzed |

### 8.3 `article_company_matches`

| Field | Type | Notes |
|---|---|---|
| `id` | integer / UUID | Primary key |
| `article_id` | foreign key | Article |
| `company_id` | foreign key | Matched company |
| `matched_text` | text | Evidence phrase |
| `match_type` | text | Name / alias / ticker |
| `match_confidence` | real | Heuristic value |
| `attention_score` | integer | 0–100 |
| `attention_band` | text | Low / Medium / High |

Enforce uniqueness for `(article_id, company_id)` for this MVP.

### 8.4 `watchlist`

| Field | Type | Notes |
|---|---|---|
| `id` | integer / UUID | Primary key |
| `company_id` | foreign key | Followed company; unique |
| `created_at` | datetime | Optional |

### 8.5 `settings`

Store one global threshold, default `60`. This can be a one-row settings table or a local configuration record.

### 8.6 `alerts`

| Field | Type | Notes |
|---|---|---|
| `id` | integer / UUID | Primary key |
| `article_id` | foreign key | Trigger article |
| `company_id` | foreign key | Affected matched company |
| `attention_score` | integer | Score at alert creation |
| `message` | text | Human-readable alert |
| `is_read` | boolean | Default false |
| `created_at` | datetime | Creation time |

Enforce uniqueness for `(article_id, company_id)` so analysis retries do not create duplicate alerts.

---

## 9. Minimal API Contract (If Using a Separate Backend)

Exact route naming may be adjusted, but the frontend must have equivalent functionality.

| Method | Endpoint | Purpose |
|---|---|---|
| `GET` | `/api/dashboard` | Summary counts and recent items |
| `GET` | `/api/news` | List articles; support basic query/filter parameters |
| `POST` | `/api/news` | Submit and analyze an article, or create then analyze |
| `GET` | `/api/news/{id}` | Article plus company matches and analysis |
| `GET` | `/api/companies` | List supported companies and watchlist state |
| `POST` | `/api/watchlist/{company_id}` | Follow company |
| `DELETE` | `/api/watchlist/{company_id}` | Unfollow company |
| `GET` | `/api/alerts` | List alerts |
| `PATCH` | `/api/alerts/{id}` | Mark an alert read/unread |
| `GET` | `/api/settings` | Read threshold |
| `PATCH` | `/api/settings` | Update threshold |

The `POST /api/news` response should include the created article, sentiment result, company matches, attention scores, and any newly created alerts, or provide a clear status/polling strategy if analysis is asynchronous.

Use request validation and clear error responses. Do not build a complex API versioning scheme for this prototype.

---

## 10. Sample Data and Demo Readiness

The application must contain enough sample material to demonstrate all three sentiment labels and multiple company matches.

Recommended minimum:

- 8–10 seeded companies.
- 12–20 demo articles.
- Examples across Positive, Neutral, and Negative sentiment.
- At least two articles that match multiple companies.
- At least one article that matches no supported company.
- At least two negative articles that can trigger an alert after a company is added to the watchlist.

Sample content may be synthetic. If synthetic, mark it as `Demo data` in the UI and README. Do not present fabricated content as a genuine published news report. Avoid asserting that a real-world event happened unless the article is sourced and verified.

Seed data should be deterministic and reloadable through one documented command or startup routine. Avoid reseeding duplicate rows on every application restart.

---

## 11. Sentiment Evaluation and Testing

### 11.1 Sentiment evaluation

Include a small labelled evaluation file/script. Aim for at least 30 labelled examples, with all three classes represented. Use genuine labelled samples where available; otherwise clearly identify any manually authored examples and their limitations.

Run the active classifier over the examples and report metrics actually measured:

- Accuracy.
- Precision, recall, and F1 by class, if practical.
- Macro F1.
- Confusion matrix, if practical.

Do not claim that the sample evaluation proves real-world financial performance. Do not invent metrics. Record the model name, evaluation sample count, label source, and command used to run evaluation.

### 11.2 Core functional checks

At minimum, verify the following manually or with automated tests:

1. Application starts and initializes the database.
2. Seed data loads without creating duplicates on restart.
3. Manual article submission validates required fields.
4. Duplicate article detection works.
5. Exact company-name and alias matching work.
6. Standalone ticker matching works without obvious substring false positives.
7. Multiple company matches are stored.
8. No-match articles are handled gracefully.
9. Sentiment output is one of the three allowed labels.
10. Probabilities are available and valid when the model supports them.
11. Attention score calculation is correct and bounded.
12. A watched company with qualifying negative news creates an alert.
13. A below-threshold, positive, neutral, or unwatched-company article does not create an alert.
14. Reprocessing an article does not create a duplicate alert.
15. Watchlist and threshold persist after restart.
16. Marking an alert as read persists.
17. Dashboard totals reflect stored records.

### 11.3 Example deterministic scoring test

Given:

- Negative probability = `0.80`
- Match confidence = `0.95`

Expected:

- Attention score = `round(100 × 0.80 × 0.95) = 76`
- Attention band = `High`

This test checks the scoring implementation; it is not an expected sentiment-model prediction.

---

## 12. Error Handling and Fallback Behavior

The prototype must remain usable when something goes wrong.

- **Model cannot load:** Show a visible model status/error. Use a documented fallback only if necessary to preserve the demonstration. Label fallback results accurately.
- **No company found:** Save and display the article with a no-match state; do not invent a company association.
- **Missing article text:** Ask for either content or a summary; do not analyze an empty string.
- **Missing publication date:** Use ingestion time for ordering and label it accordingly.
- **No probability output:** Do not fabricate a negative probability; show score unavailable or use an explicitly documented alternative.
- **Duplicate input:** Inform the user and show the existing record where possible.
- **External source unavailable:** Continue using seeded and manually entered data.
- **Empty database:** Show a helpful empty state and a way to load demo data.

---

## 13. Non-Functional Requirements (MVP Level)

These are intentionally lightweight.

- **Runnable locally:** A judge/developer can start the app using README instructions.
- **Responsive enough for demo:** The main dashboard works on a laptop and common mobile viewport.
- **Persistence:** Core records survive application restart.
- **Reasonable responsiveness:** Seeded dashboard data should load without a noticeable delay. Avoid repeated model inference on refresh.
- **Basic input safety:** Validate and safely render user-supplied article text. Do not render raw article HTML as executable content.
- **Clear provenance:** Distinguish source-backed articles from synthetic/demo/manual entries.
- **No secrets in repository:** Provide `.env.example` only if environment variables are needed.
- **Maintainability sufficient for a prototype:** Keep matching, sentiment, scoring, and alert rules in separate functions/modules where practical. Do not over-engineer abstractions.

---

## 14. 24-Hour Build Plan

The time boxes are guidance, not permission to leave P0 incomplete. Reallocate time based on the existing repository and team strengths.

| Time | Focus | Expected outcome |
|---|---|---|
| Hours 0–2 | Inspect repo, choose minimal stack, start app, create DB and seed data | App boots and sample news appears |
| Hours 2–6 | Company directory/matching and sentiment model integration | Article analysis returns companies and sentiment |
| Hours 6–8 | Attention score, explanation, persistence, deduplication | Complete backend analysis pipeline |
| Hours 8–13 | Dashboard, news feed, article analysis view, manual input | Judge can inspect and submit articles |
| Hours 13–16 | Watchlist, threshold setting, in-app alerts | Full core user journey works |
| Hours 16–18 | Basic chart/filter polish (only if P0 is working) | Improved demo clarity |
| Hours 18–21 | Functional tests, evaluation script, bug fixing | Stable end-to-end flow |
| Hours 21–24 | Demo dataset, UX polish, README, rehearsal | Repeatable final demonstration |

**Stop rule:** If the team is behind schedule, drop P1/P2 work first. Do not drop company matching, sentiment analysis, score explanation, dashboard, or alert workflow.

---

## 15. Definition of Done

The MVP is complete when every P0 item below works in the running application:

- [ ] The application starts locally using documented commands.
- [ ] Seeded sample articles are visible.
- [ ] A user can submit a new article.
- [ ] The article is matched against the supported company directory.
- [ ] The system returns Positive, Neutral, or Negative sentiment using the identified active analysis method.
- [ ] The application stores and displays class probabilities when available.
- [ ] A per-company attention score and band are calculated from explicit inputs.
- [ ] The UI explains the company match and score.
- [ ] Dashboard statistics and news cards are data-driven.
- [ ] Search/filter by company and sentiment works.
- [ ] A user can follow and unfollow companies.
- [ ] The global negative-news threshold can be changed and persisted.
- [ ] A qualifying negative article for a watched company creates an in-app alert.
- [ ] Alerts do not duplicate when an article is refreshed or reprocessed.
- [ ] Alerts can be opened and marked read.
- [ ] Core data survives an application restart.
- [ ] A labelled sentiment evaluation can be run and its actual results reported.
- [ ] README explains setup, run commands, seed data, model/fallback behavior, and known limitations.

A static dashboard with hardcoded analysis is **not** complete. An ML script without a usable dashboard and alert workflow is also **not** complete.

---

## 16. Instructions to Claude Code / OpenCode

Treat this PRD as the scope boundary for the hackathon. Execute the project in small, verifiable steps.

### Step 1 — Inspect before changing

- Inspect the repository tree, package files, dependencies, existing UI, and run scripts.
- Identify what already works.
- Preserve existing conventions and components when sensible.
- If the repository is empty, choose the simplest viable stack.
- Do not ask the user to choose between technologies when a reasonable default can be selected from the repository.

### Step 2 — Produce a short implementation checklist

Before coding, map the PRD P0 items to concrete tasks/files. Keep this checklist brief. Do not spend a large part of the hackathon creating planning documents.

### Step 3 — Build a vertical slice first

Implement one article end to end:

1. Submit or load the article.
2. Match a company.
3. Run sentiment inference.
4. Calculate attention score.
5. Save results.
6. Return them to the UI.
7. Display the explanation.

Verify this slice before expanding the dashboard.

### Step 4 — Complete the P0 workflow

Add the news feed, watchlist, threshold setting, and in-app alerts. Keep the implementation simple and local.

### Step 5 — Test and polish

Run the P0 tests and sentiment evaluation. Fix blocking issues. Add charts or other P1 improvements only if the core workflow is stable.

### Mandatory engineering constraints

- Do not implement out-of-scope production features.
- Do not add infrastructure without a clear MVP need.
- Do not train a custom model.
- Do not replace the current stack unnecessarily.
- Do not hardcode predicted sentiment or risk values as if they were model results.
- Do not conceal model failures or label fallback output as transformer inference.
- Do not fabricate sources, article publication details, model metrics, or market events.
- Do not present the attention score as a stock-price forecast or investment recommendation.
- Do not leave a P0 feature as a nonfunctional button or TODO.
- Prefer a simple feature that works over a sophisticated feature that may not be completed.

### Final handoff from the coding agent

At the end, report:

1. What P0 features work.
2. How to run the frontend/backend (or the single app).
3. Where the sample data lives and how to reload it.
4. Which sentiment model/method actually ran and whether a fallback was used.
5. The tests executed and their pass/fail results.
6. Sentiment evaluation sample size and measured metrics.
7. Known limitations or incomplete requirements.
8. The exact demo sequence to show the end-to-end workflow.

Only claim completion for behavior that was actually implemented and verified.

---

## 17. Demo Script for Judges

Use this repeatable sequence during the final presentation:

1. Open the dashboard and point out the seeded news articles and sentiment summary.
2. Open a sample article and show the matched company/ticker and matched phrase.
3. Show the model's sentiment label and class probabilities.
4. Explain the attention score using negative probability × match strength.
5. Add the company to the watchlist and set the threshold to a known value (for example, 60).
6. Submit a second negative article for that company with a score above the threshold.
7. Open the newly generated in-app alert.
8. Show that the alert links back to the article and that the alert can be marked read.
9. Briefly show the labelled model-evaluation results and explain the limits of the prototype.

Keep the demo short and deterministic. Prepare a known sample article that triggers the alert so the live demonstration does not depend on a lucky model prediction.

---

## 18. Product and Responsible-Use Guardrails

- The product provides news monitoring, not investment advice.
- Sentiment confidence is not the probability of a stock moving up or down.
- The attention score is not a market-risk probability or a price target.
- Article-level sentiment may not reflect sentiment toward every company mentioned.
- Direct company mentions must be distinguished from indirect sector-level hypotheses.
- Historical price changes, if ever shown, must be displayed alongside news without implying causation.
- Keep source name, URL, and publication timestamp visible when available.
- Clearly label synthetic, sample, and manually entered content.
- Never fabricate live data, source attribution, evaluation results, or model outputs.

---

## 19. Final Scope Decision

For this 24-hour hackathon, the team is building **one focused, local-first AI news analysis MVP**. The deliverable is not a production platform.

The only mandatory product loop is:

**Submit/view news → identify company → classify sentiment → calculate and explain attention score → show it on dashboard → alert on qualifying negative news for a watched company.**

Everything else is optional. Complete, test, and rehearse this loop before attempting stretch goals.
