# PROJECT_KNOWLEDGE_BASE.md
# SCRIP — Supply Chain Risk Intelligence Platform
### Single Source of Truth | Last Updated: July 2026

---

## 🧭 START HERE — Understanding This Project

If you are returning to this project or are an AI agent preparing to make changes, read in this order:

```
1. Project Overview (what we are building)
        ↓
2. Master Architecture (how services connect)
        ↓
3. Project Directory Structure (where things live)
        ↓
4. End-to-End Workflow (how data flows)
        ↓
5. Feature Status Matrix (what is done vs planned)
        ↓
6. File-by-File Reference (when actively coding)
        ↓
7. Where Do I Make This Change? (navigation guide)
        ↓
8. AI Development Context (before generating code)
```

---

## 1. Project Overview

**Project Name:** SCRIP — Supply Chain Risk Intelligence Platform

**Purpose:**
An AI-powered platform that monitors global news and geopolitical events to detect
supply-chain disruptions, classify their risk type and severity, and alert organizations
about suppliers that may be affected.

**Problem Being Solved:**
Supply chain managers have no automated way to scan global news 24/7, determine
whether a flood in Surat or a strike in Pune will impact their specific suppliers,
and act before the disruption cascades. SCRIP automates this end-to-end.

**Target Users:** Supply chain managers, procurement teams, logistics analysts
at manufacturing organizations (initially Indian manufacturing sector).

**Current Development Status:** Early/Mid Development.
- ML pipeline (news ingestion → relevance filter → MongoDB): **Partially Implemented**
- Node.js backend (models, routes, services): **Scaffolded, not fully wired**
- React frontend: **Scaffolded only (src/ subdirectories are empty)**
- Authentication: **Designed, not confirmed working end-to-end**
- Risk scoring: **Designed in SCRIP_Technical_Foundation.md, not yet in Python code**

---

## 2. Technology Stack

| Layer | Technology | Version | Purpose |
|---|---|---|---|
| Frontend | React + Vite | React 18, Vite 5 | SPA UI (scaffolded, not populated) |
| Frontend State | Zustand | 4.5 | Client-side auth token + UI state |
| Frontend Data | TanStack Query | 5.45 | Server state caching |
| Frontend Charts | Recharts | 2.12 | Risk score charts |
| Frontend Maps | React-Leaflet + Leaflet | 4.2 + 1.9 | Supplier location map |
| Frontend Forms | react-hook-form + Zod | 7.52 + 3.23 | Form validation |
| Frontend Realtime | socket.io-client | 4.7 | Live alert push |
| Backend | Node.js + Express | Express 4.19, Node ≥20 | REST API, auth, job queue |
| Backend ORM | Mongoose | 8.4 | MongoDB schema + queries |
| Backend Auth | jsonwebtoken + bcryptjs | 9.0 + 2.4 | JWT auth, password hashing |
| Backend Queue | Bull + ioredis | 4.12 + 5.3 | Async ML job queue (Redis-backed) |
| Backend Realtime | Socket.io | 4.7 | WebSocket alert broadcast |
| ML Service | FastAPI + uvicorn | 0.138 + 0.49 | Python NLP/ML API |
| NLP | spaCy (en_core_web_sm) | 3.8 | Tokenization, lemmatization, NER |
| NLP Embeddings | sentence-transformers | 5.6 | Semantic embeddings (planned) |
| ML Framework | scikit-learn | 1.9 | Cosine similarity (planned) |
| Database | MongoDB Atlas | — | Primary data store |
| Database Driver (Python) | motor (async) + pymongo | 3.7 + 4.17 | Python async MongoDB access |
| Database Driver (Node) | Mongoose | 8.4 | Node.js MongoDB ODM |
| External News | Event Registry API | 9.1 | Fetches supply-chain news articles |
| External Disasters | GDACS API | — | Disaster event data (exploration) |
| External Geopolitical | ACLED API | — | Armed conflict data (exploration) |
| External Aviation | OpenSky Network API | — | Aircraft data over Red Sea (exploration) |
| External Maritime | AISStream.io WebSocket | — | Vessel tracking (planned per docs) |
| External BigQuery | Google Cloud BigQuery | — | GDELT event queries (exploration) |
| External Relief | ReliefWeb API | — | Humanitarian reports (exploration) |
| CI | GitHub Actions | — | Syntax check + pytest on push |
| Containerization | Docker + docker-compose | — | Multi-service orchestration (designed) |
| Automation | n8n | — | News fetch + alert email workflows (designed) |
| Python Env | venv | Python 3.12 | Isolated Python dependencies |

---

## 3. Master Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                         BROWSER                                     │
│              React (Vite) — Port 5173                               │
│   [Scaffolded: main.jsx, App.jsx, index.css exist.                  │
│    src/ subdirectories are EMPTY — no components built yet]         │
└──────────────────────────┬──────────────────────────────────────────┘
                           │ HTTP REST + WebSocket (planned)
                           ▼
┌──────────────────────────────────────────────────────────────────────┐
│                    NODE.JS / EXPRESS                                 │
│                    Port 5000                                         │
│  server/src/config/db.js — MongoDB connection test script            │
│  server/package.json — dependencies declared                         │
│  NOTE: server/src/ only has config/db.js — all other src files       │
│        (models, routes, controllers, services) are MISSING from disk │
└─────────────────────────────────┬────────────────────────────────────┘
                                  │ HTTP (planned internal calls)
                                  ▼
┌─────────────────────────────────────────────────────────────────────┐
│                   PYTHON / FASTAPI                                  │
│                   Port 8000                                         │
│                                                                     │
│  IMPLEMENTED:                                                       │
│  • app/main.py — FastAPI app, MongoDB ping on startup               │
│  • app/database.py — Motor async client                             │
│  • app/database_setup.py — Collection + index + schema creation     │
│  • app/nlp/normalizer.py — spaCy lemmatization                      │
│  • app/pipelines/relevance_filter.py — keyword-based classifier     │
│  • app/pipelines/news_ingestion.py — fetch → filter → upsert        │
│  • app/services/event_registry_service.py — Event Registry fetch    │
│  • app/services/news_service.py — query articles by eventUri        │
│  • app/models/__init__.py — spaCy + sentence-transformer loader     │
│  • app/api/health.py — GET /health                                  │
│                                                                     │
│  EXPLORATION ONLY (not wired to main app):                          │
│  • app/api/test_gdacs_*.py, test_acled.py, test_opensky.py,         │
│    test_reliefweb.py, test_merge_news_and_gdlet.py                  │
└──────────────────────┬──────────────────────────────────────────────┘
                       │ motor async driver
                       ▼
┌──────────────────────────────────────────────────────────────────────┐
│                      MONGODB ATLAS                                   │
│              Database: Cluster0 (configured in .env)                 │
│              Collection: news_articles (confirmed created)           │
│              Collections users/suppliers/alerts etc: DESIGNED        │
│              but NOT confirmed created in Atlas                      │
└──────────────────────────────────────────────────────────────────────┘

External Data Sources (Event Registry in use, others exploratory):
  Event Registry API ──→ fetch_latest_news() ──→ news_ingestion.py
  GDACS / ACLED / OpenSky / ReliefWeb / GDELT ──→ exploration scripts
```

---

## 4. Project Directory Structure

```
supply_chain_risk_intelligence/
├── PROJECT_KNOWLEDGE_BASE.md        ← This file
├── SCRIP_Technical_Foundation.md    ← Full design blueprint (reference)
├── README.md                        ← Project overview
├── .gitignore
├── docker-compose.yml               ← Production orchestration (designed)
├── docker-compose.dev.yml           ← Dev hot-reload (designed)
│
├── client/                          ← React frontend (SCAFFOLDED ONLY)
│   ├── package.json                 ← All dependencies declared
│   ├── vite.config.js               ← Dev proxy to :5000
│   ├── tailwind.config.js
│   ├── postcss.config.js
│   ├── index.html
│   ├── .env.example
│   └── src/
│       ├── App.jsx                  ← Renders <AppRoutes /> (exists)
│       ├── main.jsx                 ← React entry point (exists)
│       ├── index.css                ← Tailwind + Leaflet CSS (exists)
│       ├── components/              ← EMPTY — no files
│       ├── hooks/                   ← EMPTY — no files
│       ├── lib/                     ← EMPTY — no files
│       ├── pages/                   ← EMPTY — no files
│       ├── routes/                  ← EMPTY — no files
│       ├── services/                ← EMPTY — no files
│       ├── store/                   ← EMPTY — no files
│       └── utils/                   ← EMPTY — no files
│
├── server/                          ← Node.js backend (PARTIALLY SCAFFOLDED)
│   ├── package.json                 ← All dependencies declared + installed
│   ├── .env                         ← ⚠ Contains real credentials
│   ├── .env.example
│   └── src/
│       └── config/
│           └── db.js                ← Standalone MongoDB ping test only
│   NOTE: src/models/, src/routes/, src/controllers/, src/services/,
│         src/middleware/, src/jobs/, src/utils/, src/sockets/,
│         src/app.js, src/server.js are ALL MISSING FROM DISK
│         (designed in SCRIP_Technical_Foundation.md but not created)
│
├── ml-service/                      ← Python FastAPI ML service (ACTIVE)
│   ├── requirements.txt             ← Full dependency list
│   ├── .env                         ← ⚠ Contains real credentials + API keys
│   ├── conftest.py                  ← pytest sys.path setup
│   ├── pytest.ini                   ← asyncio_mode=auto, testpaths=tests
│   └── app/
│       ├── __init__.py
│       ├── main.py                  ← FastAPI app + MongoDB lifespan
│       ├── database.py              ← Motor client + db + news_articles
│       ├── database_setup.py        ← Collection/index/schema creation
│       ├── nlp/
│       │   ├── __init__.py
│       │   └── normalizer.py        ← spaCy lemmatization
│       ├── pipelines/
│       │   ├── __init__.py
│       │   ├── relevance_filter.py  ← Keyword-based relevance + criticality
│       │   └── news_ingestion.py    ← Fetch → filter → upsert to MongoDB
│       ├── services/
│       │   ├── __init__.py
│       │   ├── event_registry_service.py  ← Event Registry API wrapper
│       │   └── news_service.py            ← Query news_articles by eventUri
│       ├── models/
│       │   └── __init__.py          ← spaCy + sentence-transformer loader
│       ├── api/
│       │   ├── health.py            ← GET /health endpoint
│       │   ├── routers/
│       │   │   └── news.py          ← GET /events/{uri}/articles (broken import)
│       │   ├── test_gdacs_latest_dias.py   ← Exploration: GDACS disasters
│       │   ├── test_gdacs_geteventdata.py  ← Exploration: single GDACS event
│       │   ├── test_acled.py               ← Exploration: armed conflict data
│       │   ├── test_opensky.py             ← Exploration: aircraft over Red Sea
│       │   ├── test_reliefweb.py           ← Exploration: humanitarian reports
│       │   ├── test_merge_news_and_gdlet.py ← Exploration: GDELT + EventReg merge
│       │   └── data/                        ← CSV files from exploration
│       ├── preprocessing/
│       │   └── clean_events.py      ← Reads gdelt_raw.csv (incomplete stub)
│       ├── schemas/                 ← EMPTY — no Pydantic schemas yet
│       └── utils/                   ← EMPTY — no utility modules yet
│   └── tests/
│       ├── __init__.py
│       ├── test_normalizer.py       ← 4 passing pytest tests
│       ├── test_relevance_filter.py ← 4 passing pytest tests
│       ├── test_news_ingestion.py   ← 3 passing pytest tests (mocked)
│       ├── test_aisstream.py        ← Standalone AIS exploration script
│       └── test.py                  ← Quick spaCy sanity check
│
├── datasets/
│   ├── raw/
│   │   └── gdelt_raw.csv            ← Raw GDELT events (input for clean_events.py)
│   ├── processed/
│   │   └── gdelt_clean.csv          ← Cleaned GDELT output
│   └── seed/
│       ├── seed_suppliers.js        ← Inserts 50 synthetic suppliers to MongoDB
│       ├── seed_news.js             ← Inserts 30 sample news articles
│       └── seed_risk_events.js      ← Inserts 5 sample risk events
│
├── scripts/
│   ├── generate_suppliers.py        ← Generates synthetic_suppliers.json
│   ├── reset_db.js                  ← Drops all collections + re-seeds
│   ├── test_api.sh                  ← curl smoke tests for Node.js API
│   └── test_nlp_pipeline.py         ← Smoke tests for FastAPI endpoints
│
├── docker/
│   ├── Dockerfile.client            ← nginx + Vite build (designed)
│   ├── Dockerfile.server            ← Node.js 20 Alpine (designed)
│   ├── Dockerfile.ml                ← Python 3.11 slim (designed)
│   └── nginx.conf                   ← SPA routing + API proxy (designed)
│
├── n8n/
│   ├── README.md
│   └── workflows/
│       ├── news-ingestion.json      ← n8n cron → NewsAPI → POST /internal/articles
│       ├── alert-email.json         ← n8n webhook → Gmail dispatch
│       └── weekly-report.json       ← n8n Monday cron → report generation
│
├── docs/
│   ├── api-reference.md
│   ├── database-schema.md
│   ├── demo-script.md
│   ├── file-reference.md
│   ├── maritime_intelligence.md     ← AIS tracking MVP specification
│   └── setup-guide.md
│
├── .github/
│   └── workflows/
│       └── ci.yml                   ← GitHub Actions CI
│
└── venv/                            ← Python 3.12 virtual environment
    └── Scripts/python.exe           ← Active Python interpreter for ml-service
