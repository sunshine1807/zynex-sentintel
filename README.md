# AI-Powered News & Stock Market Risk Alert System

Real-time financial news analysis that detects company mentions, scores sentiment with FinBERT, and generates risk alerts for watchlisted stocks.

---

## Features

- **FinBERT Sentiment Analysis** -- Classifies news as positive/neutral/negative using ProsusAI/finbert, a transformer model fine-tuned on financial text.
- **Company Entity Matching** -- Automatically detects company mentions by name, ticker, and aliases with confidence scoring.
- **Attention Score & Risk Bands** -- Combines sentiment severity and match confidence into a 0-100 attention score (Low / Medium / High).
- **Watchlist & Alerts** -- Watch specific companies; receive alerts when high-risk articles are detected.
- **Dashboard** -- Aggregated view of article counts, sentiment distribution, and recent alerts.
- **Article Submission** -- Submit custom articles for instant analysis through the UI or API.
- **Seed Data** -- 10 pre-loaded companies and 15 demo articles analyzed on first startup.
- **Keyword Fallback** -- If the FinBERT model fails to load, sentiment falls back to keyword-based heuristics so the system remains functional.

---

## Tech Stack

| Layer     | Technology                                                      |
|-----------|-----------------------------------------------------------------|
| Backend   | Python 3.14, FastAPI, SQLAlchemy, SQLite                        |
| NLP Model | ProsusAI/finbert (HuggingFace Transformers, PyTorch)            |
| Frontend  | React 19, TypeScript, Vite, Tailwind CSS v4, Recharts           |
| Icons     | Lucide React                                                    |
| Fonts     | Outfit, Instrument Serif, DM Mono                               |
| Theme     | Dark "Sentinel" financial terminal aesthetic                     |

---

## Setup

### Prerequisites

- Python 3.10+
- Node.js 18+
- pip

### Backend

```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

On first startup the server will:

1. Create the SQLite database (`backend/data/news_alerts.db`).
2. Seed 10 companies and add the first 5 to your watchlist.
3. Download the ProsusAI/finbert model (~440 MB) if not already cached.
4. Analyze 15 demo articles through the full pipeline (sentiment, matching, scoring, alerts).

This takes 1-3 minutes on the first run depending on network and hardware. Subsequent starts are fast.

### Frontend (development)

```bash
cd frontend
npm install
npm run dev
```

The dev server runs on `http://localhost:5173` and proxies API calls to the backend at `http://localhost:8000`.

### Frontend (production build)

```bash
cd frontend
npm run build
```

The build output goes to `frontend/dist/`. When that directory exists, the FastAPI backend serves it automatically -- no separate frontend server needed. Just run:

```bash
cd backend
uvicorn app.main:app --port 8000
```

Then open `http://localhost:8000`.

---

## Seed Data

Seed data loads automatically on first startup when the database is empty:

- **10 companies**: Apple, Microsoft, Tesla, Amazon, Google, JPMorgan Chase, Goldman Sachs, Meta Platforms, NVIDIA, Johnson & Johnson.
- **15 demo articles**: A mix of positive, negative, and neutral financial news covering earnings, lawsuits, FDA approvals, market reactions, and more.
- **Default watchlist**: The first 5 companies are watchlisted by default.
- **Default alert threshold**: Attention score >= 60.

To reset, delete `backend/data/news_alerts.db` and restart the server.

---

## Sentiment Model

The system uses **ProsusAI/finbert**, a BERT model fine-tuned on financial sentiment data. It classifies text into three categories with probability scores:

- **Positive** -- favorable financial news
- **Neutral** -- factual reporting without strong sentiment
- **Negative** -- unfavorable financial news (risk signals)

If the model fails to download or load (e.g., no GPU, no internet), the system falls back to a keyword-based classifier and logs a warning. The `model_name` field on each article indicates which method was used.

---

## API Endpoints

All endpoints are prefixed with `/api`.

