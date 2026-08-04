# SCRIP — Supply Chain Risk Intelligence Platform

> **Handoff Document** · Last Updated: August 2026  
> Single source of truth for developers and AI agents continuing this project.

---

## Table of Contents

1. [Project Overview](#1-project-overview)
2. [Current Status](#2-current-status)
3. [Architecture Overview](#3-architecture-overview)
4. [Repository Structure](#4-repository-structure)
5. [Technology Stack](#5-technology-stack)
6. [Feature Status Matrix](#6-feature-status-matrix)
7. [Execution Roadmap](#7-execution-roadmap)
8. [ML / AI Architecture](#8-ml--ai-architecture)
9. [Backend Architecture](#9-backend-architecture)
10. [Frontend Architecture](#10-frontend-architecture)
11. [Database Schema](#11-database-schema)
12. [API Reference](#12-api-reference)
13. [Data Flow](#13-data-flow)
14. [External Integrations](#14-external-integrations)
15. [Environment Variables](#15-environment-variables)
16. [Local Development Setup](#16-local-development-setup)
17. [Running the Project](#17-running-the-project)
18. [Testing](#18-testing)
19. [Data Pipeline Scripts](#19-data-pipeline-scripts)
20. [Docker & Deployment](#20-docker--deployment)
21. [Known Issues & Technical Debt](#21-known-issues--technical-debt)
22. [Coding Conventions](#22-coding-conventions)
23. [Future Improvements](#23-future-improvements)
24. [Contribution Guidelines](#24-contribution-guidelines)

---

## 1. Project Overview

**SCRIP** (Supply Chain Risk Intelligence Platform) is an AI-powered monitoring system that scans global news and geopolitical events 24/7 to detect supply-chain disruptions, classify their risk type and severity, and automatically alert organizations about which of their specific suppliers may be affected.

### Problem Statement

Supply chain managers have no automated way to:
- Continuously monitor global news for disruptions (floods, strikes, sanctions, port congestion)
- Determine whether a specific event (e.g., a flood in Surat or a port strike in Mumbai) will impact *their* specific supplier network
- Receive actionable alerts before a disruption cascades into missed deliveries or production halts

SCRIP automates this entire pipeline — from news ingestion to supplier-specific risk scoring and real-time alerting.

### Target Users

Supply chain managers, procurement teams, and logistics analysts at **Indian manufacturing organizations** (initial market focus). The platform is multi-tenant: each organization manages its own supplier network and receives alerts scoped to its suppliers only.

### Scope

The MVP focuses on:
- Global English-language news monitoring via Event Registry API
- Five supply chain risk categories: `natural_disaster`, `geopolitical`, `labor_strike`, `port_congestion`, `transport_delay`
- Indian supplier network (Tier 1–3 suppliers with GeoJSON coordinates)
- Real-time in-app alerts + email notifications

**Explicitly out of scope for MVP:** demand forecasting, RAG chatbots, React Flow supply chain graphs, warehouse CV, PO management, satellite imagery, multi-language UI, admin panel, and audit logs.

---

## 2. Current Status

> **Overall:** Early/Mid Development — ML pipeline is production-ready; Node.js backend and React frontend are scaffolded but not yet functional.

| Layer | Status | Summary |
|---|---|---|
| **ML Service (FastAPI)** | 🟡 Partially Complete | Inference endpoint working; news ingestion pipeline functional; `main.py` has commented-out code and duplicate blocks |
| **DistilBERT Model** | ✅ Complete | Trained, quantized, deployed at `POST /predict` |
| **Training Data Pipeline** | ✅ Complete | 1,818 samples built from GDELT + manual labeling + LLM pseudo-labels |
| **Node.js Backend** | 🔴 Scaffolded Only | `package.json` + `src/config/db.js` exist; all models, routes, controllers, services missing |
| **React Frontend** | 🔴 Scaffolded Only | `main.jsx`, `App.jsx`, `index.css` exist; all `src/` subdirectories are empty |
| **MongoDB** | 🟡 Partial | `news_articles` collection confirmed created with 22 indexes; all other collections not yet created |
| **Authentication** | 🔴 Not Implemented | Designed in `SCRIP_Technical_Foundation.md`; no code exists |
| **Supplier Management** | 🔴 Not Implemented | Seed scripts exist but require Mongoose models that don't exist yet |
| **Alerts / WebSockets** | 🔴 Not Implemented | socket.io installed, not wired |
| **Docker / Deployment** | 🟡 Designed | Dockerfiles written; not tested end-to-end |
| **n8n Workflows** | 🟡 Designed | JSON workflows exported; require Node.js `/internal` routes to exist first |

### What Works Right Now

```
1. FastAPI starts on :8000 — GET / returns {"status": "running"}
2. POST /predict — DistilBERT classification (relevance + risk_type)
3. POST /ner — spaCy named entity extraction
4. GET /api/v1/health — model status check
5. Python news ingestion pipeline (manual trigger via asyncio.run)
6. MongoDB news_articles collection with 22 indexes
7. 11 pytest tests passing (normalizer, relevance filter, news ingestion)
```

### What Does NOT Work Yet

```
- Node.js server (src/server.js missing — server cannot start)
- React app (imports from empty directories — app crashes)
- Supplier CRUD, auth, alerts, dashboard APIs — not implemented
- Scheduled news ingestion — no scheduler wired
- n8n workflows — require Node.js internal routes first
```

---

## 3. Architecture Overview

```mermaid
graph TD
    Browser["🌐 Browser\nReact + Vite\nPort 5173"]
    Node["⚙️ Node.js / Express\nPort 5000\nAuth · Suppliers · Alerts · Dashboard\nBull Queue · Socket.io"]
    FastAPI["🧠 Python FastAPI\nPort 8000\nDistilBERT · NER · Embeddings\nRisk Scoring"]
    MongoDB[("🍃 MongoDB Atlas\nscrip_db")]
    n8n["🔄 n8n\nPort 5678\nNews Fetch Schedule\nAlert Emails"]
    EventRegistry["📰 Event Registry API\nNews Articles"]
    Redis[("⚡ Upstash Redis\nBull Job Queue")]

    Browser -- "REST + WebSocket" --> Node
    Node -- "HTTP internal" --> FastAPI
    Node -- "Mongoose" --> MongoDB
    Node -- "Bull jobs" --> Redis
    FastAPI -- "Motor async" --> MongoDB
    n8n -- "Cron → POST /internal/articles/batch" --> Node
    EventRegistry -- "fetch_latest_news()" --> FastAPI
```

### Service Responsibilities

| Service | Port | Owns |
|---|---|---|
| **React (Vite)** | 5173 | All UI pages; calls Node.js REST API only; receives Socket.io alerts |
| **Node.js / Express** | 5000 | Auth, Supplier CRUD, Alerts, Dashboard APIs, Bull queue, Socket.io server |
| **Python FastAPI** | 8000 | NLP (classify, NER, embed, match, score); DistilBERT inference; reads MongoDB for supplier embeddings |
| **MongoDB Atlas** | — | All persistent data; direct access from both Node.js (Mongoose) and FastAPI (Motor) |
| **n8n** | 5678 | Scheduled news fetch from NewsAPI → POST to Node.js; alert email dispatch; weekly report trigger |
| **Upstash Redis** | — | Bull job queue backing store for async ML processing |

---

## 4. Repository Structure

```
supply_chain_risk_intelligence/
│
├── PROJECT_KNOWLEDGE_BASE.md         ← Detailed internal reference (read before coding)
├── SCRIP_Technical_Foundation.md     ← Complete design blueprint for all services
├── docker-compose.yml                ← Production 4-service orchestration
├── docker-compose.dev.yml            ← Dev hot-reload overrides
├── package.json                      ← Root-level minimal package (express, mongoose)
│
├── client/                           ← React + Vite frontend [SCAFFOLDED ONLY]
│   ├── package.json                  ← All deps declared (react, zustand, recharts, etc.)
│   ├── vite.config.js                ← Dev proxy to :5000
│   ├── tailwind.config.js
│   ├── index.html
│   ├── .env.example
│   └── src/
│       ├── App.jsx                   ← Renders <AppRoutes /> [exists]
│       ├── main.jsx                  ← React entry point [exists, imports break at runtime]
│       ├── index.css                 ← Tailwind + Leaflet CSS [exists]
│       ├── components/               ← EMPTY
│       ├── hooks/                    ← EMPTY
│       ├── lib/                      ← EMPTY (main.jsx imports queryClient from here → crash)
│       ├── pages/                    ← EMPTY
│       ├── routes/                   ← EMPTY (App.jsx imports AppRoutes from here → crash)
│       ├── services/                 ← EMPTY
│       ├── store/                    ← EMPTY
│       └── utils/                   ← EMPTY
│
├── server/                           ← Node.js + Express backend [SCAFFOLDED ONLY]
│   ├── package.json                  ← All deps declared and installed
│   ├── .env                          ← ⚠ Real credentials — do not commit
│   ├── .env.example
│   └── src/
│       └── config/
│           └── db.js                 ← Standalone MongoDB ping test (not a module)
│   ⚠ src/models/, routes/, controllers/, services/, middleware/,
│     jobs/, sockets/, app.js, server.js — ALL MISSING FROM DISK
│
├── ml-service/                       ← Python FastAPI ML service [ACTIVE]
│   ├── requirements.txt              ← Full pinned dependency list
│   ├── .env                          ← ⚠ Real credentials + API keys
│   ├── conftest.py                   ← pytest sys.path setup
│   ├── pytest.ini                    ← asyncio_mode=auto, testpaths=tests
│   ├── app/
│   │   ├── main.py                   ← FastAPI app; MongoDB ping on startup
│   │   ├── database.py               ← Motor client; exports client/db/news_articles
│   │   ├── database_setup.py         ← One-time: create collection + 22 indexes + validator
│   │   ├── routers/
│   │   │   ├── models.py             ← POST /predict (DistilBERT) + POST /ner (spaCy)
│   │   │   └── ner.py                ← Standalone NER router (duplicate of models.py NER)
│   │   ├── inference/
│   │   │   └── predictor.py          ← SCRIPPredictor: loads quantized DistilBERT, .predict()
│   │   ├── nlp/
│   │   │   └── normalizer.py         ← spaCy lemmatization; lazy import; model cached
│   │   ├── pipelines/
│   │   │   ├── relevance_filter.py   ← Keyword-based relevance classifier (6 categories)
│   │   │   └── news_ingestion.py     ← Fetch → filter → upsert pipeline
│   │   ├── services/
│   │   │   ├── event_registry_service.py ← Event Registry API wrapper
│   │   │   └── news_service.py           ← Query news_articles by eventUri
│   │   ├── api/
│   │   │   ├── health.py             ← GET /api/v1/health (mounted but duplicated)
│   │   │   └── routers/
│   │   │       └── news.py           ← ⚠ BROKEN: imports non-existent app.crud.news_crud
│   │   ├── models/
│   │   │   └── __init__.py           ← spaCy + sentence-transformer loader singleton
│   │   ├── preprocessing/
│   │   │   └── clean_events.py       ← Full GDELT CSV cleaning + CAMEO mapping pipeline
│   │   ├── schemas/                  ← EMPTY — no Pydantic schemas yet
│   │   └── utils/                   ← EMPTY
│   ├── models/
│   │   ├── checkpoints/
│   │   │   ├── best_model_quantized.pt ← Production INT8 quantized DistilBERT (~65MB)
│   │   │   ├── best_model.pt           ← FP32 training checkpoint (~260MB)
│   │   │   └── label_map.json          ← risk_type label → integer ID mapping
│   │   └── REGISTRY_DOC.md           ← Model performance metrics and training notes
│   ├── scripts/                      ← Data pipeline scripts (see Section 19)
│   └── tests/
│       ├── test_normalizer.py        ← 4 tests [✅ passing]
│       ├── test_relevance_filter.py  ← 4 tests [✅ passing]
│       └── test_news_ingestion.py    ← 3 async mocked tests [✅ passing]
│
├── datasets/
│   ├── raw/
│   │   ├── gdelt_12_months.csv       ← 12 months GDELT supply-chain events from BigQuery
│   │   └── gdelt_raw.csv             ← Raw GDELT output (clean_events.py input)
│   ├── processed/
│   │   ├── final_dataset.json        ← 1,818 samples — used for DistilBERT fine-tuning
│   │   ├── train_data.json           ← 1,272 training samples (stratified)
│   │   ├── val_data.json             ← 273 validation samples
│   │   ├── test_data.json            ← 273 test samples
│   │   ├── labeling_batch1.json      ← 90 manually labeled articles
│   │   ├── labeled_batch1.json       ← Manual labels (alternate file)
│   │   ├── training_data_pseudo4.json ← ~1,728 LLM-verified pseudo-labels
│   │   ├── gdelt_clean.csv           ← Cleaned GDELT output
│   │   ├── gdelt_training_ready.csv  ← CAMEO-mapped, sampled, scrape-ready
│   │   ├── non_english_ids.json      ← IDs of non-English articles to exclude
│   │   ├── db_duplicate_ids.json     ← Duplicate article IDs
│   │   └── language_mismatch_sample.json ← Sample of non-English articles for audit
│   └── seed/
│       ├── seed_suppliers.js         ← Inserts 50 synthetic Indian suppliers
│       ├── seed_news.js              ← Inserts sample news articles
│       └── seed_risk_events.js       ← Inserts 5 sample risk events
│
├── scripts/
│   ├── generate_suppliers.py         ← Generates synthetic_suppliers.json (CLI, 500 default)
│   ├── reset_db.js                   ← Drops all collections + re-seeds (dev only)
│   ├── test_api.sh                   ← curl smoke tests for Node.js API
│   └── test_nlp_pipeline.py          ← Smoke tests for FastAPI endpoints
│
├── docker/
│   ├── Dockerfile.client             ← nginx + Vite build (2-stage)
│   ├── Dockerfile.server             ← Node.js 20 Alpine
│   ├── Dockerfile.ml                 ← Python 3.11 slim; pre-downloads spaCy model
│   └── nginx.conf                    ← SPA routing + /api + /socket.io proxy
│
├── n8n/
│   ├── README.md
│   └── workflows/
│       ├── news-ingestion.json       ← Cron every 4h → NewsAPI → POST /internal/articles/batch
│       ├── alert-email.json          ← Webhook → Gmail for critical/high alerts
│       └── weekly-report.json        ← Monday 8AM → generate executive reports
│
├── docs/                             ← Project documentation
│   ├── README.md                     ← This file
│   ├── api-reference.md              ← Complete REST + FastAPI endpoint docs
│   ├── database-schema.md            ← All collection schemas
│   ├── setup-guide.md                ← Step-by-step local setup
│   ├── demo-script.md                ← Evaluator demo walkthrough
│   ├── maritime_intelligence.md      ← AIS vessel tracking MVP spec
│   ├── Backend_Integration_Guide_&_ML_Handoff.md
│   └── label_schema.md               ← Training data labeling schema
│
└── .github/
    └── workflows/
        └── ci.yml                    ← GitHub Actions: Node syntax check + pytest + React build
```

---

## 5. Technology Stack

### Python / ML Service

| Package | Version | Purpose |
|---|---|---|
| `fastapi` | 0.138.2 | Web framework for ML API |
| `uvicorn` | 0.49.0 | ASGI server |
| `pydantic` | 2.13.4 | Request/response validation |
| `motor` | 3.7.x | Async MongoDB driver (asyncio-compatible) |
| `pymongo` | 4.17.0 | Sync MongoDB driver (database_setup.py) |
| `spacy` + `en_core_web_sm` | 3.8.x | Tokenization, lemmatization, NER |
| `sentence-transformers` | 5.6.0 | Semantic embeddings (all-MiniLM-L6-v2, planned) |
| `transformers` | — | HuggingFace DistilBERT (training + inference) |
| `torch` | 2.12.1 | PyTorch for DistilBERT inference (quantized INT8) |
| `scikit-learn` | 1.9.0 | Cosine similarity matching (planned) |
| `eventregistry` | 9.1 | Event Registry news API client |
| `python-dotenv` | 1.2.2 | .env file loading |
| `pytest` + `pytest-asyncio` | — | Test runner with async support |
| `google-cloud-bigquery` | 3.42.1 | GDELT data extraction from BigQuery |
| `pandas` | 3.0.3 | GDELT CSV processing |
| `geopy` | 2.4.1 | Reverse geocoding (exploration) |

### Node.js / Backend

| Package | Version | Purpose |
|---|---|---|
| `express` | 4.19.2 | HTTP framework |
| `mongoose` | 8.4.1 | MongoDB ODM + schema validation |
| `jsonwebtoken` | 9.0.2 | JWT access/refresh tokens |
| `bcryptjs` | 2.4.3 | Password hashing (12 rounds) |
| `cookie-parser` | 1.4.6 | httpOnly refresh token cookie |
| `bull` | 4.12.9 | Redis-backed async job queue |
| `ioredis` | 5.3.2 | Redis client for Bull |
| `socket.io` | 4.7.5 | WebSocket real-time alert broadcast |
| `helmet` | 7.1.0 | HTTP security headers |
| `cors` | 2.8.5 | CORS with credentials support |
| `joi` | 17.13.1 | Request body validation |
| `winston` | 3.13.0 | Structured logging |
| `multer` | 1.4.5-lts.1 | CSV file upload handling |
| `csv-parse` | 5.5.6 | Parse supplier CSV imports |
| `axios` | 1.7.2 | HTTP calls to FastAPI ML service |
| `node-cron` | 3.0.3 | Backup scheduler |
| `nodemon` | 3.1.4 | Dev hot-reload |

### React / Frontend

| Package | Version | Purpose |
|---|---|---|
| `react` + `react-dom` | 18.3.1 | UI framework |
| `vite` | 5.3.1 | Build tool + dev server |
| `react-router-dom` | 6.23.1 | Client-side routing |
| `@tanstack/react-query` | 5.45.1 | Server state caching + background refetch |
| `zustand` | 4.5.3 | Client state (access token, user, UI) |
| `axios` | 1.7.2 | HTTP requests to Node.js |
| `socket.io-client` | 4.7.5 | WebSocket client for real-time alerts |
| `recharts` | 2.12.7 | Line/pie/bar charts for dashboard |
| `leaflet` + `react-leaflet` | 1.9.4 + 4.2.1 | Interactive supplier location map |
| `react-hook-form` + `zod` | 7.52.0 + 3.23.8 | Form state + schema validation |
| `react-hot-toast` | 2.4.1 | Toast notifications for alerts |
| `lucide-react` | 0.395.0 | Icon library |
| `tailwindcss` | 3.4.4 | Utility CSS framework |
| `class-variance-authority` + `clsx` + `tailwind-merge` | — | shadcn/ui component utilities |

### Infrastructure

| Tool | Purpose |
|---|---|
| MongoDB Atlas (M0 free tier) | Primary data store for all services |
| Upstash Redis | Bull job queue backing store |
| Docker + docker-compose | Multi-service containerization |
| nginx 1.25 | React SPA serving + API proxy |
| GitHub Actions | CI: syntax check + pytest + React build |
| n8n | Workflow automation: news schedule, alert emails, weekly reports |
| Google Colab (T4 GPU) | DistilBERT fine-tuning (training complete) |

---

## 6. Feature Status Matrix

| Feature | Python ML | Node.js | React | MongoDB | Notes |
|---|---|---|---|---|---|
| **News ingestion (Event Registry)** | ✅ Working | 🔴 Missing | 🔴 Missing | ✅ `news_articles` | Manual trigger only; no scheduler |
| **DistilBERT classification** | ✅ `POST /predict` | 🔴 Not wired | 🔴 Missing | 🔴 Not stored | `best_model_quantized.pt` deployed |
| **NER (entity extraction)** | ✅ `POST /ner` | 🔴 Not wired | 🔴 Missing | 🔴 entities{} empty | spaCy GPE/ORG/LOC |
| **Relevance filter (keyword NLP)** | ✅ Implemented | 🔴 Missing | 🔴 Missing | ✅ Stored in ruleFilter{} | 6 categories, ~50 keywords, v1.2 |
| **spaCy lemmatization** | ✅ Implemented | — | — | ✅ nlpNormalization{} | Lazy-loaded, cached |
| **MongoDB collection + 22 indexes** | ✅ Confirmed | — | — | ✅ Created | Run `database_setup.py` once |
| **Sentence-BERT embeddings** | 🔴 Model loaded, not called | 🔴 Missing | 🔴 Missing | 🔴 Not stored | Loader exists in `models/__init__.py` |
| **Cosine similarity matching** | 🔴 Not implemented | 🔴 Missing | 🔴 Missing | 🔴 No supplier embeddings | Planned in `matcher.py` |
| **Composite risk scoring** | 🔴 Not implemented | 🔴 Missing | 🔴 Missing | 🔴 score fields empty | Formula designed: Geo×0.25 + Perf×0.25 + News×0.35 + Conc×0.15 |
| **User authentication (JWT)** | — | 🔴 Missing | 🔴 Missing | 🔴 No `users` collection | Fully designed in Foundation doc |
| **Supplier CRUD** | — | 🔴 Missing | 🔴 Missing | 🔴 No `suppliers` collection | Seed scripts ready (need Mongoose models) |
| **Alert system** | — | 🔴 Missing | 🔴 Missing | 🔴 No `alerts` collection | socket.io installed |
| **Dashboard KPIs** | — | 🔴 Missing | 🔴 Missing | — | `/api/dashboard/overview` designed |
| **Risk event feed** | — | 🔴 Missing | 🔴 Missing | 🔴 No `risk_events` collection | |
| **WebSocket real-time alerts** | — | 🔴 Missing | 🔴 Missing | — | socket.io installed both sides |
| **Executive reports** | — | 🔴 Missing | 🔴 Missing | 🔴 No collection | Weekly summary designed |
| **n8n news automation** | — | 🔴 `/internal` routes missing | — | — | JSON workflows exported and ready |
| **Docker deployment** | 🟡 Dockerfile written | 🟡 Dockerfile written | 🟡 Dockerfile written | — | Not tested end-to-end |
| **AIS maritime tracking** | 🔴 Exploration only | 🔴 Missing | 🔴 Missing | 🔴 Missing | Spec in `docs/maritime_intelligence.md` |

**Legend:** ✅ Working · 🟡 Partial/Designed · 🔴 Not Yet Implemented

---

## 7. Execution Roadmap

### Current Position: Between Phase 1 (ML) and Phase 2 (Backend)

```
Phase 0 — Data & ML Foundation        ████████████████████  100% COMPLETE
Phase 1 — FastAPI Inference Service   ████████████████░░░░   80% COMPLETE
Phase 2 — Node.js Backend             ░░░░░░░░░░░░░░░░░░░░    0% (scaffolded only)
Phase 3 — React Frontend              ░░░░░░░░░░░░░░░░░░░░    0% (scaffolded only)
Phase 4 — Integration & Automation    ░░░░░░░░░░░░░░░░░░░░    0%
Phase 5 — Polish & Deploy             ░░░░░░░░░░░░░░░░░░░░    0%
```

---

### Phase 0 — Data & ML Foundation ✅ COMPLETE

| Milestone | Status |
|---|---|
| Extract 12 months GDELT events from BigQuery | ✅ Done |
| Clean + CAMEO-map GDELT data | ✅ Done |
| Ingest articles to MongoDB via Event Registry | ✅ Done |
| Build 90 manually labeled training articles | ✅ Done |
| Generate ~1,728 pseudo-labels via LLM | ✅ Done |
| Translate non-English articles | ✅ Done |
| Build final_dataset.json (1,818 samples) | ✅ Done |
| Fine-tune DistilBERT on Colab T4 | ✅ Done |
| Quantize model to INT8 (~65MB) | ✅ Done |
| MongoDB news_articles collection + 22 indexes | ✅ Done |

---

### Phase 1 — FastAPI Inference Service 🟡 80% Complete

| Milestone | Status | Next Step |
|---|---|---|
| `POST /predict` DistilBERT endpoint | ✅ Working | — |
| `POST /ner` spaCy entity extraction | ✅ Working | — |
| `GET /api/v1/health` | ✅ Working | — |
| News ingestion pipeline (manual trigger) | ✅ Working | Wire to scheduler |
| `main.py` cleanup (remove duplicate code blocks) | 🔴 Needed | Remove second lifespan/app definition |
| Mount `health_router` properly (currently duplicated) | 🔴 Needed | Deduplicate route mounting |
| Fix `app/api/routers/news.py` broken import | 🔴 Needed | Create `app/crud/news_crud.py` |
| `POST /embed` — Sentence-BERT embeddings | 🔴 Not Started | Wire `models/__init__.py` embedder |
| `POST /match` — cosine similarity supplier matching | 🔴 Not Started | Implement `matcher.py` |
| `POST /score` — composite risk score | 🔴 Not Started | Implement `risk_scorer.py` |
| Scheduled ingestion (cron or FastAPI background task) | 🔴 Not Started | Add APScheduler or BackgroundTasks |

---

### Phase 2 — Node.js Backend 🔴 Not Started

**Priority order (must build in this sequence):**

1. `server/src/app.js` + `server/src/server.js` ← **unblocks everything**
2. `src/config/env.js` — validate required env vars on startup
3. `src/utils/logger.js`, `src/utils/apiResponse.js`, `src/utils/jwt.js`
4. `src/middleware/asyncHandler.js`, `src/middleware/error.middleware.js`
5. `src/models/User.model.js` + `Organization.model.js`
6. `src/services/auth.service.js` + `src/controllers/auth.controller.js`
7. `src/middleware/auth.middleware.js` (verifyJWT)
8. `src/routes/auth.routes.js` + `src/routes/index.js`
9. ✅ **Checkpoint: Auth works end-to-end**
10. `src/models/Supplier.model.js`
11. Supplier CRUD service + controller + routes
12. ✅ **Checkpoint: Supplier management works**
13. `src/models/NewsArticle.model.js` + `RiskEvent.model.js`
14. Bull queue + `newsProcessor.worker.js` → calls FastAPI `/predict` + `/ner`
15. `src/routes/internal.routes.js` (for n8n + FastAPI callbacks)
16. ✅ **Checkpoint: News flows to classification**
17. `src/models/Alert.model.js`
18. Alert service + Socket.io wiring
19. ✅ **Checkpoint: Alerts fire and push to browser**
20. Dashboard, reports services + routes

---

### Phase 3 — React Frontend 🔴 Not Started

**Priority order:**

1. `client/src/lib/queryClient.js` + `client/src/routes/AppRoutes.jsx` ← **unblocks app from crashing**
2. `client/src/services/api.js` — Axios instance with JWT interceptors + refresh logic
3. `client/src/store/authStore.js` — Zustand store
4. Login + Register pages
5. `AppLayout.jsx` — Sidebar + TopBar
6. ✅ **Checkpoint: Auth flow works**
7. Supplier list page (table) + Add Supplier drawer
8. Supplier map view (Leaflet)
9. ✅ **Checkpoint: Supplier management visible**
10. Risk feed page, News page, Alert center
11. Dashboard page (KPIs + charts)
12. Real-time alerts via `useSocket.js`

---

### Phase 4 — Integration & Automation

- Wire n8n workflows to live Node.js internal routes
- Wire FastAPI `/match` + `/score` to supplier risk update pipeline
- End-to-end test: Event Registry → MongoDB → ML → Risk Event → Alert → Browser

### Phase 5 — Polish & Deploy

- Docker Compose end-to-end test locally
- Deploy: Railway (Node.js + FastAPI) or Render, Vercel (React)
- Production MongoDB Atlas config
- Rate limiting, input sanitization hardening

---

## 8. ML / AI Architecture

### Model: SCRIPClassifier (DistilBERT dual-head)

```
Input text (max 256 tokens)
        ↓
DistilBertTokenizerFast
        ↓
DistilBertModel (distilbert-base-uncased)
  last_hidden_state[:, 0] → CLS token pooling
        ↓
Dropout(0.1)
        ↓
    ┌─────────────────┬──────────────────────┐
    ↓                 ↓
Linear(hidden, 2)   Linear(hidden, 6)
Relevance head      Risk-type head
    ↓                 ↓
Softmax              Softmax
    ↓                 ↓
relevant (0/1)      risk_type (6 classes)
confidence           confidence
```

**File:** `ml-service/app/inference/predictor.py`  
**Model weights:** `ml-service/models/checkpoints/best_model_quantized.pt` (INT8 dynamic quantization)  
**Label map:** `ml-service/models/checkpoints/label_map.json`

### Risk Type Classes

| ID | Class | Description |
|---|---|---|
| 0 | `other` | Not supply-chain relevant |
| 1 | `geopolitical` | Sanctions, tariffs, conflicts, embargoes |
| 2 | `labor_strike` | Strikes, unions, walkouts, wage disputes |
| 3 | `port_congestion` | Port backlogs, berth delays, customs |
| 4 | `natural_disaster` | Earthquakes, floods, hurricanes, wildfires |
| 5 | `transport_delay` | Rail/truck/freight/airline disruptions |

### Model Performance (Test Set, n=273)

| Task | Metric | Score |
|---|---|---|
| Binary relevance | Accuracy | 76% |
| Binary relevance | Recall (relevant class) | 80% |
| Risk-type classification | Accuracy | 64% |
| Risk-type classification | Macro F1 | 0.58 |
| Best class (transport_delay) | Recall | 0.82 |

**Known limitations:**
- Natural disaster class has elevated false-positive rate → mitigated by keyword guard in `predictor.py`
- Severity scoring (1–5) not modeled in v1 — insufficient labeled data
- All text truncated to 2,000 chars before tokenization

### Rule-Based Guard (natural_disaster false positives)

```python
# predictor.py — applied after model inference
NATURAL_DISASTER_KEYWORDS = re.compile(
    r"\b(earthquake|flood|hurricane|wildfire|storm|typhoon)\b"
)
if risk_type == "natural_disaster" and not NATURAL_DISASTER_KEYWORDS.search(text.lower()):
    risk_type = "other"
    risk_confidence *= 0.5  # flag as low-confidence override
```

### Rule-Based Relevance Filter (pre-classification)

**File:** `ml-service/app/pipelines/relevance_filter.py`  
**Version:** `v1.2` (bump this when logic changes)

```
SUPPLY_CHAIN_KEYWORDS (6 categories, ~50 keywords):
  logistics:       logistics, shipment, shipping, cargo, freight, container, port,
                   warehouse, transport, carrier, route, terminal, vessel, export,
                   import, dock, trucking, rail
  suppliers:       supplier, vendor, manufacturer, factory, production, assembly,
                   procurement, plant
  disruptions:     strike, shutdown, delay, disruption, blockade, shortage, congestion
  natural_disasters: earthquake, flood, hurricane, cyclone, storm, wildfire, drought, tsunami
  geopolitical:    sanction, war, conflict, embargo, protest, military, tariff
  industries:      semiconductor, automotive, pharmaceutical, electronics, energy, oil, gas

CRITICAL_KEYWORDS (7):  earthquake, hurricane, war, sanction, strike, blockade, shutdown
```

Matching uses spaCy lemmatization first, then regex `\bkeyword\b` on the lemmatized text. This ensures "routes" → "route", "delays" → "delay", etc.

### Training Data Pipeline

```mermaid
graph LR
    BQ["Google BigQuery\nGDELT 12 months"] -->|extract_gdelt.py| RAW["gdelt_12_months.csv"]
    RAW -->|clean_events.py| READY["gdelt_training_ready.csv"]
    ER["Event Registry API"] -->|news_ingestion.py| MONGO[("MongoDB\nnews_articles")]
    MONGO -->|pseudo_label.py| PSEUDO["training_data_pseudo4.json\n~1,728 rows"]
    MONGO -->|label_cli.py| MANUAL["labeling_batch1.json\n90 rows"]
    MONGO -->|translate_classify.py| TRANS["translated_labeled.json"]
    PSEUDO & MANUAL & TRANS -->|build_final_dataset.py| FINAL["final_dataset.json\n1,818 samples"]
    FINAL -->|split_dataset.py| SPLITS["train 1272 / val 273 / test 273"]
    SPLITS -->|"Fine-tune\nColab T4 GPU"| MODEL["best_model.pt\n~260MB FP32"]
    MODEL -->|"Dynamic INT8\nQuantization"| QUANT["best_model_quantized.pt\n~65MB"]
```

---

## 9. Backend Architecture

> **Status: Not yet implemented.** The full structure below is designed in `SCRIP_Technical_Foundation.md`. Only `server/src/config/db.js` exists on disk.

### Designed Directory Structure

```
server/src/
├── app.js              ← Express app setup (cors, helmet, routes, error handler)
├── server.js           ← HTTP server + Socket.io + listen()
├── config/
│   ├── db.js           ← Mongoose connect (currently: standalone ping test only)
│   ├── redis.js        ← Bull/ioredis connection
│   └── env.js          ← Fail-fast env var validation at startup
├── controllers/        ← Thin layer: extract req → call service → send response
├── services/           ← All business logic; calls models + external services
├── routes/             ← URL → controller mapping + middleware per route
├── middleware/
│   ├── auth.middleware.js    ← verifyJWT: attaches req.user = {userId, organizationId, role}
│   ├── error.middleware.js   ← Global error handler → consistent JSON errors
│   ├── validate.middleware.js ← Joi schema validation
│   └── asyncHandler.js       ← Wraps async controllers to forward errors
├── models/             ← Mongoose schemas (see Database Schema section)
├── validators/         ← Joi schemas for request bodies
├── jobs/
│   ├── queue.js        ← Bull queue definitions
│   └── workers/
│       ├── newsProcessor.worker.js ← Queue consumer: POST to FastAPI → store results
│       └── riskScorer.worker.js    ← Recalculate supplier risk scores
├── utils/
│   ├── logger.js       ← Winston structured logger
│   ├── jwt.js          ← signToken(), verifyToken()
│   └── apiResponse.js  ← success(res, data), error(res, msg, code) helpers
└── sockets/
    └── socketHandler.js ← Socket.io: join org room, emit 'new_alert' events
```

### Request Flow

```
HTTP Request
  → cors() → helmet() → express.json()
  → verifyJWT() (protected routes)
  → validate() (if schema)
  → Controller (extracts req.*) → calls Service
  → Service (business logic) → calls Model / mlClient / geocoding
  → Response via apiResponse.success() or apiResponse.error()
  → Errors → error.middleware.js → { success: false, message, code }
```

### Authentication Design

- **Access token:** JWT, 15-minute expiry, stored in memory (Zustand)
- **Refresh token:** JWT, 7-day expiry, stored in httpOnly cookie
- **Password hashing:** bcryptjs, 12 rounds
- **Token rotation:** New refresh token issued on every `/auth/refresh` call
- **Roles:** `admin` (first user in org), `manager`, `viewer`
- **Multi-tenancy:** `req.user.organizationId` is set by `verifyJWT`; every data query filters by it

### Bull Job Queue Flow

```
n8n (cron) → POST /internal/articles/batch
              ↓
         Node.js adds jobs to Bull 'news-processing' queue
              ↓
    newsProcessor.worker.js picks up job
              ↓
    POST http://ml:8000/pipeline/process-article
              ↓
    FastAPI: classify + NER + embed
              ↓
    Node.js stores result in MongoDB
    Creates risk_event if threshold exceeded
    Creates alerts for affected organizations
    Emits 'new_alert' via Socket.io
```

---

## 10. Frontend Architecture

> **Status: Not yet implemented.** `App.jsx`, `main.jsx`, and `index.css` exist. All `src/` subdirectories are empty. Running `npm run dev` will crash due to missing imports.

### Blocking Files to Create First

```
client/src/lib/queryClient.js      ← main.jsx imports { queryClient } from here
client/src/routes/AppRoutes.jsx    ← App.jsx imports AppRoutes from here
```

### Designed Page Structure

| Page | Route | Purpose |
|---|---|---|
| `LoginPage` | `/login` | Email + password login |
| `RegisterPage` | `/register` | Register user + organization |
| `DashboardPage` | `/dashboard` | KPI cards, risk trend chart, top risks panel |
| `SuppliersPage` | `/suppliers` | Supplier table + map toggle |
| `SupplierDetailPage` | `/suppliers/:id` | Risk score, alerts, risk events tabs |
| `RiskFeedPage` | `/risk-feed` | All risk events with filters |
| `NewsPage` | `/news` | Processed news article grid |
| `AlertCenterPage` | `/alerts` | Alert list, mark read, resolve |
| `ReportsPage` | `/reports` | Weekly executive summaries |

### State Management

| Store | Library | What it stores |
|---|---|---|
| `authStore.js` | Zustand | `accessToken` (memory only), `user`, `organizationId` |
| `uiStore.js` | Zustand | `sidebarOpen`, `activeFilters` |
| Server state | TanStack Query | All API responses — cached, auto-refreshed |

### API Client Design (`src/services/api.js`)

```
Axios instance:
  baseURL: VITE_API_URL
  withCredentials: true   ← sends httpOnly refresh cookie automatically

Request interceptor:
  Inject Authorization: Bearer <accessToken from Zustand>

Response interceptor:
  On 401: attempt POST /auth/refresh → retry original request
           On refresh failure: clearAuth() → redirect to /login
```

### Socket.io Integration

```
src/lib/socket.js      ← singleton: io(VITE_SOCKET_URL, { withCredentials: true })
src/hooks/useSocket.js ← on mount: socket.emit('join-org', orgId)
                         listen for 'new_alert' → react-hot-toast + invalidate alerts query
```

---

## 11. Database Schema

**Type:** MongoDB Atlas  
**Database:** `scrip_db`  
**Multi-tenancy pattern:** Every document owned by an organization includes `organizationId: ObjectId`. Every query filters by `organizationId: req.user.organizationId`.

---

### `news_articles` ✅ Confirmed Created

| Field | Type | Required | Description |
|---|---|---|---|
| `url` | String | ✅ | Original article URL |
| `urlHash` | String | ✅ | SHA-256 of URL — **deduplication key** (unique index) |
| `title` | String | ✅ | Article headline |
| `content` | String/null | — | First 500 chars of body |
| `source` | String | ✅ | Publication name |
| `publishedAt` | Date | ✅ | ISO8601 publish timestamp |
| `publishedDate/Year/Month/Day` | String/Int | — | Date parts for analytics |
| `ingestedAt` | Date | ✅ | When system fetched it |
| `processedAt` | Date/null | — | Set when ML pipeline completes |
| `language` | String | — | e.g., "eng" |
| `sentiment` | Number | — | Event Registry sentiment score |
| `eventUri` | String | — | Event Registry event grouping |
| `ruleFilter.version` | String | — | "v1.2" |
| `ruleFilter.score` | Int | — | Count of matched keywords |
| `ruleFilter.matched` | Array | — | `[{category, keyword, matchSource}]` |
| `ruleFilter.isCritical` | Boolean | — | True if critical keyword matched |
| `ruleFilter.filteredOutReason` | String/null | — | null if relevant |
| `nlpNormalization.method` | String | — | "spacy_lemmatization_v1" |
| `nlpNormalization.lemmatizedText` | String | — | Lemmatized text |
| `classification.isRelevant` | Boolean | — | True if supply-chain relevant |
| `classification.riskType` | String | — | ⚠ Currently hardcoded "unknown" |
| `classification.severityScore` | Number | — | ⚠ Currently hardcoded 0 |
| `classification.confidence` | Number | — | ⚠ Currently hardcoded 0.0 |
| `classification.method` | String | — | "rule_based" |
| `entities.locations[]` | Array | — | ⚠ Empty — NER output not yet stored here |
| `entities.organizations[]` | Array | — | ⚠ Empty |
| `entities.commodities[]` | Array | — | ⚠ Empty |
| `entities.industries[]` | Array | — | ⚠ Empty |
| `status.current` | String | — | "RAW" on ingestion |
| `status.history[]` | Array | — | `[{stage, timestamp, details}]` |

**22 indexes** — key ones: `urlHash` (unique), `publishedAt` (desc), `classification.isRelevant + publishedAt`, `ruleFilter.isCritical`, `entities.locations.text`, `source`, `eventUri`

---

### `users` ⚪ Designed, Not Created

```
email (unique), passwordHash, firstName, lastName, role (admin/manager/viewer),
organizationId (ref), refreshTokenHash, isActive, lastLoginAt, createdAt
```

### `organizations` ⚪ Designed, Not Created

```
name, industry, country, alertThresholds { critical: 85, high: 65, medium: 40 },
createdAt
```

### `suppliers` ⚪ Designed, Not Created

```
organizationId (ref), name, tier (1-3), category, commodities[],
location { city, state, country, coordinates: GeoJSON Point [lng, lat] },
criticality (critical/high/medium/low), isSingleSource,
performance { onTimeDeliveryRate, qualityRejectionRate, avgLeadTimeDays, totalPOs },
riskScore { current, previous, trend, components { geographic, performance, news, concentration }, calculatedAt },
embedding[] (384-dim Sentence-BERT, select: false),
annualSpendINR, certifications[], isActive (soft delete)
```

Indexes: `{ organizationId, riskScore.current: -1 }`, `{ location.coordinates: "2dsphere" }`, `{ organizationId, isActive }`

### `risk_events` ⚪ Designed, Not Created

```
title, description, riskType, riskSubType, severity, severityScore, status (active/monitoring/resolved),
location { GeoJSON }, affectedIndustries[], affectedCommodities[],
sourceArticleIds[] (ref: news_articles),
affectedSuppliers[] { supplierId, organizationId, relevanceScore, alertGenerated }
```

### `alerts` ⚪ Designed, Not Created

```
organizationId (ref), type, severity, title, message,
relatedEntities { supplierId, riskEventId, newsArticleId },
suggestedActions[], status (unread/read/resolved),
resolvedAt, resolutionNote, notificationsSent { email, inApp }
```

### `executive_reports` ⚪ Designed, Not Created

```
organizationId, weekStart, weekEnd,
summary { totalSuppliers, highRiskSuppliers, newRiskEvents, alertsGenerated, avgRiskScore, riskScoreChange },
topRisks[], narrative (auto-generated text), generatedAt, status (draft/published)
```

### Composite Risk Score Formula

```
Score (0–100) = (Geographic × 0.25) + (Performance × 0.25)
              + (News/Events × 0.35) + (Concentration × 0.15)

Geographic:   India base = 40; varies by country
Performance:  Derived from onTimeDelivery + rejection rate + lead time
News/Events:  Based on matched article count × average severity
Concentration: Single-source supplier = 80; multi-source = 30

Risk levels:  0–40 Low · 40–65 Medium · 65–85 High · 85+ Critical
```

---

## 12. API Reference

> Full documentation: `docs/api-reference.md`

### FastAPI ML Service — Active Endpoints (Port 8000)

| Method | Path | Handler | Status | Description |
|---|---|---|---|---|
| `GET` | `/` | `root()` | ✅ Working | Returns `{"status": "running"}` |
| `GET` | `/api/v1/health` | `health_check()` | ✅ Working | Model status |
| `POST` | `/predict` | `predict_text()` | ✅ Working | DistilBERT classification |
| `POST` | `/ner` | `extract_entities()` | ✅ Working | spaCy NER extraction |

**POST /predict**
```json
// Request
{ "text": "Flood warning issued for Surat GIDC industrial area" }

// Response
{
  "success": true,
  "data": {
    "relevant": 1,
    "relevant_confidence": 0.9312,
    "risk_type": "natural_disaster",
    "risk_type_confidence": 0.8841,
    "method": "distilbert"
  },
  "timestamp": "2026-08-04T10:00:00"
}
```

**POST /ner**
```json
// Request
{ "text": "Tata Motors plant in Pune halts production due to flooding" }

// Response
{
  "success": true,
  "data": [
    { "text": "Tata Motors", "type": "ORG" },
    { "text": "Pune", "type": "GPE" }
  ]
}
```

---

### FastAPI ML Service — Planned Endpoints (Not Yet Implemented)

| Method | Path | Description |
|---|---|---|
| `POST` | `/embed` | Sentence-BERT embeddings for texts |
| `POST` | `/match` | Cosine similarity: event → top-k supplier matches |
| `POST` | `/score` | Composite risk score for a supplier |
| `POST` | `/pipeline/process-article` | Full chain: classify + NER + embed |

---

### Node.js API — Planned Routes (Port 5000, Not Yet Implemented)

| Method | Path | Auth | Description |
|---|---|---|---|
| `POST` | `/api/auth/register` | None | Create user + organization |
| `POST` | `/api/auth/login` | None | Returns access token + sets cookie |
| `POST` | `/api/auth/refresh` | Cookie | Returns new access token |
| `POST` | `/api/auth/logout` | Bearer | Clears cookie + invalidates token |
| `GET` | `/api/auth/me` | Bearer | Current user + organization |
| `GET` | `/api/suppliers` | Bearer | Paginated supplier list with filters |
| `GET` | `/api/suppliers/map` | Bearer | Minimal data for map pins |
| `GET` | `/api/suppliers/:id` | Bearer | Full supplier with alerts + risk events |
| `POST` | `/api/suppliers` | Bearer | Create supplier |
| `PUT` | `/api/suppliers/:id` | Bearer | Update supplier |
| `DELETE` | `/api/suppliers/:id` | Bearer | Soft delete (sets isActive: false) |
| `GET` | `/api/suppliers/:id/alternatives` | Bearer | Up to 5 lower-risk same-category alternatives |
| `GET` | `/api/risk-events` | Bearer | Paginated risk events |
| `GET` | `/api/risk-events/my-network` | Bearer | Events affecting my suppliers only |
| `GET` | `/api/risk-events/stats` | Bearer | `{totalActive, bySeverity, byType, last7Days}` |
| `GET` | `/api/alerts` | Bearer | Paginated alerts |
| `GET` | `/api/alerts/unread-count` | Bearer | `{ count: 7 }` |
| `PATCH` | `/api/alerts/:id/read` | Bearer | Mark as read |
| `PATCH` | `/api/alerts/:id/resolve` | Bearer | Resolve with note |
| `GET` | `/api/news` | Bearer | Paginated news articles |
| `GET` | `/api/dashboard/overview` | Bearer | All KPIs in one call |
| `GET` | `/api/reports` | Bearer | Executive reports |
| `POST` | `/api/reports/generate` | Bearer | Generate this week's report |
| `POST` | `/api/internal/articles/batch` | X-Internal-Secret | n8n → queue articles |
| `POST` | `/api/internal/risk-events` | X-Internal-Secret | FastAPI → create risk event |
| `POST` | `/api/internal/suppliers/:id/risk-score` | X-Internal-Secret | FastAPI → update supplier score |

---

## 13. Data Flow

### Currently Working: News Ingestion Pipeline

```mermaid
sequenceDiagram
    participant ER as Event Registry API
    participant Ingest as news_ingestion.py
    participant Filter as relevance_filter.py
    participant NLP as normalizer.py (spaCy)
    participant DB as MongoDB news_articles

    Note over Ingest: asyncio.run(ingest_news()) — manual trigger
    Ingest->>ER: fetch_latest_news() — 10 English articles, supply chain keywords
    ER-->>Ingest: list[dict] {url, title, body, dateTime, source, lang, sentiment, eventUri}

    loop For each article
        Ingest->>Filter: is_supply_chain_relevant(title, body)
        Filter->>NLP: normalize_text(title + body)
        NLP-->>Filter: {lemmatizedText, tokens, method}
        Filter-->>Ingest: {isRelevant, matched[], score, isCritical, version}

        alt isRelevant == true
            Ingest->>DB: UpdateOne({urlHash: sha256(url)}, {$setOnInsert: doc}, upsert=true)
            Note over DB: Inserts if new, silently skips if duplicate
        end
    end
```

**Stored document shape:**
```
classification.riskType = "unknown"     ← ⚠ placeholder — ML not yet wired to ingestion
classification.severityScore = 0        ← ⚠ placeholder
entities.locations = []                 ← ⚠ NER not yet wired to ingestion
status.current = "RAW"
```

---

### Planned: Full End-to-End Pipeline

```mermaid
graph LR
    ER["Event Registry / NewsAPI"] -->|n8n cron 4h| Internal["POST /internal/articles/batch"]
    Internal -->|Bull queue| Worker["newsProcessor.worker.js"]
    Worker -->|POST| Pipeline["FastAPI /pipeline/process-article"]
    Pipeline --> Classify["classify (DistilBERT)"]
    Pipeline --> NER["NER (spaCy)"]
    Pipeline --> Embed["embed (Sentence-BERT)"]
    Classify & NER & Embed --> Worker
    Worker -->|store| NewsArticles[("news_articles")]
    Worker -->|"score > threshold?"| RiskEvent["Create risk_event"]
    RiskEvent -->|"match suppliers\ncosine similarity"| Suppliers[("suppliers")]
    Suppliers -->|"risk elevated?"| Alert["Create alert"]
    Alert -->|"Socket.io emit"| Browser["Browser toast notification"]
    Alert -->|"n8n webhook"| Email["Gmail alert email"]
```

---

## 14. External Integrations

| Service | Status | Auth | Purpose | File |
|---|---|---|---|---|
| **Event Registry** | ✅ In Use | API Key | Fetch latest supply chain news articles | `event_registry_service.py` |
| **Google BigQuery (GDELT)** | ✅ Used (training) | Service Account JSON | Historical GDELT event extraction for training data | `scripts/extract_gdelt.py` |
| **GDACS** | ⚪ Exploration | None | Real-time global disaster events | `app/api/test_gdacs_latest_dias.py` |
| **ACLED** | ⚪ Exploration | OAuth (username/password) | Armed conflict location data | `app/api/test_acled.py` |
| **OpenSky Network** | ⚪ Exploration | Bearer Token | Aircraft positions (Red Sea monitoring) | `app/api/test_opensky.py` |
| **AISStream.io** | ⚪ Planned | API Key | Real-time AIS vessel tracking (WebSocket) | `tests/test_aisstream.py` |
| **ReliefWeb** | ⚪ Exploration | App name param | Humanitarian crisis reports | `app/api/test_reliefweb.py` |
| **NewsAPI** | ⚪ Planned | API Key | n8n workflow news source (alternative to Event Registry) | n8n workflow |
| **Gmail (OAuth2)** | ⚪ Planned | n8n credential | Alert email dispatch | n8n `alert-email.json` |
| **Upstash Redis** | ⚪ Planned | URL (TLS) | Bull job queue backing | `server/src/config/redis.js` |
| **Nominatim (OSM)** | ⚪ Planned | None (free) | Reverse geocoding supplier cities to coordinates | `server/src/services/geocoding.service.js` |

### Event Registry API Details

- **URL:** `api.eventregistry.org`
- **Auth:** `EVENT_REGISTRY_API` key in `ml-service/.env`
- **Fetch params:** `lang="eng"`, `sortBy="date"`, `maxItems=10`
- **Keywords:** OR(supply chain, logistics, shipping, port, strike, flood, earthquake, sanctions)
- **Error handling:** None explicitly implemented — API errors surface as exceptions
- **Rate limits:** Not documented in project code; Event Registry free tier has limits

### AISStream.io (Planned — Maritime Module)

Architecture specified in `docs/maritime_intelligence.md`. Real-time WebSocket stream of vessel positions. Intended for monitoring shipping lanes (Red Sea, Strait of Hormuz) for disruptions affecting supply chains.

---

## 15. Environment Variables

> ⚠ The actual `.env` files contain real credentials. Never commit them. This section documents keys only.

### `server/.env`

| Variable | Required | Example / Notes |
|---|---|---|
| `PORT` | ✅ | `5000` |
| `NODE_ENV` | ✅ | `development` |
| `MONGODB_URI` | ✅ | `mongodb+srv://user:pass@cluster.mongodb.net/scrip_db` |
| `JWT_SECRET` | ✅ | 64-byte hex — `node -e "console.log(require('crypto').randomBytes(64).toString('hex'))"` |
| `JWT_ACCESS_EXPIRES` | ✅ | `15m` |
| `JWT_REFRESH_EXPIRES` | ✅ | `7d` |
| `REDIS_URL` | ✅ | `rediss://default:pass@host.upstash.io:6379` (use `rediss://` for TLS) |
| `ML_SERVICE_URL` | ✅ | `http://localhost:8000` (Docker: `http://ml:8000`) |
| `INTERNAL_SECRET` | ✅ | 32+ char random string — shared with FastAPI for internal routes |
| `CLIENT_URL` | ✅ | `http://localhost:5173` (CORS allowed origin) |
| `N8N_SECRET` | — | n8n webhook verification token |
| `NEWSAPI_KEY` | — | NewsAPI key for n8n workflow |

### `ml-service/.env`

| Variable | Required | Notes |
|---|---|---|
| `MONGODB_URI` | ✅ | Same Atlas cluster as server |
| `MONGODB_NAME` or `MONGODB_DB` | ✅ | Set to `scrip_db` ⚠ Currently set to `Cluster0` — must fix |
| `INTERNAL_SECRET` | ✅ | Same value as server/.env |
| `NODE_SERVER_URL` | ✅ | `http://localhost:5000` (Docker: `http://server:5000`) |
| `EMBEDDING_MODEL` | ✅ | `all-MiniLM-L6-v2` |
| `SPACY_MODEL` | ✅ | `en_core_web_sm` |
| `EVENT_REGISTRY_API` | ✅ | Event Registry API key |
| `AISSTREAM_API_KEY` | — | AISStream.io API key (exploration) |
| `OPENSKY_ACCESS_TOKEN` | — | OpenSky Bearer token (exploration) |
| `ACLED_USERNAME` / `ACLED_PASSWORD` | — | ACLED credentials (exploration) |
| `GOOGLE_CLOUD_PROJECT` | — | BigQuery project ID (data extraction only) |

### `client/.env`

| Variable | Required | Default |
|---|---|---|
| `VITE_API_URL` | ✅ | `http://localhost:5000/api` |
| `VITE_SOCKET_URL` | ✅ | `http://localhost:5000` |
| `VITE_APP_NAME` | — | `SCRIP` |

> ⚠ **Critical inconsistency:** `ml-service/.env` has `MONGODB_NAME=Cluster0` but Node.js seed scripts target `scrip_db`. Reconcile by setting `MONGODB_NAME=scrip_db` in `ml-service/.env`.

---

## 16. Local Development Setup

### Prerequisites

| Tool | Version | Check |
|---|---|---|
| Node.js | ≥ 20.x | `node --version` |
| npm | ≥ 10.x | `npm --version` |
| Python | 3.11 or 3.12 | `python --version` |
| Git | Any | `git --version` |
| Docker | Any (Phase 4+) | `docker --version` |

### Step 1 — Clone and Configure Environment Files

```bash
git clone <repo-url>
cd supply_chain_risk_intelligence

# Copy env templates
copy client\.env.example client\.env
copy server\.env.example server\.env
# ml-service/.env already exists with real values — do not overwrite
```

**Fill in `server/.env` before continuing:**
```bash
# Generate JWT_SECRET:
node -e "console.log(require('crypto').randomBytes(64).toString('hex'))"

# Set MONGODB_URI from MongoDB Atlas (see Step 2)
# Set REDIS_URL from Upstash (see Step 3)
# Set INTERNAL_SECRET to any 32+ char random string
```

### Step 2 — MongoDB Atlas Setup (One-Time)

1. Go to [cloud.mongodb.com](https://cloud.mongodb.com)
2. Create a free **M0 cluster**
3. Create database user: `scrip_user` + password
4. Network Access: add `0.0.0.0/0` (allow all, for dev)
5. Connect → Connect your application → copy connection string
6. Replace `<password>` and paste into both `server/.env` and `ml-service/.env` as `MONGODB_URI`
7. **Fix:** set `MONGODB_NAME=scrip_db` in `ml-service/.env`

### Step 3 — Upstash Redis Setup (One-Time, for Bull queue)

1. Go to [console.upstash.com](https://console.upstash.com)
2. Create free Redis database
3. Copy the Redis URL (`rediss://...`) → paste into `server/.env` as `REDIS_URL`

### Step 4 — Python ML Service Setup

```powershell
# From project root (Windows)
venv\Scripts\activate

# Install dependencies
pip install -r ml-service\requirements.txt

# Download spaCy model (required once)
python -m spacy download en_core_web_sm

# One-time database setup (creates news_articles collection + 22 indexes)
cd ml-service
python app/database_setup.py
# Expected: "🎉 Database Setup Complete"
```

### Step 5 — Node.js Backend Setup

```powershell
cd server
npm install
# Note: npm run dev will fail until server/src/app.js + server/src/server.js are created
```

### Step 6 — React Frontend Setup

```powershell
cd client
npm install
# Note: npm run dev will fail until src/lib/queryClient.js + src/routes/AppRoutes.jsx are created
```

---

## 17. Running the Project

### What Can Run Right Now

**Terminal 1 — FastAPI ML Service (only fully working service)**
```powershell
cd ml-service
venv\Scripts\activate          # Windows
# source venv/bin/activate     # Mac/Linux
uvicorn app.main:app --reload --port 8000
```
Expected output: `MongoDB Connected` then `Application startup complete.`  
Verify: `curl http://localhost:8000/` → `{"status":"running"}`  
Swagger docs: `http://localhost:8000/docs`

**Test DistilBERT classification:**
```powershell
curl -X POST http://localhost:8000/predict `
  -H "Content-Type: application/json" `
  -d "{\"text\": \"Flood warning for Surat industrial area affects textile suppliers\"}"
```

**Trigger news ingestion manually:**
```python
# From ml-service/ directory with venv active
import asyncio
from app.pipelines.news_ingestion import ingest_news
asyncio.run(ingest_news())
```

---

### What Requires Additional Code Before Running

**Node.js backend:**
```powershell
# ❌ Will fail — src/server.js does not exist yet
cd server
npm run dev
```

**React frontend:**
```powershell
# ❌ Will fail — imports from empty directories
cd client
npm run dev
```

---

### Multi-Service Reference (Once Backend + Frontend Are Built)

| Terminal | Command | URL |
|---|---|---|
| 1 — ML Service | `cd ml-service && uvicorn app.main:app --reload --port 8000` | http://localhost:8000 |
| 2 — Backend | `cd server && npm run dev` | http://localhost:5000 |
| 3 — Frontend | `cd client && npm run dev` | http://localhost:5173 |
| 4 — n8n (optional) | `docker run -p 5678:5678 n8nio/n8n` | http://localhost:5678 |

---

### Seed the Database (Requires Node.js Backend)

```powershell
# Run after Node.js backend is built and running
node datasets\seed\seed_suppliers.js    # 50 synthetic Indian suppliers
node datasets\seed\seed_news.js         # Sample news articles
node datasets\seed\seed_risk_events.js  # 5 sample risk events
```

**Reset all data (development only):**
```powershell
node scripts\reset_db.js   # ⚠ Drops all collections then re-seeds
```

---

## 18. Testing

### Python Tests (11 passing)

```powershell
cd ml-service
venv\Scripts\python.exe -m pytest tests/ -v
```

| File | Tests | What is tested |
|---|---|---|
| `tests/test_normalizer.py` | 4 | Lemmatization: "routes"→"route", "delays"→"delay", "imports"→"import", original text preserved |
| `tests/test_relevance_filter.py` | 4 | Keyword matching: plural forms match, false negatives ("important" ≠ "port"), isCritical flag, RULE_FILTER_VERSION attached |
| `tests/test_news_ingestion.py` | 3 (async, mocked) | Irrelevant articles filtered; store_irrelevant=True stores all; empty API response handled gracefully |

**Running individual test files:**
```powershell
venv\Scripts\python.exe -m pytest tests/test_normalizer.py -v
venv\Scripts\python.exe -m pytest tests/test_news_ingestion.py -v
```

**Key testing patterns:**
- Every test file has `sys.path.insert(0, str(Path(__file__).resolve().parents[1]))` at the top to make `app` importable from any working directory
- `test_news_ingestion.py` uses `patch.object(news_ingestion_mod, ...)` — import the module at file top first, then patch its attributes
- All external dependencies (Event Registry, MongoDB) are mocked with `AsyncMock` + `MagicMock`

### CI Pipeline (GitHub Actions)

**File:** `.github/workflows/ci.yml`  
Triggers on push to `main`/`develop` and PRs to `main`. Three parallel jobs:

| Job | What it checks |
|---|---|
| **server** | `npm ci` + `node --check src/app.js src/server.js` (syntax check — will fail until files exist) |
| **ml-service** | `pip install` + `pytest tests/test_classifier.py tests/test_ner.py tests/test_scorer.py` (⚠ these test files don't exist yet — CI will fail) |
| **client** | `npm ci` + `npm run build` with VITE env vars set |

> ⚠ **CI is currently broken** for all three jobs: server files missing, ML test files missing, React build may fail due to missing imports.

### Node.js Tests

Not yet configured. No test runner or test files exist. Recommended: add `jest` or `vitest` when building the backend.

### Manual Smoke Tests

```powershell
# FastAPI endpoints
python scripts\test_nlp_pipeline.py

# Node.js API (requires backend running)
bash scripts\test_api.sh
```

### Test the DistilBERT Guard

```powershell
# Tests the keyword guard for natural_disaster false positives
cd ml-service
venv\Scripts\python.exe scripts\test_guard.py
```

---

## 19. Data Pipeline Scripts

All scripts are in `ml-service/scripts/`. Run from `ml-service/` with venv active.

### Training Data Build Pipeline (Run in Order)

```
1. extract_gdelt.py          → datasets/raw/gdelt_12_months.csv
2. clean_events.py           → datasets/processed/gdelt_training_ready.csv  [from app/preprocessing/]
3. [run news_ingestion.py]   → MongoDB news_articles populated
4. export_articles.py        → local JSON export for labeling
5. label_cli.py              → datasets/processed/labeling_batch1.json  (manual, 90 rows)
6. check_language_quality.py → datasets/processed/non_english_ids.json
7. check_db_duplicates.py    → datasets/processed/db_duplicate_ids.json
8. pseudo_label.py           → datasets/processed/training_data_pseudo4.json  (~1,728 rows)
9. translate_classify.py     → datasets/processed/translated_labeled.json
10. build_final_dataset.py   → datasets/processed/final_dataset.json  (1,818 rows)
11. split_dataset.py         → train_data.json / val_data.json / test_data.json
```

### Individual Script Reference

| Script | Purpose | Output |
|---|---|---|
| `extract_gdelt.py` | Queries BigQuery GDELT for 12 months of supply-chain CAMEO event codes, month-by-month with retry logic | `datasets/raw/gdelt_12_months.csv` |
| `app/preprocessing/clean_events.py` | Dedup by URL, CAMEO→risk_type mapping, bad domain filter, stratified sample 2000/category | `gdelt_clean.csv`, `gdelt_training_ready.csv` |
| `audit_duplicates.py` | Finds articles with duplicate content in MongoDB | Console report |
| `check_db_count.py` | Counts documents in news_articles | Console |
| `check_db_duplicates.py` | Finds duplicate ObjectIds, saves exclusion list | `db_duplicate_ids.json` |
| `check_language_quality.py` | Detects non-English articles by language field | `non_english_ids.json` |
| `deduplicate_dataset.py` | Deduplicates JSON training data by article_id | Cleaned JSON |
| `export_articles.py` | Exports articles from MongoDB to local JSON for labeling | JSON file |
| `label_cli.py` | Interactive CLI for manually labeling articles | `labeling_batch1.json` |
| `language_policy.py` | Classifies non-English IDs into `exclude` vs `translate` buckets | Used by `pseudo_label.py` |
| `pseudo_label.py` | Auto-labels articles from MongoDB using regex patterns; caps 500 positives/category + 1000 negatives; respects manual label + duplicate + language exclusions | `training_data_pseudo4.json` |
| `translate_classify.py` | Translates non-English articles, assigns labels | `translated_labeled.json` |
| `backfill_labor.py` | Backfills missing labor_strike labels | Updates labeling files |
| `build_final_dataset.py` | Merges manual + LLM-verified + translated labels, deduplicates by article_id (manual wins ties), caps negatives at 1,000 | `final_dataset.json` (1,818 rows) |
| `split_dataset.py` | Stratified 70/15/15 split | `train_data.json`, `val_data.json`, `test_data.json` |
| `process_gdelt_historical.py` | Processes older GDELT historical data | — |
| `test_guard.py` | Tests the DistilBERT natural_disaster false positive guard | Console |
| `generate_suppliers.py` (root/scripts/) | Generates synthetic Indian supplier JSON | `synthetic_suppliers.json` |

### GDELT CAMEO Code → Risk Type Mapping

```python
CAMEO_MAPPING = {
    "080": "natural_disaster", "073": "natural_disaster",
    "14": "geopolitical",  "145": "geopolitical",  "18": "geopolitical",
    "1431": "labor_strike", "1432": "labor_strike",
    "172": "port_congestion",
    "173": "transport_delay", "174": "transport_delay", "175": "transport_delay"
}
```

---

## 20. Docker & Deployment

### Docker Services

| Dockerfile | Base Image | Exposes | Notes |
|---|---|---|---|
| `docker/Dockerfile.client` | `node:20-alpine` → `nginx:1.25-alpine` | 80 | 2-stage: Vite build then nginx serve |
| `docker/Dockerfile.server` | `node:20-alpine` | 5000 | `npm ci --only=production` |
| `docker/Dockerfile.ml` | `python:3.11-slim` | 8000 | Downloads `en_core_web_sm` at build time; 2 uvicorn workers |

### nginx Configuration

- Serves React SPA at `/` with `try_files → /index.html` (SPA routing)
- Proxies `/api` → `http://server:5000` with WebSocket upgrade headers
- Proxies `/socket.io` → `http://server:5000` for real-time alerts
- 1-year cache on static assets (js, css, images)

### Running with Docker Compose

**Development (hot reload):**
```powershell
docker-compose -f docker-compose.yml -f docker-compose.dev.yml up
```

**Production:**
```powershell
# Create root .env with MONGODB_URI, JWT_SECRET, REDIS_URL, INTERNAL_SECRET
docker-compose up --build
```

> ⚠ Docker deployment has not been tested end-to-end. The Node.js backend and React frontend must be completed before Docker can be validated.

### Inter-Container Communication

In Docker Compose, services communicate by **service name**, not `localhost`:

| Connection | URL |
|---|---|
| Node.js → FastAPI | `http://ml:8000` (set `ML_SERVICE_URL=http://ml:8000`) |
| FastAPI → Node.js | `http://server:5000` (set `NODE_SERVER_URL=http://server:5000`) |
| nginx → Node.js | `http://server:5000` (in nginx.conf) |
| n8n → Node.js | `http://server:5000` |

### Planned Production Deployment

- **React:** Vercel (static build)
- **Node.js + FastAPI:** Railway or Render
- **MongoDB:** Existing Atlas cluster
- **Redis:** Existing Upstash instance
- **n8n:** Self-hosted on Railway or n8n.cloud

---

## 21. Known Issues & Technical Debt

### Blocking Issues (Must Fix Before Continuing)

| Issue | File | Fix Required |
|---|---|---|
| `app/api/routers/news.py` imports `app.crud.news_crud` which does not exist | `ml-service/app/api/routers/news.py` | Create `app/crud/news_crud.py` wrapping `news_service.get_articles_for_event()` |
| `main.py` has duplicate lifespan + app definitions | `ml-service/app/main.py` | Delete the second block (lines ~35 onward duplicate) |
| `MONGODB_NAME=Cluster0` but seed scripts use `scrip_db` | `ml-service/.env` | Change to `MONGODB_NAME=scrip_db` |
| `client/src/lib/queryClient.js` missing | `client/src/` | Create it: `new QueryClient({ defaultOptions: { queries: { staleTime: 1000 * 60 } } })` |
| `client/src/routes/AppRoutes.jsx` missing | `client/src/` | Create it: React Router Routes config |
| `server/src/app.js` + `server/src/server.js` missing | `server/src/` | Create these to unblock entire Node.js backend |
| CI job runs `tests/test_classifier.py` etc. which don't exist | `.github/workflows/ci.yml` | Either create these test files or update ci.yml paths |

### Hardcoded Placeholders in Ingested Documents

```python
# ml-service/app/pipelines/news_ingestion.py
"classification": {
    "riskType": "unknown",      # ← must be replaced with predictor.predict() output
    "severityScore": 0,         # ← must be replaced with ML scorer output
    "confidence": 0.0,          # ← must be replaced with model confidence
},
"entities": {
    "locations": [],            # ← must be populated by POST /ner
    "organizations": [],        # ← must be populated by POST /ner
}
```

### Not Called / Dead Code

| Item | Issue |
|---|---|
| `app/models/__init__.py → load_all_models()` | Not called in current `main.py` — sentence-transformer never loaded |
| `app/api/health.py` | Router is mounted but duplicated (two `app.include_router(health_router)` calls) |
| `app/models/__init__.py` | `get_model_status()` references models that are never loaded (always returns False) |
| `ml-service/app/routers/ner.py` | Duplicate of NER logic already in `models.py`; likely unused |

### Exploration Scripts with Missing Imports

These scripts in `app/api/` are missing `import os` and will fail if run directly:
- `test_acled.py`, `test_opensky.py`, `test_reliefweb.py`

### Seed Scripts Cannot Run Yet

`datasets/seed/seed_suppliers.js`, `seed_news.js`, `seed_risk_events.js` all `require()` Mongoose models from `server/src/models/` which do not exist on disk.

### Performance / Architecture Notes

- `POST /predict` loads the tokenizer on every call (no caching beyond module-level singleton)
- `POST /ner` loads `spacy.load("en_core_web_sm")` at module-level in `routers/models.py` — this is fine but duplicates the lazy-load pattern in `normalizer.py`
- No request timeout configured for Event Registry API calls — a slow response will block indefinitely
- `$setOnInsert` on `urlHash` means re-ingesting an article never updates it — if an article is misclassified, it cannot be corrected by re-running ingestion

---

## 22. Coding Conventions

### Python (ml-service)

- **Imports:** Always lazy-import heavy packages (`spacy`, `eventregistry`, `transformers`) inside functions — not at module level. This allows test environments to import modules without optional packages installed.
- **spaCy caching:** Cache the loaded model on the function object: `if not hasattr(fn, '_nlp'): fn._nlp = spacy.load(...)`. Do not call `spacy.load()` more than once.
- **Async DB:** All MongoDB operations in FastAPI must use `await` with Motor. Never use pymongo synchronously in async contexts (exception: `database_setup.py` which is a sync script).
- **Error handling:** Raise descriptive errors with actionable messages. Example: `raise ImportError("Install with: pip install eventregistry")`
- **Rule filter versioning:** Bump `RULE_FILTER_VERSION` in `relevance_filter.py` whenever keyword logic changes. Existing documents retain their version string for audit.
- **Test files:** Every test file must begin with: `sys.path.insert(0, str(Path(__file__).resolve().parents[1]))`. Use `patch.object(module, 'attr')` not `patch('module.attr')` string form.
- **Virtual environment:** Always use `venv\Scripts\python.exe` on Windows. Never use global Python for ml-service.

### Node.js (server)

- **Architecture:** Controller → Service → Model. Controllers must not contain business logic. Max 15 lines per controller function.
- **Async handlers:** Wrap all async route callbacks in `asyncHandler(fn)` — never use try/catch in controllers.
- **Response format:** Always use `apiResponse.success(res, data)` and `apiResponse.error(res, message, code)` — never `res.json()` directly.
- **Validation:** All request bodies validated with Joi schemas in `src/validators/` before reaching controllers.
- **Multi-tenancy:** Every query that reads user data must filter by `organizationId: req.user.organizationId`.
- **Soft deletes:** Suppliers use `isActive: false` — never hard-delete supplier records.

### React (client)

- **Data fetching:** Use `useQuery` / `useMutation` from TanStack Query in hooks. Never call services directly from components.
- **State:** Access token goes in Zustand (memory only, never localStorage/sessionStorage). Server data goes in TanStack Query cache.
- **API calls:** Always use the configured `api` Axios instance from `services/api.js`. Never call `fetch()` or create a new Axios instance.
- **Components:** No direct API calls inside components. Components receive data via props or hooks.

### Git

- Branch naming: `feature/`, `fix/`, `chore/`
- Never commit `.env` files
- Always bump `RULE_FILTER_VERSION` when modifying keyword logic
- Update `PROJECT_KNOWLEDGE_BASE.md` after any significant architectural change

---

## 23. Future Improvements

### Near-Term (Phase 2–3 backlog)

| Item | Priority | Description |
|---|---|---|
| Wire DistilBERT to ingestion pipeline | P0 | Replace hardcoded `"unknown"` riskType in `news_ingestion.py` with actual `predictor.predict()` call |
| Wire NER to ingestion pipeline | P0 | Populate `entities.locations[]` and `entities.organizations[]` in stored documents |
| Implement `POST /embed` endpoint | P0 | Sentence-BERT embeddings for supplier-event matching |
| Implement `POST /match` endpoint | P0 | Cosine similarity matching between risk event embeddings and supplier embeddings |
| Implement `POST /score` endpoint | P0 | Composite risk score using the 4-component formula |
| Fix `main.py` duplicate code blocks | P0 | Clean up commented-out code and duplicate definitions |
| Fix `MONGODB_NAME=Cluster0` | P0 | Change to `scrip_db` in `ml-service/.env` |
| Create Node.js app.js + server.js | P0 | Unblocks entire backend build |
| Scheduled news ingestion | P1 | Add APScheduler or FastAPI `BackgroundTasks` to call `ingest_news()` every 4 hours |
| Supplier matching on risk event | P1 | When a risk event is created, match it against supplier embeddings and update affected suppliers |
| Severity scoring | P1 | Train/rule-based severity score (1–5) per article — blocked in v1 due to insufficient labeled data |

### Medium-Term

| Item | Description |
|---|---|
| Confidence calibration | Model outputs calibrated probabilities; temperature scaling or Platt scaling |
| Active learning | Flag low-confidence predictions for human review; re-train with corrections |
| Incremental retraining | Pipeline to periodically fine-tune with new labeled data |
| Alternative supplier matching | When a supplier enters high-risk zone, automatically suggest alternatives in same category/city |
| Executive report narrative | Auto-generated plain-English weekly summary using rule-based templating |
| CSV supplier import | Bulk upload of supplier data via CSV file |
| Risk history tracking | Store risk score time series per supplier for trend analysis |

### Long-Term / Post-MVP

| Item | Description |
|---|---|
| AIS maritime tracking | Real-time vessel monitoring for Red Sea / Strait of Hormuz disruptions (spec in `docs/maritime_intelligence.md`) |
| GDACS disaster integration | Real-time disaster event ingestion |
| ACLED geopolitical events | Armed conflict data integration |
| Multi-language support | Detect, translate, and classify non-English supply chain news |
| Tier-2/Tier-3 supplier mapping | Extend risk propagation to indirect suppliers |
| Demand forecasting | Time-series models (Prophet/ARIMA) for supply planning |
| Admin panel | User management, organization settings, audit logs |
| Rate limiting | Per-IP and per-org request throttling (deferred from MVP) |

---

## 24. Contribution Guidelines

### Before Making Any Change

1. Read `PROJECT_KNOWLEDGE_BASE.md` in full — it has a detailed change impact matrix and "where do I make this change?" navigation guide
2. Identify which component is being changed and trace what depends on it
3. Verify similar functionality does not already exist elsewhere in the codebase
4. Run existing tests before and after: `cd ml-service && venv\Scripts\python.exe -m pytest tests/ -v`

### Adding a New Feature — Decision Tree

```
Does it involve new MongoDB fields?
  YES → Update database_setup.py validator AND news_ingestion.py document dict

Does it involve Python NLP/ML processing?
  YES → Add in ml-service/app/services/ or ml-service/app/pipelines/
         Wire into news_ingestion.py or create a new pipeline
         Add tests in ml-service/tests/

Does it need a new FastAPI endpoint?
  YES → Create router in ml-service/app/api/
         Mount it in main.py with app.include_router(...)
         Create Pydantic schemas in ml-service/app/schemas/

Does it need a Node.js API endpoint?
  PREREQUISITE: Create server/src/app.js + server/src/server.js first
  Then: Model → Validator → Service → Controller → Route → mount in routes/index.js

Does it need a UI component?
  PREREQUISITE: Create client/src/lib/queryClient.js + client/src/routes/AppRoutes.jsx first
  Then: Service → Hook → Component → Page → Route in AppRoutes.jsx
```

### Change Impact Matrix

| If you change... | Check these files too |
|---|---|
| `relevance_filter.py` keywords | `test_relevance_filter.py` — existing tests may fail if keywords removed |
| `relevance_filter.py` output shape | `news_ingestion.py` — reads `relevance["version"]`, `relevance["score"]` etc. |
| `normalizer.py` output shape | `relevance_filter.py` — reads `normalized["lemmatizedText"]` |
| `news_ingestion.py` document fields | `database_setup.py` — update JSON schema validator |
| `database.py` collection names | All files that import `from app.database import news_articles` |
| `RULE_FILTER_VERSION` | Bump to next version string (e.g., "v1.3") |
| `predictor.py` output shape | Any caller of `predictor.predict()` — currently `routers/models.py` |

### After Making a Change

1. Run all tests: `venv\Scripts\python.exe -m pytest tests/ -v` — all 11 must pass
2. If you changed keyword logic: bump `RULE_FILTER_VERSION`
3. Update `PROJECT_KNOWLEDGE_BASE.md` — use the change log template in that file
4. Update this README if architecture or status changed

---

## Quick Reference

### Key Commands

```powershell
# Start ML service
cd ml-service && uvicorn app.main:app --reload --port 8000

# Run all tests
cd ml-service && venv\Scripts\python.exe -m pytest tests/ -v

# One-time DB setup
cd ml-service && python app/database_setup.py

# Trigger news ingestion (manual)
cd ml-service && python -c "import asyncio; from app.pipelines.news_ingestion import ingest_news; asyncio.run(ingest_news())"

# Generate synthetic suppliers
python scripts/generate_suppliers.py --count 500 --output datasets/raw/synthetic_suppliers.json
```

### Key Files to Read First

| File | Why |
|---|---|
| `PROJECT_KNOWLEDGE_BASE.md` | Comprehensive dev reference — read before any coding session |
| `SCRIP_Technical_Foundation.md` | Complete intended architecture for all services |
| `ml-service/app/main.py` | FastAPI entry point — understand what's mounted |
| `ml-service/app/inference/predictor.py` | DistilBERT inference logic |
| `ml-service/app/pipelines/news_ingestion.py` | The only working end-to-end pipeline |
| `docs/api-reference.md` | All planned API endpoints with request/response shapes |
| `docs/database-schema.md` | All collection schemas and index definitions |
| `ml-service/models/REGISTRY_DOC.md` | Model performance metrics and known limitations |

### Where Things Live

| Task | File/Directory |
|---|---|
| Add news keyword | `ml-service/app/pipelines/relevance_filter.py → SUPPLY_CHAIN_KEYWORDS` |
| Add MongoDB field | `database_setup.py` validator + `news_ingestion.py` document dict |
| Add FastAPI endpoint | `ml-service/app/api/` + mount in `main.py` |
| Change DistilBERT model path | `ml-service/app/inference/predictor.py → MODEL_DIR` |
| Change spaCy model | `ml-service/.env → SPACY_MODEL` |
| Change Event Registry keywords | `ml-service/app/services/event_registry_service.py → keywords` |
| Generate training data | `ml-service/scripts/pseudo_label.py` + `build_final_dataset.py` |
| DB connection (Python) | `ml-service/app/database.py` |
| DB connection (Node.js) | `server/src/config/db.js` |

---

*This README was generated from codebase analysis in August 2026. Update it as the project evolves — especially Sections 2, 6, and 7 after each development phase.*