```

---

## 5. End-to-End System Workflow

This describes the **only fully wired pipeline that currently exists** in code.

```
Event Registry API
        │  Keywords: supply chain, logistics, shipping, port,
        │            strike, flood, earthquake, sanctions
        │  maxItems: 10 per call
        ▼
fetch_latest_news()
  ml-service/app/services/event_registry_service.py
        │  Returns: list[dict] — Event Registry article objects
        │  Fields: url, title, body, dateTime, source{title},
        │          lang, sentiment, eventUri
        ▼
ingest_news(store_irrelevant=False)
  ml-service/app/pipelines/news_ingestion.py
        │  For each article:
        │    1. Compute urlHash = SHA-256(url)
        │    2. Parse dateTime to datetime object
        │    3. Call is_supply_chain_relevant(title, body)
        │    4. If not relevant AND store_irrelevant=False → skip
        │    5. Build full document dict
        │    6. Append UpdateOne($setOnInsert) operation
        │  Execute bulk_write(operations, ordered=False)
        ▼
is_supply_chain_relevant(title, content)
  ml-service/app/pipelines/relevance_filter.py
        │  1. Concatenate title + content
        │  2. Call normalize_text(raw_text)
        │  3. Regex-search lemmatized text for each keyword in
        │     SUPPLY_CHAIN_KEYWORDS dict (6 categories, ~50 keywords)
        │  4. Collect matched keywords with category + matchSource
        │  Returns: dict with isRelevant, matched[], score,
        │           isCritical, filteredOutReason, normalization{}
        ▼
normalize_text(text)
  ml-service/app/nlp/normalizer.py
        │  1. Lazy-import spaCy (cached after first call)
        │  2. Load en_core_web_sm model (cached on function object)
        │  3. Tokenize text → lemmatize alpha tokens
        │  Returns: dict with originalText, lemmatizedText,
        │           tokens[], method
        ▼
MongoDB Atlas — news_articles collection
  ml-service/app/database.py → news_articles
        │  Upsert: if urlHash exists → skip ($setOnInsert)
        │          if urlHash new → insert full document
        │  Document fields: url, urlHash, title, content (≤500 chars),
        │    source, publishedAt, publishedDate, publishedYear,
        │    publishedMonth, publishedDay, ingestedAt, processedAt(null),
        │    language, sentiment, eventUri,
        │    ruleFilter{version, score, matched[], isCritical, filteredOutReason},
        │    nlpNormalization{method, lemmatizedText},
        │    classification{isRelevant, riskType:"unknown", severityScore:0,
        │                   confidence:0.0, method:"rule_based"},
        │    entities{locations:[], organizations:[], commodities:[], industries:[]},
        │    status{current:"RAW", history:[...]}
        ▼
[PLANNED — NOT YET IMPLEMENTED]
Further NLP (NER, entity extraction) → classification → risk scoring
→ Node.js API → React frontend → User alerts
```

---

## 6. Feature Map & Status Matrix

| Feature | Status | Frontend | Backend (Node) | Backend (Python) | Database | Notes |
|---|---|---|---|---|---|---|
| News ingestion from Event Registry | 🟡 Partial | 🔴 Missing | 🔴 Missing | ✅ Implemented | 🟡 Partial | Python pipeline works; no Node trigger |
| Relevance filtering (keyword NLP) | ✅ Implemented | 🔴 Missing | 🔴 Missing | ✅ Implemented | ✅ Stored in ruleFilter{} | 11 passing tests |
| spaCy lemmatization / NLP | ✅ Implemented | 🔴 Missing | 🔴 Missing | ✅ Implemented | ✅ Stored in nlpNormalization{} | Lazy-loaded |
| MongoDB collection + indexes | ✅ Implemented | — | — | ✅ database_setup.py | ✅ news_articles created | 22 indexes created |
| NER (entity extraction) | ⚪ Planned | 🔴 Missing | 🔴 Missing | 🔴 Missing | 🔴 entities{} empty | models/__init__.py loads spaCy |
| Risk classification (ML) | ⚪ Planned | 🔴 Missing | 🔴 Missing | 🔴 Missing | 🔴 classification.riskType="unknown" | Designed in foundation doc |
| Sentence-BERT embeddings | ⚪ Planned | 🔴 Missing | 🔴 Missing | 🔴 Missing | 🔴 Not stored | model loader exists |
| Supplier management | ⚪ Planned | 🔴 Missing | 🔴 Missing | 🔴 Missing | 🔴 Not created | Designed in foundation |
| Risk scoring per supplier | ⚪ Planned | 🔴 Missing | 🔴 Missing | 🔴 Missing | 🔴 Not created | Formula designed |
| Alert system | ⚪ Planned | 🔴 Missing | 🔴 Missing | 🔴 Missing | 🔴 Not created | — |
| Dashboard UI | ⚪ Planned | 🔴 Missing | 🔴 Missing | — | — | src/ dirs empty |
| User authentication (JWT) | ⚪ Planned | 🔴 Missing | 🔴 Missing | — | 🔴 Not created | Designed in foundation |
| WebSocket real-time alerts | ⚪ Planned | 🔴 Missing | 🔴 Missing | — | — | socket.io installed |
| Executive reports | ⚪ Planned | 🔴 Missing | 🔴 Missing | — | 🔴 Not created | — |
| n8n automation workflows | ⚪ Planned | — | 🔴 Missing /internal routes | — | — | JSON files exist |
| Docker deployment | ⚪ Planned | — | — | — | — | Dockerfiles designed |
| GDACS disaster data | ❓ Unclear | 🔴 Missing | 🔴 Missing | 🔴 Exploration only | 🔴 Not integrated | Exploration scripts |
| AIS maritime tracking | ⚪ Planned | 🔴 Missing | 🔴 Missing | 🔴 Missing | 🔴 Not created | Specified in maritime_intelligence.md |
| GDELT BigQuery integration | ❓ Unclear | 🔴 Missing | 🔴 Missing | 🔴 Exploration only | 🟡 gdelt_raw.csv exists | test_merge script only |

---

## 7. File-by-File Reference

### ml-service/app/main.py

**Purpose:** FastAPI application entry point. Defines the app instance and startup/shutdown lifecycle.

**Current State:** The original ML-service router code (classify, ner, embed, match, score) is **entirely commented out**. The active code only pings MongoDB on startup and serves `GET /`.

**Dependencies:** `app.database.client` (Motor), FastAPI

**Active Endpoints:**
| Method | Path | Handler | Purpose |
|---|---|---|---|
| GET | `/` | `root()` | Health check, returns `{"status": "running"}` |

**Lifecycle Function:**

```
lifespan(app)
  INPUT:  FastAPI app instance
  ON STARTUP:
    → await client.admin.command("ping")
    → Prints "MongoDB Connected" or exception
  ON SHUTDOWN:
    → client.close()
    → Prints "MongoDB Closed"
  CALLED BY: FastAPI framework automatically