| Method   | Endpoint                   | Description                                |
|----------|----------------------------|--------------------------------------------|
| `GET`    | `/api/dashboard`           | Aggregated stats and recent alerts         |
| `GET`    | `/api/news`                | List articles (filter by search, sentiment, company, watchlist) |
| `POST`   | `/api/news`                | Submit a new article for analysis          |
| `GET`    | `/api/news/{id}`           | Get a single article with matches          |
| `GET`    | `/api/companies`           | List all companies with watchlist status    |
| `POST`   | `/api/watchlist/{id}`      | Add a company to the watchlist             |
| `DELETE` | `/api/watchlist/{id}`      | Remove a company from the watchlist        |
| `GET`    | `/api/alerts`              | List all alerts                            |
| `PATCH`  | `/api/alerts/{id}`         | Mark an alert as read/unread               |
| `GET`    | `/api/settings`            | Get all settings                           |
| `PATCH`  | `/api/settings`            | Update a setting (e.g., alert_threshold)   |

Interactive API docs are available at `http://localhost:8000/docs` (Swagger UI).

---

## Running Tests

```bash
cd backend
pytest
```

For sentiment model evaluation (precision, recall, F1 on seed data):

```bash
cd backend
python -m tests.sentiment_eval
```

---

## Demo Script

A 9-step walkthrough for judges:

1. **Start the app** -- `cd backend && uvicorn app.main:app --port 8000`. Open `http://localhost:8000`.
2. **Dashboard** -- Show the dashboard with aggregate stats, sentiment distribution, and recent alerts.
3. **Article list** -- Browse the 15 pre-analyzed articles. Note sentiment badges and attention scores.
4. **Article detail** -- Click an article to see full sentiment probabilities, matched companies, attention scores, and risk explanations.
5. **Filter by sentiment** -- Use the sentiment filter to show only negative articles.
6. **Filter by company** -- Select a company to see all articles mentioning it.
7. **Submit a custom article** -- Go to Submit Article, paste a negative headline (e.g., "Tesla recalls 500,000 vehicles due to safety defect"), submit, and watch the pipeline run in real time.
8. **Check alerts** -- Navigate to Alerts. The newly submitted article should have generated a high-attention alert if a watchlisted company was mentioned.
9. **Manage watchlist** -- Go to Watchlist, add/remove companies, and show how alerts are scoped to watched companies only.

---

## Known Limitations

- **No live news feed** -- Articles must be submitted manually or loaded from seed data. No RSS/API ingestion.
- **SQLite only** -- Single-file database, not suitable for concurrent production workloads.
- **No authentication** -- All endpoints are open. No user accounts or API keys.
- **Model download required** -- First run requires internet access to download the FinBERT model (~440 MB).
- **English only** -- Sentiment analysis is trained on English financial text.
- **No historical price data** -- Attention scores are based on news sentiment only, not correlated with actual stock prices.

---

## Project Structure

```
hackfest/
  backend/
    app/
      main.py                 # FastAPI entry point, lifespan, seed logic
      db/
        database.py           # SQLAlchemy engine, session, init_db
        models.py             # ORM models (Article, Company, Alert, etc.)
      api/
        routes.py             # All API endpoints
        schemas.py            # Pydantic request/response models
      services/
        sentiment_service.py  # FinBERT wrapper + keyword fallback
        company_matcher.py    # Entity matching (name, ticker, alias)
        risk_service.py       # Attention score calculation
        alert_service.py      # Alert generation for watchlisted companies
      seed/
        companies.py          # 10 seed companies
        articles.py           # 15 seed articles
    data/
      news_alerts.db          # SQLite database (auto-created)
    requirements.txt
    tests/
  frontend/
    src/
      App.tsx                 # Router and layout
      main.tsx                # React entry point
      index.css               # Tailwind + Sentinel theme
      pages/
        Dashboard.tsx         # Dashboard view
        ArticleDetail.tsx     # Single article view
        SubmitArticle.tsx     # Article submission form
        Watchlist.tsx         # Company watchlist management
        Alerts.tsx            # Alert list and management
      services/
        api.ts                # Axios API client
    index.html
    package.json
    vite.config.ts
    tailwind.config.*
  README.md
```