```

**⚠ Important:** The health router from `app/api/health.py` is NOT mounted. The `GET /health` endpoint defined there is unreachable in the current `main.py`.

---

### ml-service/app/database.py

**Purpose:** Establishes the Motor async MongoDB connection and exports `client`, `db`, and `news_articles` collection reference.

**Dependencies:** `motor.motor_asyncio`, `python-dotenv`, `os`

**Reads from .env:** `MONGODB_URI` (required), `MONGODB_NAME` or `MONGODB_DB` (required)

**Exports:**
| Name | Type | Description |
|---|---|---|
| `client` | `AsyncIOMotorClient` | Motor client instance |
| `db` | `AsyncIOMotorDatabase` | Database object for `MONGODB_NAME` |
| `news_articles` | `AsyncIOMotorCollection` | `db["news_articles"]` collection handle |

**Used By:** `main.py` (lifespan ping), `database_setup.py`, `news_ingestion.py`, `news_service.py`

**Side Effect:** Raises `RuntimeError` at import time if `MONGODB_URI` or `MONGODB_NAME` is not set.

---

### ml-service/app/database_setup.py

**Purpose:** One-time setup script. Creates the `news_articles` MongoDB collection, all 22 indexes, and the JSON schema validator.

**Run with:** `python app/database_setup.py` (from `ml-service/` directory)

**Dependencies:** `app.database.db`, `pymongo`, `asyncio`

**Function:**

```
setup_database()
  INPUT:  None
  PROCESS:
    1. Check if "news_articles" collection exists → create if not
    2. Create 22 indexes (see Database Architecture section)
    3. Apply $jsonSchema validator with validationLevel="moderate"
  OUTPUT: Console print statements
  SIDE EFFECTS: Creates collection + indexes + validator in MongoDB Atlas
  CALLED BY: __main__ block (direct script execution)
```

**Confirmed Working:** `python app/database_setup.py` prints "🎉 Database Setup Complete" (confirmed in dev session).

---

### ml-service/app/nlp/normalizer.py

**Purpose:** Text normalization using spaCy. Converts raw text to lemmatized form for keyword matching.

**Dependencies:** `spacy` (lazy import), `en_core_web_sm` model

**Key Design:** spaCy is imported lazily inside `normalize_text()` to allow module import without spaCy installed (for CI environments). The model is cached on the function object after first load.

**Function:**

```
normalize_text(text: str) → dict[str, Any]
  INPUT:
    text: str — Raw text to normalize (title + body typically)
  PROCESS:
    1. Lazy-import spacy (raises ModuleNotFoundError with message if absent)
    2. Load en_core_web_sm if not cached on normalize_text._nlp
    3. Run spaCy pipeline on text
    4. Collect per-token: text, lemma (lowercase), pos, is_alpha, is_punct
    5. Collect lemmas of alpha-only tokens into list
  OUTPUT:
    {
      "originalText": str,
      "lemmatizedText": str,   ← space-joined lemmas of alpha tokens
      "tokens": list[dict],    ← full token details
      "method": "spacy_lemmatization_v1"
    }
  SIDE EFFECTS: Caches spaCy model on normalize_text._nlp (persists across calls)
  EXCEPTIONS: ModuleNotFoundError if spaCy not installed
  CALLED BY: is_supply_chain_relevant() in relevance_filter.py
  TESTS: test_normalizer.py (4 tests, all passing)
```

**Why lemmatization matters:** "routes" → "route", "delays" → "delay", "imports" → "import". Without lemmatization, keyword "route" would miss "routes" in text. Tests confirm this behavior.

---

### ml-service/app/pipelines/relevance_filter.py

**Purpose:** Rule-based supply chain relevance classifier. Determines if a news article is relevant to supply chains and assigns keyword-based metadata.

**Dependencies:** `app.nlp.normalizer.normalize_text`, `re`

**Constants:**
- `RULE_FILTER_VERSION = "v1.2"` — version-stamps every classification result
- `SUPPLY_CHAIN_KEYWORDS` — dict of 6 categories × ~50 keywords total:
  - `logistics`: 18 keywords (logistics, shipment, shipping, cargo, freight, container, port, warehouse, transport, carrier, route, terminal, vessel, export, import, dock, trucking, rail)
  - `suppliers`: 8 keywords (supplier, vendor, manufacturer, factory, production, assembly, procurement, plant)
  - `disruptions`: 7 keywords (strike, shutdown, delay, disruption, blockade, shortage, congestion)
  - `natural_disasters`: 8 keywords (earthquake, flood, hurricane, cyclone, storm, wildfire, drought, tsunami)
  - `geopolitical`: 7 keywords (sanction, war, conflict, embargo, protest, military, tariff)
  - `industries`: 6 keywords (semiconductor, automotive, pharmaceutical, electronics, energy, oil, gas)
- `CRITICAL_KEYWORDS` — set of 7 high-severity terms: {earthquake, hurricane, war, sanction, strike, blockade, shutdown}

**Function:**

```
is_supply_chain_relevant(title: str, content: str) → dict[str, Any]
  INPUT:
    title: str — Article headline
    content: str — Article body text
  PROCESS:
    1. Combine: raw_text = f"{title} {content}".strip()
    2. normalize_text(raw_text) → get lemmatizedText
    3. For each category, for each keyword:
       regex search \bkeyword\b in lemmatizedText
       If match → append {category, keyword, matchSource:"lemma"}
    4. isRelevant = len(matched) > 0
    5. isCritical = any matched keyword in CRITICAL_KEYWORDS
    6. score = total number of matched keywords
  OUTPUT:
    {
      "version": "v1.2",
      "isRelevant": bool,
      "matched": [{"category": str, "keyword": str, "matchSource": "lemma"}],
      "score": int,           ← count of matched keywords
      "isCritical": bool,
      "filteredOutReason": None | "no_supply_chain_keywords_matched",
      "normalization": {
        "method": "spacy_lemmatization_v1",
        "lemmatizedText": str
      }
    }
  SIDE EFFECTS: Triggers spaCy model load on first call
  CALLED BY: ingest_news() in news_ingestion.py
  TESTS: test_relevance_filter.py (4 tests, all passing)
```

---

### ml-service/app/pipelines/news_ingestion.py

**Purpose:** Orchestrates the news ingestion pipeline. Fetches articles, filters them, and upserts relevant ones to MongoDB.

**Dependencies:**
- `app.services.event_registry_service.fetch_latest_news`
- `app.pipelines.relevance_filter.is_supply_chain_relevant`
- `app.database.news_articles`
- `hashlib`, `datetime`, `pymongo.UpdateOne`

**Function:**

```
ingest_news(store_irrelevant: bool = False) → None
  INPUT:
    store_irrelevant: bool = False
      If True, stores ALL articles including non-supply-chain ones
      If False (default), only stores relevant articles
  PROCESS:
    1. articles = await fetch_latest_news()
    2. If no articles → print "No articles fetched." → return
    3. For each article:
       a. url_hash = SHA-256(url)
       b. published_dt = parse article["dateTime"] ISO8601
       c. relevance = is_supply_chain_relevant(title, body)
       d. If not relevant AND not store_irrelevant → continue (skip)
       e. Build full document (see news_articles schema below)
       f. operations.append(UpdateOne({"urlHash": url_hash},
                                     {"$setOnInsert": document},
                                     upsert=True))
    4. await news_articles.bulk_write(operations, ordered=False)
    5. Print count of inserted articles
  OUTPUT: None (side-effects only)
  DATABASE: news_articles — bulk upsert (insert-or-skip on urlHash)
  SIDE EFFECTS: Inserts new articles; silently skips duplicates
  CALLED BY: Not yet wired to any scheduler or API endpoint.
             Must be called manually or via asyncio.run()
  TESTS: test_news_ingestion.py (3 tests, all mocked + passing)
```

**Important:** The `classification.riskType` is hardcoded to `"unknown"` and `severityScore` to `0`. Full ML classification is planned but not implemented.

---

### ml-service/app/services/event_registry_service.py

**Purpose:** Wrapper for the Event Registry news API. Fetches latest supply-chain related articles.

**Dependencies:** `eventregistry` (lazy import), `python-dotenv`, `os`

**Reads from .env:** `EVENT_REGISTRY_API` (API key)

**Function:**

```
fetch_latest_news() → list[dict]
  INPUT: None
  PROCESS:
    1. Lazy-import eventregistry (raises ImportError if absent)
    2. EventRegistry(apiKey=EVENT_REGISTRY_API)
    3. QueryItems.OR(["supply chain", "logistics", "shipping", "port",
                      "strike", "flood", "earthquake", "sanctions"])
    4. QueryArticlesIter(keywords=keywords, lang="eng")
    5. query.execQuery(er, sortBy="date", sortByAsc=False, maxItems=10)
  OUTPUT: list[dict] — Up to 10 Event Registry article objects
    Each article has: url, title, body, dateTime, source{title},
                      lang, sentiment, eventUri
  SIDE EFFECTS: Makes HTTP request to Event Registry API
  EXCEPTIONS: ImportError if eventregistry package missing
              API errors not explicitly handled
  CALLED BY: ingest_news() in news_ingestion.py
```

---

### ml-service/app/services/news_service.py

**Purpose:** Queries MongoDB for articles grouped by Event Registry event URI.

**Dependencies:** `app.database.news_articles`

**Function:**

```
get_articles_for_event(event_uri: str) → list[dict]  [Inferred return type]
  INPUT:
    event_uri: str — Event Registry URI (e.g. "evt/123")
  PROCESS:
    news_articles.find({"eventUri": event_uri}).sort("publishedAt", -1)
    Returns up to 100 articles
  OUTPUT: list[dict] — MongoDB documents sorted newest-first
  DATABASE: Reads from news_articles collection
  CALLED BY: Currently NOT called. The router in app/api/routers/news.py
             imports from app.crud.news_crud which does NOT exist.
```

**⚠ Disconnected:** `app/api/routers/news.py` imports `from app.crud.news_crud import get_articles_for_event` — but `app/crud/` directory does not exist. This router is broken.

---

### ml-service/app/models/__init__.py

**Purpose:** Singleton model registry. Loads spaCy and sentence-transformer models once at startup and provides access via `get_model()`.

**Dependencies:** `spacy`, `sentence_transformers.SentenceTransformer`, `os`

**Reads from .env:** `SPACY_MODEL` (default: "en_core_web_sm"), `EMBEDDING_MODEL` (default: "all-MiniLM-L6-v2")

**Functions:**

```
load_all_models() → None
  Calls _load_spacy() and _load_sentence_transformer()
  CALLED BY: main.py lifespan (COMMENTED OUT in current main.py)
             NOT currently called on startup

_load_spacy() → None
  Loads spaCy model into _models["spacy"]
  Falls back gracefully if model not found

_load_sentence_transformer() → None
  Loads SentenceTransformer into _models["embedder"]
  Falls back gracefully if package/model not found

get_model(name: str) → Any
  Returns _models.get(name) — None if not loaded

get_model_status() → dict[str, bool]
  Returns {"classifier": True, "ner": bool, "embedder": bool}
  "classifier" is always True (rule-based, no model needed)
  CALLED BY: app/api/health.py → health_check()
```

**⚠ Important:** `load_all_models()` is NOT called in the current `main.py` (that code is commented out). Models are not pre-loaded at startup. `normalizer.py` loads spaCy independently via its own lazy mechanism.

---

### ml-service/app/api/health.py

**Purpose:** FastAPI health check endpoint.

**Dependencies:** `app.models.get_model_status`, `fastapi.APIRouter`

**Endpoint:**
```
GET /health
  OUTPUT: {"status": "ok", "service": "scrip-ml", "models": {...}}
  NOTE: This router is NOT mounted in the current main.py.
        The endpoint is unreachable.
```

---

### ml-service/app/api/routers/news.py

**Purpose:** FastAPI router for querying articles by event URI.

**Status:** ⚠ **BROKEN** — imports `from app.crud.news_crud import get_articles_for_event` but `app/crud/` does not exist. Will cause `ImportError` if loaded.

**Endpoint (if fixed):**
```
GET /events/{event_uri}/articles
  OUTPUT: {"event_uri": str, "count": int, "articles": list}
  ERROR: 404 if no articles found
```

---

### ml-service/app/preprocessing/clean_events.py

**Purpose:** Intended to clean GDELT raw CSV data.

**Status:** ⚠ **INCOMPLETE STUB**
```python
import pandas as pd
df = pd.read_csv("gdelt_raw.csv")  # ← Reads from CWD, no further processing
```
No functions, no output, no saving. Reads file with a relative path that only works from `ml-service/app/preprocessing/`. Not connected to anything.

---

### server/src/config/db.js

**Purpose:** Standalone MongoDB connection test. Pings Atlas and closes connection.

**Status:** ⚠ This is a **test/verification script**, not a reusable module. It does not export anything. It connects, pings, and disconnects in a self-contained `run()` function.

**Note:** This is the ONLY file in `server/src/`. All other Node.js backend files (models, routes, controllers, services, middleware, jobs, sockets, app.js, server.js) described in `SCRIP_Technical_Foundation.md` are **not present on disk**.

---

### client/src/main.jsx

**Purpose:** React application entry point.

**Status:** File exists with correct content. Sets up `QueryClientProvider`, `BrowserRouter`, `Toaster`.

**⚠ Missing dependency:** Imports `{ queryClient } from './lib/queryClient'` — but `client/src/lib/` is empty. This will fail at runtime.

---

### client/src/App.jsx

**Purpose:** Root React component. Renders `<AppRoutes />`.

**Status:** File exists. Imports from `'./routes/AppRoutes'` — but `client/src/routes/` is empty. Will fail at runtime.

---

### scripts/generate_suppliers.py

**Purpose:** Generates a `synthetic_suppliers.json` with N Indian suppliers for seeding/testing.

```
main()
  ARGS: --count (default 500), --output (default datasets/raw/synthetic_suppliers.json)
  OUTPUT: JSON file with supplier objects
  NOT connected to database — generates file only
```

---

### scripts/reset_db.js

**Purpose:** Development utility. Drops all MongoDB collections and re-runs seed scripts.

**⚠ Guard:** Exits immediately if `NODE_ENV=production`.

**Requires:** `MONGODB_URI` in `../server/.env`, mongoose, seed scripts.

---

### datasets/seed/seed_suppliers.js

**Purpose:** Inserts 50 synthetic Indian suppliers into `scrip_db.suppliers`. Requires the `Supplier.model.js` and `Organization.model.js` from `server/src/models/` — which do not exist on disk. This script **cannot run** until the server models are created.

---

## 8. Function Call Maps

### Call Chain: News Ingestion (only working pipeline)

```
[Manual call or future scheduler]
        ↓
asyncio.run(ingest_news())
  ml-service/app/pipelines/news_ingestion.py
        ↓
fetch_latest_news()
  ml-service/app/services/event_registry_service.py
  → HTTP GET to api.eventregistry.org
  → Returns list[dict] (up to 10 articles)
        ↓
[For each article]
is_supply_chain_relevant(title, body)
  ml-service/app/pipelines/relevance_filter.py
        ↓
normalize_text(raw_text)
  ml-service/app/nlp/normalizer.py
  → spaCy en_core_web_sm (lazy-loaded, cached)
  → Returns lemmatized text dict
        ↑ returns to is_supply_chain_relevant
        ↓
[Build MongoDB document]
        ↓
news_articles.bulk_write([UpdateOne(..., upsert=True)])
  ml-service/app/database.py → news_articles
  → MongoDB Atlas: insert or skip duplicate
```

### Call Chain: Database Setup (one-time)

```
python app/database_setup.py
        ↓
asyncio.run(setup_database())
  ml-service/app/database_setup.py
        ↓
db.list_collection_names()
  ml-service/app/database.py → db
        ↓
db.create_collection("news_articles") [if needed]
        ↓
collection.create_index(...) × 22
        ↓
db.command({"collMod": ..., "validator": ...})
  → Applies JSON schema validation
```

---

## 9. API Reference

### Currently Active FastAPI Endpoints

| Method | Path | File | Handler | Auth | Status |
|---|---|---|---|---|---|
| GET | `/` | `app/main.py` | `root()` | None | ✅ Working |
| GET | `/health` | `app/api/health.py` | `health_check()` | None | ⚠ Router not mounted |
| GET | `/events/{event_uri}/articles` | `app/api/routers/news.py` | `fetch_event_articles()` | None | ❌ Broken import |

### Planned Node.js API (from SCRIP_Technical_Foundation.md — NOT implemented)

These are described in the foundation document. No Node.js route files exist on disk.

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/api/auth/register` | Register user + org |
| POST | `/api/auth/login` | Login, returns JWT |
| POST | `/api/auth/refresh` | Refresh access token |
| POST | `/api/auth/logout` | Clear refresh token |
| GET | `/api/auth/me` | Current user info |
| GET | `/api/suppliers` | List suppliers |
| POST | `/api/suppliers` | Create supplier |
| PUT | `/api/suppliers/:id` | Update supplier |
| DELETE | `/api/suppliers/:id` | Soft-delete supplier |
| GET | `/api/suppliers/map` | Map pin data |
| GET | `/api/suppliers/:id/alternatives` | Alternative suppliers |
| GET | `/api/risk-events` | List risk events |
| GET | `/api/risk-events/my-network` | Events for my suppliers |
| GET | `/api/alerts` | List alerts |
| PATCH | `/api/alerts/:id/read` | Mark alert read |
| PATCH | `/api/alerts/:id/resolve` | Resolve alert |
| GET | `/api/dashboard/overview` | KPI aggregations |
| GET | `/api/reports` | Executive reports |
| POST | `/api/reports/generate` | Generate weekly report |
| POST | `/api/internal/articles/batch` | n8n → queue articles |
| POST | `/api/internal/risk-events` | FastAPI → create event |
| POST | `/api/internal/suppliers/:id/risk-score` | FastAPI → update score |

**Status:** None of these exist on disk. All require creating the server/src/ file tree.

---

## 10. Database Architecture

### Technology: MongoDB Atlas

**Database Name:** `Cluster0` (configured in `ml-service/.env` as `MONGODB_NAME=Cluster0`)

**Note:** The Node.js `.env` uses `MONGODB_URI` pointing to the same Atlas cluster. The Node.js seed scripts reference `scrip_db` as the database name, creating an inconsistency with the Python service using `Cluster0`. This needs to be reconciled.

---

### Collection: `news_articles` (Confirmed Created)

**Created by:** `app/database_setup.py` → `setup_database()`
**Written by:** `app/pipelines/news_ingestion.py` → `ingest_news()`
**Read by:** `app/services/news_service.py` → `get_articles_for_event()`

| Field | Type | Required | Description |
|---|---|---|---|
| `url` | string | ✅ | Original article URL |
| `urlHash` | string | ✅ | SHA-256 of URL — deduplication key |
| `title` | string | ✅ | Article headline |
| `content` | string/null | ❌ | First 500 chars of body |
| `source` | string | ✅ | Publication name |
| `publishedAt` | date | ✅ | ISO8601 publish timestamp |
| `publishedDate` | string | ❌ | "YYYY-MM-DD" for analytics |
| `publishedYear` | int | ❌ | Year integer |
| `publishedMonth` | int | ❌ | Month integer (1-12) |
| `publishedDay` | int | ❌ | Day integer (1-31) |
| `ingestedAt` | date | ✅ | When system fetched it |
| `processedAt` | date/null | ❌ | When ML finished (null on ingestion) |
| `language` | string | ❌ | Article language code |
| `sentiment` | number | ❌ | Event Registry sentiment score |
| `eventUri` | string | ❌ | Event Registry event grouping URI |
| `ruleFilter.version` | string | ❌ | Filter version "v1.2" |
| `ruleFilter.score` | int | ❌ | Number of matched keywords |
| `ruleFilter.matched` | array | ❌ | [{category, keyword, matchSource}] |
| `ruleFilter.isCritical` | bool | ❌ | True if critical keyword matched |
| `ruleFilter.filteredOutReason` | string/null | ❌ | null if relevant |
| `nlpNormalization.method` | string | ❌ | "spacy_lemmatization_v1" |
| `nlpNormalization.lemmatizedText` | string | ❌ | Lemmatized concatenated text |
| `classification.isRelevant` | bool | ❌ | True if supply-chain relevant |
| `classification.riskType` | string | ❌ | "unknown" (hardcoded currently) |
| `classification.severityScore` | int/double | ❌ | 0 (hardcoded currently) |
| `classification.confidence` | int/double | ❌ | 0.0 (hardcoded currently) |
| `classification.method` | string | ❌ | "rule_based" |
| `entities.locations` | array | ❌ | [] (empty — NER not implemented) |
| `entities.organizations` | array | ❌ | [] (empty) |
| `entities.commodities` | array | ❌ | [] (empty) |
| `entities.industries` | array | ❌ | [] (empty) |
| `status.current` | string | ❌ | "RAW" on ingestion |
| `status.history` | array | ❌ | [{stage, timestamp, details}] |

**Indexes (22 total):**

| Index Name | Field(s) | Unique | Purpose |
|---|---|---|---|
| `urlHash_unique` | `urlHash` ASC | ✅ | Deduplication |
| `publishedAt_desc` | `publishedAt` DESC | ❌ | Timeline queries |
| `published_date` | `publishedDate` ASC | ❌ | Date analytics |
| `published_year` | `publishedYear` ASC | ❌ | Year grouping |
| `published_month` | `publishedMonth` ASC | ❌ | Month grouping |
| `published_day` | `publishedDay` ASC | ❌ | Day grouping |
| `published_ymd` | year+month+day compound | ❌ | Full date grouping |
| `relevant_articles` | `classification.isRelevant` + `publishedAt` DESC | ❌ | Filter relevant |
| `risk_type` | `classification.riskType` + `publishedAt` DESC | ❌ | Filter by risk |
| `severity_score` | `classification.severityScore` DESC | ❌ | Sort by severity |
| `risk_date_analysis` | riskType+year+month compound | ❌ | Risk trend analytics |
| `processing_status` | `status.current` ASC | ❌ | Pipeline status filter |
| `location_search` | `entities.locations.text` ASC | ❌ | Location queries |
| `location_timeline` | location.text + publishedAt DESC | ❌ | Location + time |
| `rule_filter_version` | `ruleFilter.version` ASC | ❌ | Filter by filter version |
| `rule_filter_score` | `ruleFilter.score` DESC | ❌ | Sort by keyword count |
| `filtered_out_reason` | `ruleFilter.filteredOutReason` ASC | ❌ | Find filtered articles |
| `critical_events` | `ruleFilter.isCritical` ASC | ❌ | Find critical events |
| `organization_search` | `entities.organizations.text` ASC | ❌ | Org queries |
| `commodity_search` | `entities.commodities` ASC | ❌ | Commodity queries |
| `industry_search` | `entities.industries` ASC | ❌ | Industry queries |
| `source_search` | `source` ASC | ❌ | Source queries |
| `event_uri` | `eventUri` ASC | ❌ | Group articles by event |

### Planned Collections (Designed, Not Created)

These are described in `SCRIP_Technical_Foundation.md` and in seed scripts, but confirmed absent from Atlas:

| Collection | Purpose |
|---|---|
| `users` | User accounts with JWT refresh token hashes |
| `organizations` | Tenant grouping + alert thresholds |
| `suppliers` | Supplier master data + risk scores + embeddings |
| `risk_events` | Detected supply chain risk events |
| `alerts` | In-app notifications per organization |
| `executive_reports` | Weekly aggregated risk summaries |
| `current_vessels` | AIS vessel positions (planned, maritime module) |

---

## 11. Data Flow

### Confirmed Data Flow: Article Ingestion

```
Event Registry API
  Response shape per article:
  {
    "url": "https://...",
    "title": "Flood warning for Surat GIDC...",
    "body": "The Gujarat SDMA issued...",
    "dateTime": "2025-06-22T04:15:00Z",
    "source": {"title": "Times of India"},
    "lang": "eng",
    "sentiment": 0.1,
    "eventUri": "evt/123"
  }
        ↓ fetch_latest_news()
Raw Article List (list[dict], max 10 items)
        ↓ ingest_news() — for each article
Relevance Check:
  Input: title + body concatenated
  After normalize_text():
  {
    "originalText": "Flood warning for Surat...",
    "lemmatizedText": "flood warning surat gidc...",
    "tokens": [...],
    "method": "spacy_lemmatization_v1"
  }
  After is_supply_chain_relevant():
  {
    "version": "v1.2",
    "isRelevant": true,
    "matched": [{"category": "natural_disasters", "keyword": "flood", "matchSource": "lemma"}],
    "score": 3,
    "isCritical": false,
    "filteredOutReason": null,
    "normalization": {"method": "spacy_lemmatization_v1", "lemmatizedText": "..."}
  }
        ↓ Build MongoDB document
MongoDB Document (stored in news_articles):
  {
    "url": "https://...",
    "urlHash": "a1b2c3...",  ← SHA-256
    "title": "Flood warning for Surat...",
    "content": "The Gujarat SDMA..." (≤500 chars),
    "source": "Times of India",
    "publishedAt": ISODate("2025-06-22T04:15:00Z"),
    "publishedDate": "2025-06-22",
    "publishedYear": 2025, "publishedMonth": 6, "publishedDay": 22,
    "ingestedAt": ISODate("...now..."),
    "processedAt": null,
    "language": "eng",
    "sentiment": 0.1,
    "eventUri": "evt/123",
    "ruleFilter": {
      "version": "v1.2", "score": 3,
      "matched": [...], "isCritical": false,
      "filteredOutReason": null
    },
    "nlpNormalization": {
      "method": "spacy_lemmatization_v1",
      "lemmatizedText": "flood warning surat..."
    },
    "classification": {
      "isRelevant": true,
      "riskType": "unknown",    ← ⚠ Hardcoded — ML not implemented
      "severityScore": 0,       ← ⚠ Hardcoded
      "confidence": 0.0,        ← ⚠ Hardcoded
      "method": "rule_based"
    },
    "entities": {
      "locations": [],          ← ⚠ Empty — NER not implemented
      "organizations": [],      ← ⚠ Empty
      "commodities": [],        ← ⚠ Empty
      "industries": []          ← ⚠ Empty
    },
    "status": {
      "current": "RAW",
      "history": [
        {"stage": "FETCHED", "timestamp": ..., "details": "Fetched from Event Registry"},
        {"stage": "RAW", "timestamp": ..., "details": "Stored in MongoDB"}
      ]
    }
  }
```

---

## 12. External APIs and Services

| API/Service | Status | Auth | File | Purpose |
|---|---|---|---|---|
| Event Registry | ✅ In Use | API Key | `event_registry_service.py` | Fetch news articles |
| GDACS | ❓ Exploration | None | `app/api/test_gdacs_latest_dias.py` | Disaster events |
| ACLED | ❓ Exploration | OAuth (username+password) | `app/api/test_acled.py` | Armed conflict data |
| OpenSky Network | ❓ Exploration | Bearer token | `app/api/test_opensky.py` | Aircraft positions |
| AISStream.io | ⚪ Planned | API Key | `tests/test_aisstream.py` | Maritime AIS stream |
| ReliefWeb | ❓ Exploration | App name param | `app/api/test_reliefweb.py` | Humanitarian reports |
| Google BigQuery / GDELT | ❓ Exploration | Service account | `app/api/test_merge_news_and_gdlet.py` | GDELT event queries |

### Event Registry (Currently Used)

- **URL:** `api.eventregistry.org`
- **Auth:** `EVENT_REGISTRY_API` key in `ml-service/.env`
- **Params:** `keywords=OR(...)`, `lang="eng"`, `sortBy="date"`, `maxItems=10`
- **Used in:** `event_registry_service.py → fetch_latest_news()`
- **Failure handling:** None explicitly implemented. API errors will surface as exceptions.
- **Rate limits:** Not documented in project code. Event Registry free tier has limits.

### GDACS (Exploration Only)

- **URL:** `https://www.gdacs.org/gdacsapi/api/events/geteventlist/latest`
- **Auth:** None required
- **Used in:** `app/api/test_gdacs_latest_dias.py` — standalone exploration script only
- **Not integrated** into any pipeline

### AISStream.io (Planned)

- **Auth:** `AISSTREAM_API_KEY` in `ml-service/.env`
- **Used in:** `tests/test_aisstream.py` — standalone WebSocket exploration
- **Architecture specified** in `docs/maritime_intelligence.md`
- **Not integrated** into any service

---

## 13. ML/AI Architecture

### Confirmed Implemented Components

#### 1. spaCy Lemmatization (`en_core_web_sm`)

```
Raw Text
    ↓
normalize_text(text)
  ml-service/app/nlp/normalizer.py
    ↓ spaCy tokenization + lemmatization
Lemmatized Text
  "routes" → "route", "delays" → "delay", "sanctions" → "sanction"
    ↓
is_supply_chain_relevant() — regex keyword matching on lemmatized text
    ↓
Relevance Result (rule-based, no ML model)
```

**Model:** `en_core_web_sm` — spaCy small English model
**Purpose in this project:** Lemmatization only (not NER — NER uses same model but is not called in current pipeline)
**Inference:** Purely lexical, no neural inference weights affect relevance scoring
**Training data:** None — uses pre-trained spaCy model

#### 2. Model Loader (`app/models/__init__.py`)

Loads at startup (when called):
- `spacy.load("en_core_web_sm")` → stored as `_models["spacy"]`
- `SentenceTransformer("all-MiniLM-L6-v2")` → stored as `_models["embedder"]`

**⚠ Not currently called:** The `load_all_models()` call in `main.py` is commented out.

### Planned/Designed But Not Implemented

| Component | Purpose | Design Location | Status |
|---|---|---|---|
| `sentence-transformers` (all-MiniLM-L6-v2) | Generate 384-dim supplier/article embeddings | Foundation doc | ⚪ Planned |
| Cosine similarity matching | Match risk events to suppliers | Foundation doc | ⚪ Planned |
| Risk type classifier | Classify articles as natural_disaster/geopolitical/etc | Foundation doc | ⚪ Planned |
| NER (location + org extraction) | Extract location/org entities from articles | Foundation doc | ⚪ Planned |
| distilBERT fine-tuned classifier | Replace rule-based with ML classifier | Foundation doc | ⚪ Planned (Week 2+) |

---

## 14. Business Logic / Risk Scoring

### Rule-Based Relevance Scoring (Confirmed Implemented)

**File:** `ml-service/app/pipelines/relevance_filter.py`
**Function:** `is_supply_chain_relevant()`

**Logic:**
- `isRelevant = True` if ≥1 keyword matched
- `score = count of matched keywords` (no weighting, pure count)
- `isCritical = True` if any matched keyword ∈ {earthquake, hurricane, war, sanction, strike, blockade, shutdown}
- No score threshold — any single keyword match = relevant

**Output ranges:**
- `score`: 0 to N (unbounded, depends on article length and keyword density)
- `isRelevant`: boolean
- `isCritical`: boolean
- No severity score is computed at this stage (classification.severityScore is hardcoded 0)

### Planned Composite Risk Score (Designed, Not Implemented)

**From SCRIP_Technical_Foundation.md (Planned):**

```
Composite Score = (Geographic × 0.25) + (Performance × 0.25) +
                  (News/Events × 0.35) + (Concentration × 0.15)

Geographic risk:   India base = 40, varies by country
Performance risk:  Derived from onTimeDelivery rate + rejection rate + lead time
News/Events risk:  Based on matched article count + average severity score
Concentration:     Single-source supplier = 80, multi-source = 30

Output range: 0–100
Interpretation (planned):
  0–40:  Low risk
  40–65: Medium risk
  65–85: High risk
  85+:   Critical risk
```

**Status:** Designed in foundation document. No Python/Node code implements this formula yet.

---

## 15. Frontend Architecture

**Status:** The React frontend is **scaffolded skeleton only**.

`client/src/main.jsx` and `client/src/App.jsx` exist with correct content, but **all subdirectories are empty**:

```
client/src/
  components/  ← EMPTY
  hooks/       ← EMPTY
  lib/         ← EMPTY (main.jsx imports from here → will crash)
  pages/       ← EMPTY
  routes/      ← EMPTY (App.jsx imports from here → will crash)
  services/    ← EMPTY
  store/       ← EMPTY
  utils/       ← EMPTY
```

**Designed Structure (from SCRIP_Technical_Foundation.md):**
All pages, components, hooks, services, stores, and routes are fully designed but not created. See `docs/file-reference.md` for the complete list.

**Dependency Mismatch:** `main.jsx` imports `{ queryClient } from './lib/queryClient'` — this file does not exist. Running `npm run dev` will fail.

---

## 16. Authentication & Authorization

**Status:** ⚪ Planned — Not implemented.

**Design (from SCRIP_Technical_Foundation.md):**
- Access token: JWT, 15-minute expiry, stored in memory (Zustand)
- Refresh token: JWT, 7-day expiry, stored in httpOnly cookie
- Password hashing: bcryptjs (12 rounds)
- Token rotation: New refresh token issued on every refresh call
- Roles: admin (first user in org), manager, viewer

**Current Reality:**
- `server/package.json` includes `jsonwebtoken`, `bcryptjs`, `cookie-parser`
- No auth files exist on disk
- No `users` collection created
- `JWT_SECRET`, `JWT_ACCESS_EXPIRES`, `JWT_REFRESH_EXPIRES` are in `server/.env`

---

## 17. Configuration & Environment Variables

⚠ **SECURITY NOTE:** The actual `ml-service/.env` and `server/.env` files contain real credentials. This document redacts all values.

### server/.env

| Variable | Purpose | Required | Notes |
|---|---|---|---|
| `PORT` | Node.js server port | ✅ | Default: 5000 |
| `NODE_ENV` | Environment mode | ✅ | development/production |
| `MONGODB_URI` | MongoDB Atlas connection string | ✅ | Real value present |
| `JWT_SECRET` | JWT signing secret | ✅ | Placeholder value — must be replaced |
| `JWT_ACCESS_EXPIRES` | Access token TTL | ✅ | "15m" |
| `JWT_REFRESH_EXPIRES` | Refresh token TTL | ✅ | "7d" |
| `REDIS_URL` | Upstash Redis URL for Bull | ✅ | Placeholder — must be set |
| `ML_SERVICE_URL` | FastAPI ML service URL | ✅ | http://localhost:8000 |
| `INTERNAL_SECRET` | Auth for internal routes | ✅ | Placeholder — must be replaced |
| `N8N_SECRET` | n8n webhook verification | ❌ | Placeholder |
| `NEWSAPI_KEY` | NewsAPI key | ❌ | Placeholder |
| `CLIENT_URL` | CORS allowed origin | ✅ | http://localhost:5173 |

### ml-service/.env

| Variable | Purpose | Required | Notes |
|---|---|---|---|
| `MONGODB_URI` | MongoDB Atlas connection | ✅ | Real value present |
| `MONGODB_NAME` | Database name | ✅ | Set to "Cluster0" |
| `INTERNAL_SECRET` | Shared with Node.js | ✅ | Placeholder |
| `NODE_SERVER_URL` | Node.js backend URL | ✅ | http://localhost:5000 |
| `EMBEDDING_MODEL` | SentenceTransformer model name | ✅ | all-MiniLM-L6-v2 |
| `SPACY_MODEL` | spaCy model name | ✅ | en_core_web_sm |
| `EVENT_REGISTRY_API` | Event Registry API key | ✅ | Real value present — `<REDACTED>` |
| `OPENSKY_ACCESS_TOKEN` | OpenSky Bearer token | ❌ | Exploration only — `<REDACTED>` |
| `AISSTREAM_API_KEY` | AISStream.io key | ❌ | Exploration only — `<REDACTED>` |
| `RELIEF_WEB_APP_NAME` | ReliefWeb app identifier | ❌ | Exploration only — `<REDACTED>` |
| `ACLED_URL` | ACLED OAuth URL | ❌ | Exploration only |
| `ACLED_USERNAME` | ACLED username | ❌ | Exploration only — `<REDACTED>` |
| `ACLED_PASSWORD` | ACLED password | ❌ | Exploration only — `<REDACTED>` |
| `GOOGLE_CLOUD_PROJECT` | BigQuery project ID | ❌ | Exploration only — `<REDACTED>` |

### client/.env.example

| Variable | Purpose | Required |
|---|---|---|
| `VITE_API_URL` | Node.js API base URL | ✅ |
| `VITE_SOCKET_URL` | Socket.io server URL | ✅ |
| `VITE_APP_NAME` | App display name | ❌ |

---

## 18. Key Dependencies

### Python (ml-service)

| Package | Version | Purpose |
|---|---|---|
| fastapi | 0.138.2 | Web framework |
| uvicorn | 0.49.0 | ASGI server |
| motor | 3.7.1 | Async MongoDB driver |
| pymongo | 4.17.0 | Sync MongoDB (database_setup.py) |
| spacy + en_core_web_sm | 3.8.x | NLP lemmatization |
| sentence-transformers | 5.6.0 | Semantic embeddings (planned) |
| scikit-learn | 1.9.0 | Cosine similarity (planned) |
| eventregistry | 9.1 | News article fetching |
| python-dotenv | 1.2.2 | Load .env files |
| pytest | 9.1.1 | Test runner |
| pytest-asyncio | 1.4.0 | Async test support |
| pydantic | 2.13.4 | Request/response validation |
| torch | 2.12.1 | Deep learning backend (for sentence-transformers) |
| google-cloud-bigquery | 3.42.1 | GDELT queries (exploration) |
| geopy | 2.4.1 | Reverse geocoding (exploration) |

### Node.js (server)

| Package | Purpose |
|---|---|
| express | HTTP framework |
| mongoose | MongoDB ODM |
| jsonwebtoken | JWT signing/verification |
| bcryptjs | Password hashing |
| bull | Redis-backed job queue |
| ioredis | Redis client |
| socket.io | WebSocket server |
| helmet | HTTP security headers |
| cors | Cross-origin resource sharing |
| joi | Request validation |
| winston | Structured logging |
| multer | File upload handling |
| csv-parse | CSV parsing |
| cookie-parser | httpOnly cookie reading |
| axios | HTTP client for ML service calls |
| dotenv | Environment variables |
| nodemon | Dev hot-reload |

### React (client)

| Package | Purpose |
|---|---|
| react + react-dom | UI framework |
| vite | Build tool + dev server |
| react-router-dom | Client-side routing |
| @tanstack/react-query | Server state management |
| zustand | Client state (auth token) |
| axios | HTTP requests |
| socket.io-client | WebSocket client |
| recharts | Charts |
| react-leaflet + leaflet | Maps |
| react-hook-form + zod | Forms + validation |
| react-hot-toast | Toast notifications |
| tailwindcss | Utility CSS |
| lucide-react | Icons |

---

## 19. How Everything Connects

*Assume you remember nothing. Read this first.*

**When the Python ML service starts:**
1. `uvicorn app.main:app` is run from `ml-service/`
2. FastAPI's lifespan triggers: connects to MongoDB Atlas, pings it, prints "MongoDB Connected"
3. Only `GET /` is accessible (returns `{"status": "running"}`)
4. `GET /health` router is defined but NOT mounted — unreachable

**When you want to ingest news:**
1. You call `asyncio.run(ingest_news())` manually (no scheduler is wired yet)
2. `ingest_news()` calls `fetch_latest_news()` → Event Registry API → returns 10 articles
3. For each article: `is_supply_chain_relevant()` → `normalize_text()` → spaCy lemmatization → keyword matching
4. Relevant articles are upserted to `news_articles` collection in MongoDB Atlas
5. Documents land with `classification.riskType = "unknown"` — full ML is not done yet

**When you run database setup:**
1. `python app/database_setup.py` (from ml-service/)
2. Creates `news_articles` collection + 22 indexes + JSON schema validator
3. Run once, idempotent

**The Node.js backend:**
- Dependencies are installed (`node_modules/` exists)
- Only file that exists: `server/src/config/db.js` — a standalone connection test
- `server.js`, `app.js`, all models, routes, controllers, services — **do not exist on disk**
- `npm run dev` would fail (no `src/server.js`)

**The React frontend:**
- Dependencies are declared in `package.json` but `npm install` may not have been run
- `main.jsx` and `App.jsx` exist but import from empty directories
- `npm run dev` would fail (missing imports)

**The tests that actually work:**
```
cd ml-service
venv\Scripts\python.exe -m pytest tests/test_normalizer.py tests/test_relevance_filter.py tests/test_news_ingestion.py -v
```
→ 11/11 tests pass

---

## 20. Development Workflow Map

When adding a new feature to SCRIP, follow this path:

```
New Feature Idea
        ↓
1. Does it involve new data in MongoDB?
   YES → Add field to news_articles schema in database_setup.py
         Update the document-building block in news_ingestion.py
   NEW COLLECTION → Create collection + indexes in database_setup.py
        ↓
2. Does it involve Python ML/NLP processing?
   YES → Add service in ml-service/app/services/
         Add pipeline step in ml-service/app/pipelines/
         Wire into news_ingestion.py or create new pipeline
         Add tests in ml-service/tests/
        ↓
3. Does it need a FastAPI endpoint?
   YES → Create router in ml-service/app/api/
         Mount router in main.py
         Create Pydantic schemas in ml-service/app/schemas/
        ↓
4. Does it need a Node.js API endpoint?
   PREREQUISITE: Create server/src/app.js + server/src/server.js first
   Then:
     → Model: server/src/models/
     → Validator: server/src/validators/
     → Service: server/src/services/
     → Controller: server/src/controllers/
     → Route: server/src/routes/
     → Mount in: server/src/routes/index.js
        ↓
5. Does it need a UI?
   PREREQUISITE: Create client/src/lib/, routes/, etc. first
   Then:
     → Service: client/src/services/
     → Hook: client/src/hooks/
     → Component: client/src/components/
     → Page: client/src/pages/
     → Route: client/src/routes/AppRoutes.jsx
        ↓
6. Write/update tests
   Python: ml-service/tests/
   Node: No test runner configured yet
        ↓
7. Update PROJECT_KNOWLEDGE_BASE.md
```

---

## 21. Where Do I Make This Change?

| If I Want To... | Files/Area to Check |
|---|---|
| Add a new news data source | `ml-service/app/services/` — create new service; wire into `news_ingestion.py` |
| Add a new keyword category | `ml-service/app/pipelines/relevance_filter.py` → `SUPPLY_CHAIN_KEYWORDS` dict |
| Change critical keyword set | `relevance_filter.py` → `CRITICAL_KEYWORDS` set |
| Implement NER (entity extraction) | `ml-service/app/nlp/` — add `ner.py`; call after `normalize_text()` in pipeline |
| Implement risk type classification | `ml-service/app/pipelines/` — add `classifier.py`; update `news_ingestion.py` |
| Add MongoDB index | `ml-service/app/database_setup.py` → `indexes` list in `setup_database()` |
| Change MongoDB collection schema | `database_setup.py` → validator dict AND `news_ingestion.py` → document dict |
| Add a new MongoDB collection | `database_setup.py` — add new setup logic; `database.py` — add collection reference |
| Add a FastAPI endpoint | `ml-service/app/api/` — create router file; mount in `main.py` |
| Expose FastAPI /health properly | `main.py` — uncomment/add `app.include_router(health.router, ...)` |
| Start building Node.js backend | Create `server/src/app.js` + `server/src/server.js` first |
| Add a Mongoose model | `server/src/models/` — create `ModelName.model.js` |
| Add a Node.js API route | `server/src/routes/` → `server/src/routes/index.js` |
| Start React frontend | Create `client/src/lib/queryClient.js` + `client/src/routes/AppRoutes.jsx` first |
| Change spaCy model | `ml-service/.env` → `SPACY_MODEL=` |
| Change embedding model | `ml-service/.env` → `EMBEDDING_MODEL=` |
| Update Event Registry keywords | `event_registry_service.py` → `keywords` list in `fetch_latest_news()` |
| Set max articles per fetch | `event_registry_service.py` → `maxItems=10` parameter |
| Run database setup | `cd ml-service && python app/database_setup.py` |
| Run tests | `cd ml-service && venv\Scripts\python.exe -m pytest tests/ -v` |

---

## 22. Incomplete / Pending Work

### Critical Missing Files (Blocking)

1. **`server/src/app.js` + `server/src/server.js`** — Node.js server cannot start. All downstream server files are blocked.
2. **`server/src/models/`** — No Mongoose models. Seed scripts and services cannot work.
3. **`client/src/lib/queryClient.js`** — `main.jsx` import fails. React app cannot start.
4. **`client/src/routes/AppRoutes.jsx`** — `App.jsx` import fails. React app cannot start.
5. **`app/api/routers/news.py`** — Imports from non-existent `app.crud.news_crud`. Will cause ImportError.
6. **`app/crud/`** — Referenced in `app/api/routers/news.py` but does not exist.

### Hardcoded Placeholders in `news_ingestion.py`

```python
"classification": {
    "isRelevant": relevance["isRelevant"],
    "riskType": "unknown",      # ← Must be replaced with ML classifier output
    "severityScore": 0,         # ← Must be replaced with ML scorer output
    "confidence": 0.0,          # ← Must be replaced with ML confidence
    "method": "rule_based",
},
"entities": {
    "locations": [],            # ← Must be populated by NER pipeline
    "organizations": [],        # ← Must be populated by NER pipeline
    "commodities": [],          # ← Must be populated by commodity extractor
    "industries": [],           # ← Must be populated by industry extractor
},
```

### load_all_models() Not Called

`ml-service/app/main.py` comments out the entire original ML service setup including `load_all_models()`. The sentence-transformer model is never loaded at startup. This means embedding generation is not initialized.

### No Scheduler for Ingestion

`ingest_news()` has no caller in the running application. It must be triggered manually with `asyncio.run()` or wired to a scheduler (cron, n8n, or FastAPI background task).

### app/preprocessing/clean_events.py — Stub

```python
import pandas as pd
df = pd.read_csv("gdelt_raw.csv")  # Only reads, does nothing
```
No functions, no output, no integration.

---

## 23. Potentially Unused / Disconnected Code

| File | Reason Possibly Disconnected |
|---|---|
| `ml-service/app/api/test_gdacs_latest_dias.py` | Standalone exploration script. Not imported by any app code. Not a pytest test. |
| `ml-service/app/api/test_gdacs_geteventdata.py` | Same — standalone exploration. |
| `ml-service/app/api/test_acled.py` | Exploration only. Has undefined `os` (missing `import os`). |
| `ml-service/app/api/test_opensky.py` | Exploration only. Has undefined `os` (missing `import os`). |
| `ml-service/app/api/test_reliefweb.py` | Exploration only. Has undefined `os` (missing `import os`). |
| `ml-service/app/api/test_merge_news_and_gdlet.py` | Exploration script using BigQuery + Event Registry. Not integrated. |
| `ml-service/tests/test_aisstream.py` | Standalone WebSocket connection test. Not a pytest test function. Will run and block waiting for WebSocket data. |
| `ml-service/tests/test.py` | Quick spaCy sanity check. Not a pytest test function. |
| `ml-service/app/preprocessing/clean_events.py` | Reads CSV with no output. Not imported anywhere. |
| `ml-service/app/api/health.py` | Router defined but NOT mounted in `main.py`. Endpoint unreachable. |
| `ml-service/app/api/routers/news.py` | Router with broken import. Not mounted anywhere. |
| `ml-service/app/models/__init__.py` | `load_all_models()` defined but not called from current `main.py`. |
| `datasets/seed/seed_suppliers.js` | Requires server/src/models/ which does not exist. Cannot run. |
| `datasets/seed/seed_news.js` | Requires server/src/models/ which does not exist. Cannot run. |
| `datasets/seed/seed_risk_events.js` | Requires server/src/models/ which does not exist. Cannot run. |
| `scripts/reset_db.js` | Requires server/.env + server models. Currently cannot run fully. |
| `scripts/test_api.sh` | Tests Node.js API endpoints that do not exist yet. |
| `scripts/test_nlp_pipeline.py` | Tests FastAPI endpoints (classify, ner, embed, etc.) that are commented out. |
| `n8n/workflows/*.json` | Workflows reference Node.js endpoints that do not exist. |
| `docker/` | Dockerfiles reference services that are not fully built. |

---

## 24. Problems & Solutions History

| Problem | Cause | Solution Applied | Files Affected | Status |
|---|---|---|---|---|
| `ModuleNotFoundError: No module named 'app'` when running `python test_normalizer.py` from tests/ | Python's sys.path only contained the `tests/` directory | Added `sys.path.insert(0, str(Path(__file__).resolve().parents[1]))` to each test file | `tests/test_normalizer.py`, `tests/test_relevance_filter.py`, `tests/test_news_ingestion.py` | ✅ Resolved |
| `from ml-service.app.nlp.normalizer import ...` — invalid Python import (hyphens not allowed) | Incorrect absolute import path using directory name with hyphen | Changed to `from app.nlp.normalizer import normalize_text` | `app/pipelines/relevance_filter.py` | ✅ Resolved |
| `ModuleNotFoundError: No module named 'spacy'` at import time | `import spacy` at module level crashed import in test environments | Moved import inside `normalize_text()` function (lazy import pattern) | `app/nlp/normalizer.py` | ✅ Resolved |
| `ModuleNotFoundError: No module named 'eventregistry'` at import time | `from eventregistry import *` at module level | Moved import inside `fetch_latest_news()` function (lazy import) | `app/services/event_registry_service.py` | ✅ Resolved |
| `RecursionError: maximum recursion depth exceeded` in database.py | `_LazyCollection` proxy's `__getattr__` accessed `self._collection` which triggered `__getattr__` again | Replaced lazy proxy with direct Motor client instantiation (Motor is safe at import time) | `app/database.py` | ✅ Resolved |
| `pytest-asyncio` and `python-dotenv` installed globally instead of in venv | pip used global Python instead of venv | Uninstalled from global; installed in venv `venv\Scripts\python.exe -m pip install pytest pytest-asyncio` | venv | ✅ Resolved |
| `tests/__init__.py` contained shell commands instead of Python | File created with shell redirection (`type nul > app\__init__.py`) written as content | Replaced with empty file | `tests/__init__.py` | ✅ Resolved |
| `parents[0]` in `database_setup.py` resolved to `app/` instead of `ml-service/` | Off-by-one in Path parents index | Changed `parents[0]` to `parents[1]` | `app/database_setup.py` | ✅ Resolved |
| `AttributeError: module 'app.pipelines' has no attribute 'news_ingestion'` in tests | `patch()` string target used before module was imported into sys.modules | Imported module at top of test file; used `patch.object()` instead | `tests/test_news_ingestion.py` | ✅ Resolved |

---

## 25. Technical Decisions

| Decision | Rationale | Impact |
|---|---|---|
| MongoDB Atlas for storage | *Inferred from implementation* — free tier M0 available, flexible document schema suits variable news article structure | All services share the same Atlas cluster |
| Motor (async) for Python | FastAPI is async-first; Motor provides async MongoDB driver compatible with asyncio | `database.py` uses `AsyncIOMotorClient`; all DB operations in Python must be awaited |
| Lazy import of spaCy in normalizer.py | *Inferred from implementation* — allows test environments without spaCy to import the module | spaCy model loaded on first call, not at import time |
| SHA-256 URL hash for deduplication | *Inferred from implementation* — unique index on `urlHash` prevents duplicate articles across multiple fetch runs | Every article must have a URL; dedup is silent (upsert skips) |
| `$setOnInsert` for MongoDB upserts | *Inferred from implementation* — guarantees idempotency: re-running ingestion never overwrites existing articles | Cannot update an existing article — a new ingestion run will not refresh its data |
| Rule-based relevance filter first | *Inferred from implementation* — fast, no inference cost, inspectable results stored in `ruleFilter{}` | Semantic classification deferred; all current articles have `riskType="unknown"` |
| Store irrelevant articles option | `store_irrelevant=False` default, but parameter available | Allows audit trail of rejected articles when needed |
| MONGODB_NAME set to "Cluster0" | Cluster name used as DB name in .env | *Inconsistency with seed scripts which use "scrip_db"* — needs reconciliation |

---

## 26. Glossary

| Term | Definition |
|---|---|
| SCRIP | Supply Chain Risk Intelligence Platform — the project name |
| Event Registry | Commercial news aggregation API providing article search by keyword |
| GDELT | Global Database of Events, Language and Tone — GDELT Project, hosted on BigQuery |
| GDACS | Global Disaster Alerting Coordination System — disaster event API |
| ACLED | Armed Conflict Location & Event Data Project — geopolitical event data |
| AIS | Automatic Identification System — maritime vessel tracking protocol |
| AISStream.io | WebSocket API providing real-time AIS vessel position data |
| NER | Named Entity Recognition — extracting locations, organizations, persons from text |
| Lemmatization | Reducing words to base form: "routes"→"route", "delays"→"delay" |
| Rule-based filter | Relevance classification using keyword matching (no ML model) |
| urlHash | SHA-256 hash of article URL, used as deduplication key in MongoDB |
| ruleFilter | Embedded document in news_articles storing relevance classification metadata |
| isCritical | Boolean flag set when a high-priority keyword (war, earthquake, etc.) is matched |
| ingest_news() | The main pipeline function — fetch + filter + store articles |
| Motor | Async Python MongoDB driver (`motor.motor_asyncio`) for use with asyncio/FastAPI |
| Bull | Redis-backed Node.js job queue for async ML processing |
| n8n | Open-source workflow automation tool (like Zapier) for scheduling and webhooks |
| JWT | JSON Web Token — stateless authentication mechanism |
| httpOnly cookie | Browser cookie inaccessible to JavaScript, used for refresh tokens |
| Sentence-BERT | Sentence-level BERT embeddings via `sentence-transformers` library (all-MiniLM-L6-v2) |
| Upsert | MongoDB operation: insert if not exists, update if exists (here: skip if exists via $setOnInsert) |
| CAMEO | Conflict and Mediation Event Observations — event coding system used in GDELT |
| en_core_web_sm | spaCy small English language model for tokenization/lemmatization/NER |

---

## 27. Developer Quick Start

### Prerequisites

- Python 3.12 (venv at `venv/`)
- Node.js ≥20 (for server)
- A MongoDB Atlas account with a cluster
- Event Registry API key

### Step 1: Activate Python environment

```powershell
# From project root
venv\Scripts\activate
```

### Step 2: Configure environment variables

```powershell
# ml-service is already configured with real values
# Verify:
Get-Content ml-service\.env

# server/.env needs real values for:
# JWT_SECRET (generate: node -e "console.log(require('crypto').randomBytes(64).toString('hex'))")
# REDIS_URL (get from https://console.upstash.com)
```

### Step 3: Set up MongoDB (one-time)

```powershell
cd ml-service
python app/database_setup.py
# Expected output: "🎉 Database Setup Complete"
```

### Step 4: Run ML Service

```powershell
cd ml-service
uvicorn app.main:app --reload --port 8000
# Verify: GET http://localhost:8000/ returns {"status": "running"}
```

### Step 5: Run tests

```powershell
cd ml-service
venv\Scripts\python.exe -m pytest tests/test_normalizer.py tests/test_relevance_filter.py tests/test_news_ingestion.py -v
# Expected: 11 passed
```

### Step 6: Trigger news ingestion manually

```python
# From ml-service/ directory:
import asyncio
from app.pipelines.news_ingestion import ingest_news
asyncio.run(ingest_news())
```

### Step 7: Node.js backend (BLOCKED — files missing)

```powershell
# Cannot start until server/src/app.js + server/src/server.js are created
# Dependencies are installed: cd server && npm install
```

### Step 8: React frontend (BLOCKED — files missing)

```powershell
# Cannot start until client/src/lib/ and client/src/routes/ are populated
# Install: cd client && npm install
```

---

## 28. Debugging Map

| Problem | First File to Check | Next File | What to Look For |
|---|---|---|---|
| MongoDB not connecting (Python) | `ml-service/app/database.py` | `ml-service/.env` | `MONGODB_URI` and `MONGODB_NAME` set? RuntimeError on import? |
| MongoDB not connecting (Node.js) | `server/src/config/db.js` | `server/.env` | Run `node src/config/db.js` — "You successfully connected" message |
| Event Registry fetch failing | `ml-service/app/services/event_registry_service.py` | `ml-service/.env` | `EVENT_REGISTRY_API` key valid? eventregistry package installed? |
| No articles being stored | `ml-service/app/pipelines/news_ingestion.py` | `relevance_filter.py` | Are articles passing relevance filter? Set `store_irrelevant=True` to debug |
| Keyword not matching | `ml-service/app/pipelines/relevance_filter.py` | `app/nlp/normalizer.py` | Check `SUPPLY_CHAIN_KEYWORDS`. Run `normalize_text(text)` to see lemmatized form |
| spaCy model not found | `ml-service/app/nlp/normalizer.py` | venv | Run: `python -m spacy download en_core_web_sm` in venv |
| pytest ImportError | `ml-service/conftest.py` | test file itself | sys.path correctly set? `tests/__init__.py` is valid Python (empty)? |
| FastAPI endpoint not responding | `ml-service/app/main.py` | specific router file | Is the router mounted with `app.include_router(...)`? |
| React app crashes on start | `client/src/main.jsx` | `client/src/App.jsx` | Missing lib/queryClient.js or routes/AppRoutes.jsx |
| Node.js server won't start | `server/src/server.js` | — | File does not exist yet |

---

## 29. Change Impact Matrix

| Component | Depends On | Used By | Risk If Changed |
|---|---|---|---|
| `app/database.py` | MongoDB Atlas, MONGODB_URI, MONGODB_NAME | `main.py`, `database_setup.py`, `news_ingestion.py`, `news_service.py` | HIGH — changing client/db/collection references breaks entire Python pipeline |
| `app/nlp/normalizer.py` | spaCy, en_core_web_sm | `relevance_filter.py` | HIGH — changing output structure breaks `is_supply_chain_relevant()` |
| `app/pipelines/relevance_filter.py` | `normalizer.py`, SUPPLY_CHAIN_KEYWORDS | `news_ingestion.py`, tests | HIGH — changing output dict structure breaks `news_ingestion.py` document building |
| `app/pipelines/news_ingestion.py` | `event_registry_service.py`, `relevance_filter.py`, `database.py` | Nothing currently — standalone | MEDIUM — changes affect document shape stored in MongoDB |
| `app/services/event_registry_service.py` | `eventregistry` package, EVENT_REGISTRY_API | `news_ingestion.py` | MEDIUM — API key or keyword changes affect what articles are fetched |
| `SUPPLY_CHAIN_KEYWORDS` dict | Nothing | `relevance_filter.py`, test expectations | MEDIUM — removing keywords will break `test_relevance_filter.py` tests |
| `RULE_FILTER_VERSION` | Nothing | `relevance_filter.py` output, MongoDB ruleFilter.version | LOW — version bump is safe; existing data retains old version string |
| `news_articles` collection schema | `database_setup.py` definition | `news_ingestion.py` document builder, `news_service.py` queries | HIGH — schema validator change affects what documents are accepted |
| `urlHash` field + index | SHA-256 implementation in `news_ingestion.py` | Deduplication logic | HIGH — changing hash algorithm or field name breaks deduplication |
| Python venv | All Python packages | All ml-service code | CRITICAL — wrong interpreter = missing packages |

---

## 🤖 AI Development Context

Read this section before generating any code for this project.

### What exists and works
- Python ML service: FastAPI app running on :8000, MongoDB connected, news ingestion pipeline functional
- NLP: spaCy lemmatization + keyword-based relevance filter — 11 passing tests
- MongoDB: `news_articles` collection with 22 indexes and JSON schema validator
- Python environment: `venv/` at project root — always use `venv\Scripts\python.exe`

### What does NOT exist yet (do not assume these exist)
- `server/src/` has only `config/db.js` — no models, routes, controllers, services
- React `client/src/` subdirectories are all empty
- No auth system, no alert system, no risk scoring, no supplier management in code

### Critical conventions
- All Python async DB operations use `motor` (not pymongo directly) and must be `await`ed
- spaCy is lazy-imported in `normalizer.py` — do not add `import spacy` at module level
- `eventregistry` is lazy-imported in `event_registry_service.py` — same reason
- `ingest_news()` builds documents with a specific shape — new fields must be added to both the document dict AND the `database_setup.py` validator
- `urlHash` is the deduplication key — never remove or rename it
- `RULE_FILTER_VERSION = "v1.2"` must be bumped when relevance logic changes
- `sys.path.insert(0, str(Path(__file__).resolve().parents[1]))` must be in every test file header

### Before adding a new feature
1. Check if similar functionality exists (e.g., `news_service.py` already queries by eventUri)
2. If adding a new ML step: add it AFTER relevance filtering in `news_ingestion.py`
3. If adding a new MongoDB field: update `database_setup.py` validator AND `news_ingestion.py` document dict
4. If adding a new FastAPI endpoint: mount the router in `main.py`
5. If fixing `app/api/routers/news.py`: create `app/crud/news_crud.py` that wraps `news_service.get_articles_for_event()`

### Known technical debt
- `MONGODB_NAME=Cluster0` in ml-service/.env vs `scrip_db` in Node.js seed scripts — inconsistent
- `main.py` has commented-out router setup — the health endpoint is unreachable
- `load_all_models()` never called — sentence-transformer never initialized
- Exploration scripts in `app/api/test_*.py` have missing `import os` — will crash if run

---

## 🔄 AI Change Protocol

Before making any change:
1. Read `PROJECT_KNOWLEDGE_BASE.md` in full
2. Identify which component is being changed (see Change Impact Matrix)
3. Trace which files depend on the changed function/file
4. Verify similar functionality does not already exist
5. Make the change
6. Run `venv\Scripts\python.exe -m pytest tests/ -v` — all 11 tests must still pass
7. Update this document with the change log below

### Change Log Template

```
## Change: [Feature/Fix Name]
Date: YYYY-MM-DD
What changed: 
Files changed: 
Functions added: 
Functions modified: 
Functions removed: 
API changes: 
Database changes: 
Workflow changes: 
New dependencies: 
Breaking changes: 
Tests added/updated: 
```
