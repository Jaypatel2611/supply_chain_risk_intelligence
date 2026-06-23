# SCRIP — Technical Foundation & Implementation Blueprint
## Supply Chain Risk Intelligence Platform
### Start Coding Immediately — Zero Architecture Decisions Remaining

---
---

# PART 1: MVP ARCHITECTURE

---

## Services Overview

The MVP runs exactly 4 services. Each service has one clear responsibility. They communicate only where necessary.

```
┌─────────────────────────────────────────────────────────────┐
│                        BROWSER                              │
│                    React (Vite, JS)                         │
│                    Port 5173 (dev)                          │
└──────────────────────────┬──────────────────────────────────┘
                           │ HTTP REST + WebSocket
                           │
┌──────────────────────────▼──────────────────────────────────┐
│                   NODE.JS / EXPRESS                         │
│                   Application Server                        │
│                      Port 5000                              │
│                                                             │
│  Owns: Auth, Supplier CRUD, Alerts, Dashboard APIs,        │
│        WebSocket (Socket.io), Job queuing (Bull)           │
└─────────────┬──────────────────────┬────────────────────────┘
              │ HTTP (internal)      │ Mongoose
              │                      │
┌─────────────▼──────────┐  ┌───────▼──────────────────────┐
│   PYTHON / FASTAPI     │  │         MONGODB               │
│   ML Service           │  │         Port 27017            │
│   Port 8000            │  │                               │
│                        │  │  Collections:                 │
│  Owns: NLP pipeline,   │  │  users, organizations,        │
│  Risk classification,  │  │  suppliers, news_articles,    │
│  NER extraction,       │  │  risk_events, alerts,         │
│  Embedding generation, │  │  executive_reports            │
│  Risk scoring          │  └───────────────────────────────┘
└────────────────────────┘
              ▲
              │ HTTP (scheduled calls)
              │
┌─────────────┴──────────────────────────────────────────────┐
│                       n8n                                   │
│                   Port 5678                                 │
│                                                             │
│  Owns: News fetching schedule, Alert email dispatch,       │
│        Webhook triggers to Node.js                         │
└─────────────────────────────────────────────────────────────┘
```

---

## Service Responsibilities

### Service 1: React Frontend (client/)
- Renders all UI pages
- Calls Node.js REST API only (never calls FastAPI directly)
- Receives real-time alerts via Socket.io from Node.js
- Stores access token in memory (Zustand), refresh token in httpOnly cookie

### Service 2: Node.js Backend (server/)
- All business logic and REST API
- JWT authentication (register, login, refresh)
- Supplier CRUD with geocoding
- Orchestrates ML pipeline: receives news → sends to FastAPI → stores results
- Creates alerts, emits Socket.io events
- Owns Bull queue for async ML processing
- Calls FastAPI as an internal service via HTTP

### Service 3: Python FastAPI (ml-service/)
- NLP: classify articles (rule-based + optional fine-tuned model)
- NER: extract locations, organizations from article text
- Sentence-BERT: generate embeddings, match suppliers to risk events
- Risk score calculation
- Returns structured JSON — never reads/writes to MongoDB directly (Node.js does)
- Exception: has its own MongoDB connection for storing model artifacts and reading supplier embeddings

### Service 4: MongoDB
- Single database: `scrip_db`
- Accessed directly by Node.js (Mongoose)
- Accessed directly by FastAPI (PyMongo) for supplier embeddings only

---

## What Is NOT in MVP

The following are explicitly excluded. Do not build them. Do not create empty placeholder files for them.

```
❌ Demand forecasting (Prophet)
❌ RAG / LangChain / Executive Q&A chatbot
❌ React Flow network graph (use simple map instead)
❌ YOLOv8 Warehouse CV module
❌ Purchase Order management
❌ Route intelligence
❌ PDF report generation
❌ Slack integration
❌ SMS notifications
❌ Satellite imagery
❌ Tier-2/Tier-3 supplier mapping
❌ Multi-language support
❌ Admin panel
❌ Audit logs
❌ Rate limiting (add in Week 5)
❌ Full Docker deployment (local dev only until Week 4)
```

---
---

# PART 2: REPOSITORY STRUCTURE

---

```
scrip/
├── client/                          # React + Vite frontend
├── server/                          # Node.js + Express backend
├── ml-service/                      # Python + FastAPI ML service
├── n8n/                             # n8n workflow definitions (exported JSON)
├── docker/                          # Dockerfiles for each service
├── docs/                            # Architecture diagrams, API docs
├── datasets/                        # Training data, seed data scripts
├── scripts/                         # Dev utility scripts
├── .github/                         # GitHub Actions CI (optional)
├── .gitignore                       # Root gitignore
├── docker-compose.yml               # Orchestrates all services
├── docker-compose.dev.yml           # Dev overrides (hot reload)
└── README.md                        # Project setup guide
```

---

## Folder Explanations

### `client/`
Complete React application. Contains everything the browser runs. Built with Vite. Has its own `package.json`, `.env`, `node_modules`.

### `server/`
Complete Node.js Express application. The brain of the platform. Has its own `package.json`, `.env`, `node_modules`. Runs on port 5000.

### `ml-service/`
Complete Python FastAPI application. Handles all NLP and ML. Has its own `requirements.txt`, `.env`. Runs on port 8000. Has a `venv/` or uses pip.

### `n8n/`
Exported n8n workflow JSON files. These are version-controlled so the team can import workflows without rebuilding them manually.

```
n8n/
├── workflows/
│   ├── news-ingestion.json          # Cron: fetch news → POST to Node.js
│   ├── alert-email.json             # Webhook: alert created → send email
│   └── weekly-report.json           # Cron Monday 8AM → generate report
└── README.md                        # How to import these workflows
```

### `docker/`
One Dockerfile per service. Kept separate from the service directories to keep service code clean.

```
docker/
├── Dockerfile.client
├── Dockerfile.server
├── Dockerfile.ml
└── nginx.conf                       # For serving React in production
```

### `docs/`
Non-code documentation.

```
docs/
├── architecture.png                 # System diagram (draw.io export)
├── api-reference.md                 # All API endpoints documented
├── database-schema.md               # MongoDB collection schemas
├── setup-guide.md                   # How to run the project locally
└── demo-script.md                   # Step-by-step demo flow for evaluators
```

### `datasets/`
Data files and seed scripts.

```
datasets/
├── seed/
│   ├── seed_suppliers.js            # Node script: insert 50 synthetic suppliers
│   ├── seed_news.js                 # Node script: insert sample news articles
│   └── seed_risk_events.js          # Node script: insert sample risk events
├── raw/
│   ├── synthetic_suppliers.json     # 500 synthetic Indian suppliers
│   ├── gdelt_sample.csv             # Sample GDELT events for testing
│   └── india_facilities.csv         # Open Supply Hub India data
└── processed/
    └── supplier_embeddings.pkl      # Pre-generated Sentence-BERT embeddings
```

### `scripts/`
Developer utility scripts.

```
scripts/
├── generate_suppliers.py            # Synthetic supplier generation script
├── generate_pos.py                  # Synthetic PO generation script
├── test_nlp_pipeline.py             # Quick test: send article → get classification
├── test_api.sh                      # curl commands for every endpoint
└── reset_db.js                      # Drop all collections and reseed
```

---
---

# PART 3: FRONTEND STRUCTURE

---

```
client/
├── public/
│   ├── favicon.ico
│   └── logo.svg
├── src/
│   ├── pages/                       # Route-level page components
│   ├── components/                  # Reusable UI components
│   ├── services/                    # API call functions
│   ├── hooks/                       # Custom React hooks
│   ├── store/                       # Zustand state stores
│   ├── routes/                      # React Router configuration
│   ├── utils/                       # Pure utility functions
│   ├── assets/                      # Static images, icons
│   ├── lib/                         # Third-party library configuration
│   ├── App.jsx                      # Root component
│   ├── main.jsx                     # Entry point
│   └── index.css                    # Global styles
├── .env                             # Environment variables
├── .env.example                     # Template (committed to git)
├── index.html                       # Vite HTML entry
├── vite.config.js                   # Vite configuration
├── tailwind.config.js               # Tailwind configuration
├── postcss.config.js                # PostCSS configuration
└── package.json
```

---

## src/pages/

**Purpose:** One file per route. Pages compose components. Pages call hooks. Pages do NOT contain business logic.

```
src/pages/
├── auth/
│   ├── LoginPage.jsx                # Login form, redirect if authenticated
│   └── RegisterPage.jsx             # Registration form + org creation
├── dashboard/
│   └── DashboardPage.jsx            # KPI cards, charts, top risks panel
├── suppliers/
│   ├── SuppliersPage.jsx            # Supplier list (table + map toggle)
│   └── SupplierDetailPage.jsx       # Single supplier: tabs for info/risk/alerts
├── risk/
│   └── RiskFeedPage.jsx             # All risk events with filters
├── news/
│   └── NewsPage.jsx                 # Processed news article grid
├── alerts/
│   └── AlertCenterPage.jsx          # Alert list, mark read, resolve
├── reports/
│   └── ReportsPage.jsx              # Executive summary cards
└── NotFoundPage.jsx                 # 404 page
```

---

## src/components/

**Purpose:** Reusable UI building blocks. Components receive props. No direct API calls inside components (use hooks instead). Organized by feature.

```
src/components/
├── layout/
│   ├── AppLayout.jsx                # Sidebar + TopBar wrapper for protected pages
│   ├── Sidebar.jsx                  # Navigation links
│   ├── TopBar.jsx                   # Alert bell, user avatar, org name
│   └── AuthLayout.jsx               # Centered card layout for login/register
│
├── dashboard/
│   ├── KPICard.jsx                  # Single metric card (title, value, color, trend)
│   ├── RiskScoreTrendChart.jsx      # Line chart: avg risk score last 30 days
│   ├── SupplierRiskDonut.jsx        # Pie chart: suppliers by risk level
│   ├── RiskByTypeChart.jsx          # Bar chart: events by category
│   └── TopRisksPanel.jsx            # List of top 5 active risk events
│
├── suppliers/
│   ├── SupplierTable.jsx            # Sortable, filterable supplier table
│   ├── SupplierMapView.jsx          # Leaflet map with supplier pins
│   ├── SupplierCard.jsx             # Small card: name, city, risk badge
│   ├── RiskScoreGauge.jsx           # Radial gauge showing 0-100 score
│   ├── RiskComponentBars.jsx        # 4 horizontal bars: geo/perf/news/concentration
│   ├── AddSupplierDrawer.jsx        # Slide-in panel with supplier form
│   └── SupplierFilters.jsx          # Filter bar: tier, risk level, category
│
├── risk/
│   ├── RiskEventCard.jsx            # Event: severity badge, title, location, industries
│   ├── RiskEventFilters.jsx         # Filter: severity, type, country, date
│   └── RiskEventDrawer.jsx          # Detail panel: full event + affected suppliers
│
├── alerts/
│   ├── AlertCard.jsx                # Alert: severity, message, actions, timestamp
│   ├── AlertToast.jsx               # Toast notification (Socket.io triggered)
│   └── AlertFilters.jsx             # Filter: status, severity, date range
│
├── news/
│   ├── NewsCard.jsx                 # Article: title, source, risk badge, entities
│   └── NewsFilters.jsx              # Filter: risk type, country, date
│
├── common/
│   ├── PageHeader.jsx               # Title + optional action button
│   ├── LoadingSpinner.jsx           # Centered spinner
│   ├── EmptyState.jsx               # Empty message + optional CTA
│   ├── ErrorState.jsx               # Error message + retry button
│   ├── ConfirmModal.jsx             # Reusable confirmation dialog
│   ├── SeverityBadge.jsx            # Colored badge: critical/high/medium/low
│   ├── RiskLevelChip.jsx            # Small colored chip for risk level
│   └── DataTable.jsx                # Generic sortable table with pagination
└── forms/
    ├── SupplierForm.jsx             # All supplier fields + validation
    └── FormField.jsx                # Label + Input + Error wrapper
```

---

## src/services/

**Purpose:** All Axios HTTP calls. One file per resource. Functions return data or throw errors. No UI logic here. These are called from hooks.

```
src/services/
├── api.js                           # Axios instance: baseURL, JWT interceptor, refresh logic
├── authService.js                   # login(), register(), logout(), refreshToken()
├── supplierService.js               # getSuppliers(), getSupplier(), createSupplier(), updateSupplier(), deleteSupplier(), importCSV(), getAlternatives()
├── riskEventService.js              # getRiskEvents(), getRiskEventsForMyNetwork(), getRiskEventById()
├── alertService.js                  # getAlerts(), markRead(), resolveAlert(), getUnreadCount()
├── newsService.js                   # getNewsArticles(), getNewsStats()
├── dashboardService.js              # getDashboardOverview()
└── reportService.js                 # getReports(), generateReport()
```

**api.js — The most important file in services:**

```javascript
// src/services/api.js
import axios from 'axios';
import { useAuthStore } from '../store/authStore';

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL,
  withCredentials: true, // sends httpOnly refresh cookie automatically
});

// Inject access token on every request
api.interceptors.request.use((config) => {
  const token = useAuthStore.getState().accessToken;
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});

// Handle 401: refresh token and retry
let isRefreshing = false;
let failedQueue = [];

api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config;
    if (error.response?.status === 401 && !originalRequest._retry) {
      if (isRefreshing) {
        return new Promise((resolve, reject) => {
          failedQueue.push({ resolve, reject });
        }).then((token) => {
          originalRequest.headers.Authorization = `Bearer ${token}`;
          return api(originalRequest);
        });
      }
      originalRequest._retry = true;
      isRefreshing = true;
      try {
        const { data } = await axios.post(
          `${import.meta.env.VITE_API_URL}/auth/refresh`,
          {},
          { withCredentials: true }
        );
        const newToken = data.accessToken;
        useAuthStore.getState().setAccessToken(newToken);
        failedQueue.forEach((p) => p.resolve(newToken));
        failedQueue = [];
        originalRequest.headers.Authorization = `Bearer ${newToken}`;
        return api(originalRequest);
      } catch (refreshError) {
        failedQueue.forEach((p) => p.reject(refreshError));
        failedQueue = [];
        useAuthStore.getState().clearAuth();
        window.location.href = '/login';
        return Promise.reject(refreshError);
      } finally {
        isRefreshing = false;
      }
    }
    return Promise.reject(error);
  }
);

export default api;
```

---

## src/hooks/

**Purpose:** Custom hooks that combine service calls + local state + TanStack Query. Pages import hooks, not services directly.

```
src/hooks/
├── useAuth.js                       # login, logout, user state, isAuthenticated
├── useSuppliers.js                  # useQuery for supplier list + filters
├── useSupplier.js                   # useQuery for single supplier detail
├── useCreateSupplier.js             # useMutation for POST /suppliers
├── useUpdateSupplier.js             # useMutation for PUT /suppliers/:id
├── useRiskEvents.js                 # useQuery for risk events
├── useMyNetworkRisks.js             # useQuery for /risk-events/my-network
├── useAlerts.js                     # useQuery for alerts + unread count
├── useMarkAlertRead.js              # useMutation for PATCH /alerts/:id/read
├── useDashboard.js                  # useQuery for dashboard overview
├── useSocket.js                     # Socket.io connection + alert listener
└── useNewsArticles.js               # useQuery for news articles
```

---

## src/store/

**Purpose:** Zustand global state. Only for state that multiple components need and cannot be handled by TanStack Query.

```
src/store/
├── authStore.js                     # accessToken, user, org — setAccessToken(), clearAuth()
└── uiStore.js                       # sidebarOpen, activeFilters, toastMessages
```

---

## src/routes/

**Purpose:** All routing configuration in one place.

```
src/routes/
└── AppRoutes.jsx
```

```jsx
// src/routes/AppRoutes.jsx
import { Routes, Route, Navigate } from 'react-router-dom';
import ProtectedRoute from './ProtectedRoute';
import AppLayout from '../components/layout/AppLayout';
import AuthLayout from '../components/layout/AuthLayout';
import LoginPage from '../pages/auth/LoginPage';
import RegisterPage from '../pages/auth/RegisterPage';
import DashboardPage from '../pages/dashboard/DashboardPage';
import SuppliersPage from '../pages/suppliers/SuppliersPage';
import SupplierDetailPage from '../pages/suppliers/SupplierDetailPage';
import RiskFeedPage from '../pages/risk/RiskFeedPage';
import AlertCenterPage from '../pages/alerts/AlertCenterPage';
import NewsPage from '../pages/news/NewsPage';
import ReportsPage from '../pages/reports/ReportsPage';
import NotFoundPage from '../pages/NotFoundPage';

export default function AppRoutes() {
  return (
    <Routes>
      {/* Public */}
      <Route element={<AuthLayout />}>
        <Route path="/login" element={<LoginPage />} />
        <Route path="/register" element={<RegisterPage />} />
      </Route>

      {/* Protected */}
      <Route element={<ProtectedRoute />}>
        <Route element={<AppLayout />}>
          <Route path="/" element={<Navigate to="/dashboard" replace />} />
          <Route path="/dashboard" element={<DashboardPage />} />
          <Route path="/suppliers" element={<SuppliersPage />} />
          <Route path="/suppliers/:id" element={<SupplierDetailPage />} />
          <Route path="/risk-feed" element={<RiskFeedPage />} />
          <Route path="/alerts" element={<AlertCenterPage />} />
          <Route path="/news" element={<NewsPage />} />
          <Route path="/reports" element={<ReportsPage />} />
        </Route>
      </Route>

      <Route path="*" element={<NotFoundPage />} />
    </Routes>
  );
}
```

---

## src/utils/

**Purpose:** Pure functions. No imports from React or services.

```
src/utils/
├── formatters.js                    # formatDate(), formatCurrency(), formatRiskScore()
├── riskHelpers.js                   # getRiskColor(), getRiskLabel(), getSeverityIcon()
├── validators.js                    # isValidEmail(), isValidCoordinates()
└── constants.js                     # RISK_TYPES, SEVERITY_LEVELS, CATEGORIES, API_KEYS
```

---

## src/lib/

**Purpose:** Third-party library setup and configuration.

```
src/lib/
├── queryClient.js                   # TanStack Query client configuration
└── socket.js                        # Socket.io client singleton
```

---
---

# PART 4: BACKEND STRUCTURE

---

```
server/
├── src/
│   ├── config/
│   │   ├── db.js                    # MongoDB connection
│   │   ├── redis.js                 # Redis/Upstash connection
│   │   └── env.js                   # Environment variable validation
│   │
│   ├── controllers/
│   │   ├── auth.controller.js
│   │   ├── supplier.controller.js
│   │   ├── riskEvent.controller.js
│   │   ├── alert.controller.js
│   │   ├── news.controller.js
│   │   ├── dashboard.controller.js
│   │   └── report.controller.js
│   │
│   ├── services/
│   │   ├── auth.service.js
│   │   ├── supplier.service.js
│   │   ├── riskEvent.service.js
│   │   ├── alert.service.js
│   │   ├── news.service.js
│   │   ├── dashboard.service.js
│   │   ├── report.service.js
│   │   ├── mlClient.service.js      # HTTP calls to FastAPI
│   │   ├── geocoding.service.js     # Nominatim geocoding
│   │   └── socket.service.js        # Socket.io emit helpers
│   │
│   ├── routes/
│   │   ├── index.js                 # Mounts all route groups
│   │   ├── auth.routes.js
│   │   ├── supplier.routes.js
│   │   ├── riskEvent.routes.js
│   │   ├── alert.routes.js
│   │   ├── news.routes.js
│   │   ├── dashboard.routes.js
│   │   ├── report.routes.js
│   │   └── internal.routes.js       # Called by FastAPI/n8n (no JWT, uses secret)
│   │
│   ├── middleware/
│   │   ├── auth.middleware.js       # verifyJWT — attaches req.user
│   │   ├── error.middleware.js      # Global error handler
│   │   ├── validate.middleware.js   # Runs Joi/Zod schema validation
│   │   └── asyncHandler.js          # Wraps async route handlers
│   │
│   ├── models/
│   │   ├── User.model.js
│   │   ├── Organization.model.js
│   │   ├── Supplier.model.js
│   │   ├── NewsArticle.model.js
│   │   ├── RiskEvent.model.js
│   │   ├── Alert.model.js
│   │   └── ExecutiveReport.model.js
│   │
│   ├── validators/
│   │   ├── auth.validators.js
│   │   ├── supplier.validators.js
│   │   └── alert.validators.js
│   │
│   ├── jobs/
│   │   ├── queue.js                 # Bull queue definitions
│   │   └── workers/
│   │       ├── newsProcessor.worker.js   # Process news → send to FastAPI
│   │       └── riskScorer.worker.js      # Recalculate supplier risk scores
│   │
│   ├── utils/
│   │   ├── logger.js                # Winston logger
│   │   ├── jwt.js                   # signToken(), verifyToken()
│   │   ├── apiResponse.js           # success(), error() response helpers
│   │   └── constants.js             # RISK_TYPES, SEVERITY_THRESHOLDS
│   │
│   ├── sockets/
│   │   └── socketHandler.js         # Socket.io events: join org room, emit alerts
│   │
│   ├── app.js                       # Express app setup (no listen)
│   └── server.js                    # HTTP server + Socket.io + listen
│
├── .env
├── .env.example
└── package.json
```

---

## Folder Responsibilities

### config/
Establishes all external connections at startup. `db.js` connects Mongoose. `redis.js` connects Bull's Redis. `env.js` validates all required environment variables exist on startup — if a required variable is missing, the server refuses to start with a clear error message.

```javascript
// src/config/env.js
const required = [
  'MONGODB_URI', 'JWT_SECRET', 'REDIS_URL',
  'ML_SERVICE_URL', 'INTERNAL_SECRET', 'PORT'
];
required.forEach((key) => {
  if (!process.env[key]) {
    console.error(`FATAL: Missing required environment variable: ${key}`);
    process.exit(1);
  }
});
```

### controllers/
Thin layer. Extracts data from request, calls service, sends response. Maximum 15 lines per function. No business logic here.

```javascript
// src/controllers/supplier.controller.js
const supplierService = require('../services/supplier.service');
const { success, error } = require('../utils/apiResponse');

exports.getSuppliers = async (req, res) => {
  const { page = 1, limit = 20, sortBy = 'riskScore', order = 'desc', category, riskLevel } = req.query;
  const data = await supplierService.getSuppliers({
    organizationId: req.user.organizationId,
    page: parseInt(page),
    limit: parseInt(limit),
    sortBy,
    order,
    category,
    riskLevel
  });
  return success(res, data);
};
```

### services/
All business logic. Calls models, calls external services, applies rules. Does NOT handle HTTP directly.

### routes/
Maps URLs to controller functions. Applies middleware per route.

```javascript
// src/routes/supplier.routes.js
const router = require('express').Router();
const { verifyJWT } = require('../middleware/auth.middleware');
const { validate } = require('../middleware/validate.middleware');
const { createSupplierSchema } = require('../validators/supplier.validators');
const ctrl = require('../controllers/supplier.controller');

router.use(verifyJWT); // all supplier routes require auth

router.get('/', ctrl.getSuppliers);
router.get('/map', ctrl.getSuppliersForMap);
router.get('/:id', ctrl.getSupplierById);
router.post('/', validate(createSupplierSchema), ctrl.createSupplier);
router.put('/:id', ctrl.updateSupplier);
router.delete('/:id', ctrl.deleteSupplier);
router.post('/import', ctrl.importCSV);
router.get('/:id/alternatives', ctrl.getAlternatives);
router.get('/:id/risk-history', ctrl.getRiskHistory);

module.exports = router;
```

### middleware/
- `auth.middleware.js` — verifies JWT, attaches `req.user = { userId, organizationId, role }`
- `error.middleware.js` — catches all unhandled errors, returns consistent JSON
- `asyncHandler.js` — wraps every async controller to avoid try/catch repetition

```javascript
// src/middleware/asyncHandler.js
module.exports = (fn) => (req, res, next) => {
  Promise.resolve(fn(req, res, next)).catch(next);
};
```

### models/
Mongoose schemas. Include validation, indexes, and any virtual fields.

### validators/
Joi schemas for request body validation.

### jobs/
Bull queue setup and worker processes. Workers run in the same Node.js process for simplicity.

### sockets/
Socket.io event handlers. Called from `server.js` to wire up connection events.

---

## Request Flow

```
HTTP Request
     ↓
Express Router (routes/)
     ↓
Middleware chain:
  1. cors()
  2. helmet()
  3. express.json()
  4. verifyJWT() (if protected route)
  5. validate() (if schema defined)
     ↓
Controller (controllers/)
  - Extracts req.body, req.params, req.query, req.user
  - Calls service
  - Calls success() or error()
     ↓
Service (services/)
  - Business logic
  - Calls Model (Mongoose)
  - Calls external services (mlClient, geocoding)
  - Returns data
     ↓
Response sent

Errors → error.middleware.js → { success: false, message, code }
```

---
---

# PART 5: FASTAPI STRUCTURE

---

```
ml-service/
├── app/
│   ├── api/
│   │   ├── __init__.py
│   │   ├── classify.py              # POST /classify — article → risk classification
│   │   ├── ner.py                   # POST /ner — text → extracted entities
│   │   ├── embed.py                 # POST /embed — texts → Sentence-BERT embeddings
│   │   ├── match.py                 # POST /match — event → matched suppliers
│   │   ├── score.py                 # POST /score — supplier data → risk score
│   │   └── health.py               # GET /health — service status
│   │
│   ├── services/
│   │   ├── __init__.py
│   │   ├── classifier.py            # Rule-based + optional distilBERT classification
│   │   ├── ner_service.py           # spaCy NER pipeline
│   │   ├── embedder.py              # Sentence-BERT embedding generation
│   │   ├── matcher.py               # Cosine similarity supplier-event matching
│   │   ├── risk_scorer.py           # Weighted risk score calculation
│   │   └── mongo_client.py          # PyMongo connection for reading supplier embeddings
│   │
│   ├── models/
│   │   └── __init__.py              # ML model loading at startup (singleton pattern)
│   │
│   ├── schemas/
│   │   ├── __init__.py
│   │   ├── classify_schema.py       # ClassifyRequest, ClassifyResponse
│   │   ├── ner_schema.py            # NERRequest, NERResponse
│   │   ├── embed_schema.py          # EmbedRequest, EmbedResponse
│   │   ├── match_schema.py          # MatchRequest, MatchResponse
│   │   └── score_schema.py          # ScoreRequest, ScoreResponse
│   │
│   ├── pipelines/
│   │   ├── __init__.py
│   │   └── news_pipeline.py         # End-to-end: article text → classification + entities + embedding
│   │
│   ├── utils/
│   │   ├── __init__.py
│   │   ├── keywords.py              # RISK_KEYWORDS dict for rule-based classification
│   │   ├── geo_utils.py             # Haversine distance calculation
│   │   └── text_utils.py            # Text cleaning, truncation
│   │
│   └── main.py                      # FastAPI app definition, router mounting, startup events
│
├── tests/
│   ├── test_classifier.py
│   ├── test_ner.py
│   └── test_scorer.py
│
├── .env
├── .env.example
├── requirements.txt
└── Dockerfile
```

---

## Module Communication with Node.js

Node.js calls FastAPI via HTTP. FastAPI never calls Node.js.

```
Node.js (mlClient.service.js)              FastAPI endpoints
─────────────────────────────              ─────────────────
POST → /classify                   →       app/api/classify.py
POST → /ner                        →       app/api/ner.py
POST → /embed/batch                →       app/api/embed.py
POST → /match                      →       app/api/match.py
POST → /score                      →       app/api/score.py
GET  → /health                     →       app/api/health.py
```

## What belongs where

**app/api/** — FastAPI router files. Define endpoints, call services, return Pydantic responses. No ML logic here.

**app/services/** — All ML and business logic. Loading models, running inference, calculating scores.

**app/models/** — Model loading singleton. Models are loaded once at startup, reused for every request.

**app/schemas/** — Pydantic models. Defines what goes in and what comes out of every endpoint.

**app/pipelines/** — Multi-step ML workflows. `news_pipeline.py` chains: classify → NER → embed in one call.

**app/utils/** — Pure functions. No model calls.

---

## main.py

```python
# ml-service/app/main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from app.models import load_all_models
from app.api import classify, ner, embed, match, score, health

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Load all ML models at startup — once, not per request
    load_all_models()
    yield
    # Cleanup if needed

app = FastAPI(title="SCRIP ML Service", version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5000"],  # Node.js only
    allow_methods=["POST", "GET"],
    allow_headers=["X-Internal-Secret"],
)

# Mount routers
app.include_router(health.router, prefix="/health", tags=["health"])
app.include_router(classify.router, prefix="/classify", tags=["classify"])
app.include_router(ner.router, prefix="/ner", tags=["ner"])
app.include_router(embed.router, prefix="/embed", tags=["embed"])
app.include_router(match.router, prefix="/match", tags=["match"])
app.include_router(score.router, prefix="/score", tags=["score"])
```

---
---

# PART 6: MONGODB DESIGN

---

## Database: `scrip_db`

---

### Collection 1: `users`

```javascript
{
  _id: ObjectId,
  email: String,           // unique, lowercase, indexed
  passwordHash: String,    // bcrypt hash
  firstName: String,
  lastName: String,
  role: String,            // enum: ['admin', 'manager', 'viewer']
  organizationId: ObjectId, // ref: organizations
  refreshTokenHash: String, // stored hash of refresh token (for invalidation)
  isActive: Boolean,       // default: true
  lastLoginAt: Date,
  createdAt: Date,
  updatedAt: Date
}

// Indexes:
{ email: 1 }               // unique
{ organizationId: 1 }
```

**Sample document:**
```json
{
  "_id": "64f1a2b3c4d5e6f7a8b9c0d1",
  "email": "arjun.mehta@acmemfg.com",
  "passwordHash": "$2b$12$...",
  "firstName": "Arjun",
  "lastName": "Mehta",
  "role": "manager",
  "organizationId": "64f1a2b3c4d5e6f7a8b9c0d2",
  "isActive": true,
  "lastLoginAt": "2025-06-22T09:00:00Z",
  "createdAt": "2025-01-10T00:00:00Z"
}
```

---

### Collection 2: `organizations`

```javascript
{
  _id: ObjectId,
  name: String,            // "Acme Manufacturing Pvt Ltd"
  industry: String,        // "automotive"
  country: String,         // "IN"
  alertThresholds: {
    critical: Number,      // default: 85
    high: Number,          // default: 65
    medium: Number,        // default: 40
  },
  createdAt: Date,
  updatedAt: Date
}
```

**Sample document:**
```json
{
  "_id": "64f1a2b3c4d5e6f7a8b9c0d2",
  "name": "Acme Manufacturing Pvt Ltd",
  "industry": "automotive",
  "country": "IN",
  "alertThresholds": { "critical": 85, "high": 65, "medium": 40 },
  "createdAt": "2025-01-10T00:00:00Z"
}
```

---

### Collection 3: `suppliers`

```javascript
{
  _id: ObjectId,
  organizationId: ObjectId, // ref: organizations — EVERY query filters by this
  name: String,
  tier: Number,            // 1, 2, or 3
  category: String,        // "Packaging", "Electronics", "Textile", etc.
  commodities: [String],   // ["cotton fabric", "woven labels"]
  location: {
    city: String,
    state: String,
    country: String,       // "IN"
    coordinates: {
      type: String,        // "Point"
      coordinates: [Number] // [lng, lat] — GeoJSON order
    }
  },
  criticality: String,     // enum: ['critical', 'high', 'medium', 'low']
  isSingleSource: Boolean,
  performance: {
    onTimeDeliveryRate: Number,  // 0.0 - 1.0
    qualityRejectionRate: Number, // 0.0 - 0.15
    avgLeadTimeDays: Number,
    totalPOs: Number,
  },
  riskScore: {
    current: Number,             // 0 - 100
    previous: Number,
    trend: String,               // 'increasing', 'decreasing', 'stable'
    components: {
      geographic: Number,
      performance: Number,
      news: Number,
      concentration: Number,
    },
    calculatedAt: Date,
  },
  embedding: [Number],           // 384-dim Sentence-BERT vector (stored flat)
  annualSpendINR: Number,
  certifications: [String],
  isActive: Boolean,             // default: true (soft delete)
  createdAt: Date,
  updatedAt: Date
}

// Indexes:
{ organizationId: 1, "riskScore.current": -1 }  // Primary query index
{ "location.coordinates": "2dsphere" }           // Geo queries
{ organizationId: 1, isActive: 1 }
```

**Sample document:**
```json
{
  "_id": "64f1a2b3c4d5e6f7a8b9c0d3",
  "organizationId": "64f1a2b3c4d5e6f7a8b9c0d2",
  "name": "Surat Textiles Pvt Ltd",
  "tier": 1,
  "category": "Textile",
  "commodities": ["cotton fabric", "woven labels"],
  "location": {
    "city": "Surat",
    "state": "Gujarat",
    "country": "IN",
    "coordinates": { "type": "Point", "coordinates": [72.8311, 21.1702] }
  },
  "criticality": "high",
  "isSingleSource": true,
  "performance": {
    "onTimeDeliveryRate": 0.76,
    "qualityRejectionRate": 0.031,
    "avgLeadTimeDays": 14,
    "totalPOs": 52
  },
  "riskScore": {
    "current": 74.2,
    "previous": 58.0,
    "trend": "increasing",
    "components": { "geographic": 60, "performance": 48.6, "news": 80, "concentration": 90 },
    "calculatedAt": "2025-06-22T06:00:00Z"
  },
  "embedding": [0.023, -0.112, 0.445],
  "annualSpendINR": 4500000,
  "certifications": ["ISO9001"],
  "isActive": true,
  "createdAt": "2025-01-20T00:00:00Z"
}
```

---

### Collection 4: `news_articles`

```javascript
{
  _id: ObjectId,
  url: String,
  urlHash: String,         // SHA-256 of URL — prevents duplicates
  title: String,
  content: String,         // First 500 chars if truncated
  source: String,          // "Times of India"
  publishedAt: Date,
  ingestedAt: Date,
  classification: {
    isRelevant: Boolean,
    riskType: String,      // "natural_disaster" | "geopolitical" | "labor" | "logistics" | "regulatory"
    severityScore: Number, // 0 - 100
    confidence: Number,    // 0.0 - 1.0
    method: String,        // "rule_based" | "distilbert"
  },
  entities: {
    locations: [{
      text: String,        // "Surat"
      type: String,        // "CITY" | "STATE" | "COUNTRY"
      coordinates: [Number] // [lng, lat] if geocoded
    }],
    organizations: [{ text: String, type: String }],
    commodities: [String], // from keyword list
    industries: [String],
  },
  processedAt: Date,
}

// Indexes:
{ urlHash: 1 }             // unique — prevents duplicate ingestion
{ publishedAt: -1 }        // newest first
{ "classification.isRelevant": 1, publishedAt: -1 }
```

**Sample document:**
```json
{
  "_id": "64f1a2b3c4d5e6f7a8b9c0d4",
  "url": "https://timesofindia.com/city/surat/flood-gidc/articleshow/...",
  "urlHash": "a1b2c3d4e5f6...",
  "title": "Flood warning issued for Surat GIDC industrial estate",
  "content": "The Gujarat State Disaster Management Authority has issued a flood warning...",
  "source": "Times of India",
  "publishedAt": "2025-06-22T04:15:00Z",
  "ingestedAt": "2025-06-22T04:30:00Z",
  "classification": {
    "isRelevant": true,
    "riskType": "natural_disaster",
    "severityScore": 78,
    "confidence": 0.94,
    "method": "rule_based"
  },
  "entities": {
    "locations": [{ "text": "Surat", "type": "CITY", "coordinates": [72.8311, 21.1702] }],
    "organizations": [{ "text": "Gujarat SDMA", "type": "GOVERNMENT" }],
    "commodities": ["textile", "fabric"],
    "industries": ["textile", "chemical"]
  },
  "processedAt": "2025-06-22T04:31:00Z"
}
```

---

### Collection 5: `risk_events`

```javascript
{
  _id: ObjectId,
  title: String,
  description: String,
  riskType: String,        // "natural_disaster" | "geopolitical" | "labor" | "logistics" | "regulatory"
  riskSubType: String,     // "flood" | "earthquake" | "strike" | "sanctions" | "port_congestion"
  severity: String,        // "critical" | "high" | "medium" | "low"
  severityScore: Number,   // 0 - 100
  status: String,          // "active" | "monitoring" | "resolved"
  location: {
    city: String,
    state: String,
    country: String,
    coordinates: { type: String, coordinates: [Number] }
  },
  affectedIndustries: [String],
  affectedCommodities: [String],
  sourceArticleIds: [ObjectId],   // ref: news_articles
  affectedSuppliers: [{
    supplierId: ObjectId,          // ref: suppliers
    organizationId: ObjectId,      // needed for multi-tenant alert routing
    relevanceScore: Number,        // 0.0 - 1.0 cosine similarity
    alertGenerated: Boolean,
  }],
  estimatedDurationDays: Number,
  createdAt: Date,
  updatedAt: Date
}

// Indexes:
{ status: 1, createdAt: -1 }
{ riskType: 1, status: 1 }
{ "location.coordinates": "2dsphere" }
{ "affectedSuppliers.organizationId": 1, status: 1 }
```

---

### Collection 6: `alerts`

```javascript
{
  _id: ObjectId,
  organizationId: ObjectId,         // ref: organizations
  type: String,                     // "supplier_risk_elevated" | "new_risk_event" | "critical_supplier"
  severity: String,                 // "critical" | "high" | "medium" | "low"
  title: String,
  message: String,
  relatedEntities: {
    supplierId: ObjectId,            // optional
    riskEventId: ObjectId,           // optional
    newsArticleId: ObjectId,         // optional
  },
  suggestedActions: [String],
  status: String,                   // "unread" | "read" | "resolved"
  resolvedAt: Date,
  resolutionNote: String,
  notificationsSent: {
    email: Boolean,
    inApp: Boolean,
  },
  createdAt: Date,
  updatedAt: Date
}

// Indexes:
{ organizationId: 1, status: 1, createdAt: -1 }   // primary query
{ organizationId: 1, severity: 1 }
```

---

### Collection 7: `executive_reports`

```javascript
{
  _id: ObjectId,
  organizationId: ObjectId,
  weekStart: Date,                  // Monday of the report week
  weekEnd: Date,
  summary: {
    totalSuppliers: Number,
    highRiskSuppliers: Number,
    newRiskEvents: Number,
    alertsGenerated: Number,
    avgRiskScore: Number,
    riskScoreChange: Number,        // vs previous week
  },
  topRisks: [{
    eventId: ObjectId,
    title: String,
    severity: String,
    affectedSupplierCount: Number,
  }],
  narrative: String,               // Auto-generated text summary
  generatedAt: Date,
  status: String,                  // "draft" | "published"
}

// Indexes:
{ organizationId: 1, weekStart: -1 }
```

---
---

# PART 7: API ARCHITECTURE

---

## Authentication APIs

```
POST   /api/auth/register
Body:  { firstName, lastName, email, password, organizationName, industry }
Resp:  { success: true, data: { user: { id, email, role }, accessToken } }

POST   /api/auth/login
Body:  { email, password }
Resp:  { success: true, data: { user: { id, email, role, organizationId }, accessToken } }
Note:  Sets httpOnly cookie: refreshToken

POST   /api/auth/refresh
Body:  (none — reads cookie)
Resp:  { success: true, data: { accessToken } }

POST   /api/auth/logout
Body:  (none)
Resp:  { success: true, message: "Logged out" }
Note:  Clears cookie, invalidates refresh token in DB

GET    /api/auth/me
Headers: Authorization: Bearer <token>
Resp:  { success: true, data: { user, organization } }
```

---

## Supplier APIs

```
GET    /api/suppliers
Query: page, limit, sortBy, order, category, riskLevel, tier, search
Resp:  { success: true, data: { suppliers: [...], total, page, totalPages } }

GET    /api/suppliers/map
Resp:  { success: true, data: { suppliers: [{ id, name, coordinates, riskScore, tier, category }] } }

GET    /api/suppliers/:id
Resp:  { success: true, data: { supplier, recentAlerts: [...], activeRiskEvents: [...] } }

POST   /api/suppliers
Body:  { name, tier, category, commodities, location: { city, state, country }, criticality, isSingleSource, annualSpendINR, certifications }
Resp:  { success: true, data: { supplier } }

PUT    /api/suppliers/:id
Body:  (partial supplier fields)
Resp:  { success: true, data: { supplier } }

DELETE /api/suppliers/:id
Resp:  { success: true, message: "Supplier deactivated" }

POST   /api/suppliers/import
Body:  multipart/form-data (file: CSV)
Resp:  { success: true, data: { imported: 23, failed: 2, errors: [...] } }

GET    /api/suppliers/:id/alternatives
Resp:  { success: true, data: { alternatives: [{ name, city, matchScore, matchReasons, gaps }] } }

GET    /api/suppliers/:id/risk-history
Query: days (default: 30)
Resp:  { success: true, data: { history: [{ date, score, reason }] } }
```

---

## Risk Event APIs

```
GET    /api/risk-events
Query: page, limit, severity, riskType, country, status, dateFrom, dateTo
Resp:  { success: true, data: { events: [...], total, page } }

GET    /api/risk-events/my-network
Query: severity
Resp:  { success: true, data: { events: [...] } }
Note:  Only returns events where affectedSuppliers.organizationId = req.user.organizationId

GET    /api/risk-events/stats
Resp:  { success: true, data: { totalActive, bySeverity, byType, last7Days } }

GET    /api/risk-events/:id
Resp:  { success: true, data: { event, affectedSuppliers: [...], sourceArticles: [...] } }
```

---

## News APIs

```
GET    /api/news
Query: page, limit, riskType, country, isRelevant, dateFrom
Resp:  { success: true, data: { articles: [...], total } }

GET    /api/news/stats
Resp:  { success: true, data: { today: { total, relevant, byType } } }
```

---

## Alert APIs

```
GET    /api/alerts
Query: page, limit, status, severity
Resp:  { success: true, data: { alerts: [...], unreadCount, total } }

GET    /api/alerts/unread-count
Resp:  { success: true, data: { count: 7 } }

GET    /api/alerts/:id
Resp:  { success: true, data: { alert, relatedSupplier, relatedRiskEvent } }

PATCH  /api/alerts/:id/read
Resp:  { success: true, data: { alert } }

PATCH  /api/alerts/:id/resolve
Body:  { resolutionNote }
Resp:  { success: true, data: { alert } }
```

---

## Dashboard APIs

```
GET    /api/dashboard/overview
Resp:  {
  success: true,
  data: {
    supplierCount: 47,
    highRiskSuppliers: 6,
    activeRiskEvents: 12,
    unreadAlerts: 3,
    avgRiskScore: 42.3,
    riskScoreTrend: [{ date: "2025-06-01", avgScore: 38.2 }, ...],
    topRisks: [{ id, title, severity, affectedSupplierCount }, ...],
    riskByType: { natural_disaster: 4, geopolitical: 3, labor: 2, logistics: 3 },
    suppliersByRiskLevel: { critical: 2, high: 4, medium: 18, low: 23 }
  }
}
```

---

## Report APIs

```
GET    /api/reports
Query: page, limit
Resp:  { success: true, data: { reports: [...], total } }

GET    /api/reports/latest
Resp:  { success: true, data: { report } }

POST   /api/reports/generate
Body:  (none — generates for current week)
Resp:  { success: true, data: { report } }
```

---

## Internal APIs (n8n → Node.js, FastAPI → Node.js)

```
POST   /internal/articles/batch
Header: X-Internal-Secret: <secret>
Body:  { articles: [{ url, title, content, source, publishedAt }] }
Resp:  { success: true, data: { queued: 15 } }
Note:  n8n calls this after fetching from NewsAPI

POST   /internal/risk-events
Header: X-Internal-Secret: <secret>
Body:  { event: { title, riskType, severity, location, affectedSuppliers, ... } }
Resp:  { success: true, data: { event, alertsCreated: 2 } }
Note:  FastAPI calls this after processing creates a risk event

POST   /internal/suppliers/:id/risk-score
Header: X-Internal-Secret: <secret>
Body:  { score, components, trend }
Resp:  { success: true }
Note:  FastAPI calls this to update supplier risk score
```

---

## FastAPI Endpoints

```
GET    /health
Resp:  { status: "ok", models_loaded: { classifier: true, ner: true, embedder: true } }

POST   /classify
Body:  { text: "...", title: "..." }
Resp:  { isRelevant: true, riskType: "natural_disaster", severityScore: 78, confidence: 0.94, method: "rule_based" }

POST   /ner
Body:  { text: "..." }
Resp:  { locations: [...], organizations: [...], commodities: [...], industries: [...] }

POST   /embed
Body:  { texts: ["supplier profile text 1", "..."] }
Resp:  { embeddings: [[0.023, -0.112, ...], ...] }

POST   /match
Body:  { event_embedding: [...], supplier_embeddings: [{ id, embedding }], top_k: 5 }
Resp:  { matches: [{ supplierId, relevanceScore }, ...] }

POST   /score
Body:  { supplierId, location, performance, newsEventCount, newsAvgSeverity, isSingleSource }
Resp:  { score, components: { geographic, performance, news, concentration }, trend }

POST   /pipeline/process-article
Body:  { url, title, content, source, publishedAt }
Resp:  { classification, entities, embedding }
Note:  Chains classify + NER + embed in one call — used by the Bull worker
```

---
---

# PART 8: PYTHON LIBRARIES

---

## Core Libraries — Install Immediately

| Library | Purpose | Required | Difficulty | Why Needed |
|---|---|---|---|---|
| `fastapi` | Web framework for ML API | Required | Easy | Main framework — REST endpoints |
| `uvicorn[standard]` | ASGI server to run FastAPI | Required | Easy | Runs the FastAPI app |
| `pydantic` | Request/response validation | Required | Easy | Built into FastAPI — data contracts |
| `python-dotenv` | Load .env files | Required | Easy | Environment variable management |
| `pymongo[srv]` | MongoDB driver for Python | Required | Easy | Read supplier embeddings from MongoDB |
| `requests` | HTTP client | Required | Easy | FastAPI calling external APIs if needed |
| `numpy` | Numerical operations | Required | Easy | Embedding math (cosine similarity) |
| `scikit-learn` | Cosine similarity, utilities | Required | Easy | `cosine_similarity()` for embedding matching |

---

## NLP Libraries — Install Week 1

| Library | Purpose | Required | Difficulty | Why Needed |
|---|---|---|---|---|
| `spacy` | NLP pipeline (NER) | Required | Medium | Extract locations and orgs from news text |
| `en-core-web-sm` | spaCy English model | Required | Easy | `python -m spacy download en_core_web_sm` |
| `sentence-transformers` | Sentence embeddings | Required | Medium | all-MiniLM-L6-v2 for supplier-event matching |

---

## ML Libraries — Install Week 2 (When Fine-tuning Begins)

| Library | Purpose | Required | Difficulty | Why Needed |
|---|---|---|---|---|
| `transformers` | HuggingFace: distilBERT | Optional | Hard | Fine-tune news classifier; if skipped, rule-based handles it |
| `torch` | PyTorch backend for transformers | Optional | Medium | Required by transformers |
| `datasets` | HuggingFace dataset loading | Optional | Easy | Load CoNLL-2003, Few-NERD for training |
| `pandas` | Data manipulation | Optional | Easy | Clean GDELT training data |
| `accelerate` | HuggingFace Trainer optimization | Optional | Easy | Speeds up fine-tuning on GPU |

---

## Data Ingestion Libraries — Install Week 1

| Library | Purpose | Required | Difficulty | Why Needed |
|---|---|---|---|---|
| `feedparser` | Parse RSS feeds | Optional | Easy | Alternative news sources via RSS |
| `beautifulsoup4` | HTML parsing | Optional | Easy | Scrape full article content from URLs |
| `newspaper3k` | Article extraction | Optional | Easy | Get full text from news URLs (better than BS4) |
| `lxml` | XML/HTML parser (newspaper3k dep) | Optional | Easy | Required by newspaper3k |

---

## Forecasting — Install Only If Implementing

| Library | Purpose | Required | Difficulty | Why Needed |
|---|---|---|---|---|
| `prophet` | Time-series forecasting | Not in MVP | Medium | Demand forecasting module (Week 5+) |
| `matplotlib` | Charts (for model evaluation) | Not in MVP | Easy | Plot training curves, confusion matrix |
| `plotly` | Interactive charts | Not in MVP | Easy | If adding visualization to FastAPI |

---

## FAISS — Special Case

| Library | Purpose | Required | Difficulty | Why Needed |
|---|---|---|---|---|
| `faiss-cpu` | Vector similarity search at scale | Optional | Medium | Use MongoDB Atlas Vector Search instead for MVP. Install FAISS only if Atlas VS proves complex. |

---

## Installation Commands (by phase)

```bash
# Phase 1: Core (install immediately)
pip install fastapi uvicorn[standard] pydantic python-dotenv pymongo[srv] requests numpy scikit-learn

# Phase 2: NLP (install Day 1-2)
pip install spacy sentence-transformers
python -m spacy download en_core_web_sm

# Phase 3: ML training (install when starting fine-tuning)
pip install transformers torch datasets pandas accelerate

# Phase 4: Data ingestion (install when building news pipeline)
pip install newspaper3k feedparser beautifulsoup4 lxml

# Phase 5: Forecasting (MVP does not need these)
# pip install prophet matplotlib plotly
```

---

## requirements.txt (MVP only)

```
fastapi==0.111.0
uvicorn[standard]==0.30.1
pydantic==2.7.1
python-dotenv==1.0.1
pymongo[srv]==4.7.2
requests==2.32.3
numpy==1.26.4
scikit-learn==1.5.0
spacy==3.7.4
sentence-transformers==3.0.1
newspaper3k==0.2.8
lxml==5.2.2
```

---
---

# PART 9: NODE.JS LIBRARIES

---

## Core Framework

### `express` — Web framework
**Why:** Main HTTP framework. Routes, middleware, request handling.
**When:** From Day 1.
```bash
npm install express
```

### `dotenv` — Environment variables
**Why:** Load `.env` file into `process.env`. Must be the first import in `server.js`.
**When:** From Day 1.
```bash
npm install dotenv
```

### `cors` — Cross-Origin Resource Sharing
**Why:** Allow React (port 5173) to call Node.js (port 5000) in development.
**When:** Day 1, before any routes.
```bash
npm install cors
```

---

## Database

### `mongoose` — MongoDB ODM
**Why:** Schema definition, validation, queries, indexes, middleware hooks.
**When:** Day 1, before any models.
```bash
npm install mongoose
```

---

## Authentication

### `jsonwebtoken` — JWT signing and verification
**Why:** Sign access tokens (HS256 for simplicity), verify on protected routes.
**When:** Week 1 — auth system.
```bash
npm install jsonwebtoken
```

### `bcryptjs` — Password hashing
**Why:** Hash passwords before storing. Verify on login. Use `bcryptjs` (pure JS) not `bcrypt` (native — compilation issues on some systems).
**When:** Week 1 — auth system.
```bash
npm install bcryptjs
```

### `cookie-parser` — Parse httpOnly cookies
**Why:** Required to read the refresh token from the httpOnly cookie sent by browser.
**When:** Week 1.
```bash
npm install cookie-parser
```

---

## Security

### `helmet` — HTTP security headers
**Why:** Sets 11 security-related HTTP headers automatically (XSS, clickjacking, MIME sniffing protection).
**When:** Day 1, before routes.
```bash
npm install helmet
```

---

## File Uploads

### `multer` — Multipart form data (file uploads)
**Why:** Handle CSV supplier imports.
**When:** Week 2 — supplier CSV import.
```bash
npm install multer
```

---

## HTTP Client

### `axios` — HTTP requests from Node.js
**Why:** Node.js backend calls FastAPI ML service via HTTP. Axios handles the request.
**When:** Week 2 — ML integration begins.
```bash
npm install axios
```

---

## Real-time

### `socket.io` — WebSocket library
**Why:** Push real-time alerts to browser without polling. Org-scoped rooms.
**When:** Week 3 — alert system.
```bash
npm install socket.io
```

---

## Job Queue

### `bull` — Redis-backed job queue
**Why:** Async processing of news articles (ML inference takes 1–5 seconds — cannot block HTTP response).
**When:** Week 2 — news pipeline.
```bash
npm install bull
```

### `ioredis` — Redis client (required by Bull)
**Why:** Bull requires a Redis connection. ioredis is the recommended client.
**When:** Week 2, same time as Bull.
```bash
npm install ioredis
```

---

## Logging

### `winston` — Structured logging
**Why:** Replace `console.log`. Logs to file + console. Includes timestamps, log levels.
**When:** Day 1.
```bash
npm install winston
```

---

## Validation

### `joi` — Request body validation
**Why:** Validate incoming request bodies before they reach controllers.
**When:** Week 1 — auth validators, then Week 2 — supplier validators.
```bash
npm install joi
```

---

## Scheduled Jobs

### `node-cron` — Cron-style scheduler in Node.js
**Why:** Backup scheduler if n8n is not running. Can trigger news fetch on schedule.
**When:** Optional — n8n handles this primarily.
```bash
npm install node-cron
```

---

## CSV Parsing

### `csv-parse` — Parse CSV files
**Why:** Parse uploaded supplier CSV files.
**When:** Week 2 — CSV import feature.
```bash
npm install csv-parse
```

---

## Complete Installation Command

```bash
# Install all at once (recommended)
npm install express dotenv cors mongoose jsonwebtoken bcryptjs cookie-parser helmet multer axios socket.io bull ioredis winston joi csv-parse node-cron

# Dev dependencies
npm install --save-dev nodemon
```

---

## package.json scripts

```json
{
  "scripts": {
    "start": "node src/server.js",
    "dev": "nodemon src/server.js",
    "lint": "eslint src/"
  }
}
```

---
---

# PART 10: REACT LIBRARIES

---

## Routing

### `react-router-dom` — Client-side routing
**Purpose:** Navigate between pages without page refresh. Provides `<Routes>`, `<Route>`, `<Navigate>`, `useNavigate`, `useParams`.
**Usage:** Wraps the entire app in `<BrowserRouter>`. All route definitions in `AppRoutes.jsx`.
```bash
npm install react-router-dom
```

---

## HTTP Client

### `axios` — HTTP requests from browser
**Purpose:** All API calls from React to Node.js backend. The `api.js` service file creates a configured Axios instance with JWT interceptors.
**Usage:** Never call `fetch` directly. Always use the configured `api` instance.
```bash
npm install axios
```

---

## Server State

### `@tanstack/react-query` — Server state management
**Purpose:** Caching, loading states, error states, background refetching for API calls. Replaces useEffect + useState for data fetching entirely.
**Usage:** Wrap app in `<QueryClientProvider>`. Use `useQuery` in hooks, `useMutation` for write operations.
```bash
npm install @tanstack/react-query @tanstack/react-query-devtools
```

---

## Global State

### `zustand` — Lightweight client state management
**Purpose:** Store access token (in memory, not localStorage), current user, unread alert count. Components subscribe to only what they need.
**Usage:** Create stores in `src/store/`. Import `useAuthStore` in components that need auth.
```bash
npm install zustand
```

---

## Charts

### `recharts` — Data visualization
**Purpose:** Line chart (risk trend), pie chart (supplier risk levels), bar chart (events by type), radial bar (risk score gauge).
**Usage:** Import specific chart components: `<LineChart>`, `<PieChart>`, `<BarChart>`, `<RadialBarChart>`.
```bash
npm install recharts
```

---

## Maps

### `leaflet` + `react-leaflet` — Interactive maps
**Purpose:** Supplier location map with color-coded pins. GDACS disaster overlay.
**Usage:** Import `<MapContainer>`, `<TileLayer>`, `<CircleMarker>` from `react-leaflet`. Always import `leaflet/dist/leaflet.css` in the component.
```bash
npm install leaflet react-leaflet
```

**Important:** Add to `index.css`:
```css
@import "leaflet/dist/leaflet.css";
```

---

## Forms

### `react-hook-form` — Form state management
**Purpose:** Supplier form, login form, register form. Handles validation, error display, submission without re-renders.
**Usage:** `useForm()`, `register()`, `handleSubmit()`, `formState.errors`.
```bash
npm install react-hook-form
```

### `zod` — Schema validation (pairs with react-hook-form)
**Purpose:** Define form validation schemas. Used with `@hookform/resolvers`.
**Usage:** `z.object({ email: z.string().email(), ... })` + `zodResolver`.
```bash
npm install zod @hookform/resolvers
```

---

## Real-time

### `socket.io-client` — WebSocket client
**Purpose:** Receive real-time alerts from Node.js Socket.io server. Connects on login, disconnects on logout.
**Usage:** `src/lib/socket.js` creates and exports the socket singleton. `useSocket.js` hook subscribes to events.
```bash
npm install socket.io-client
```

---

## UI Components

### `class-variance-authority` + `clsx` + `tailwind-merge` — shadcn/ui dependencies
**Purpose:** Required by shadcn/ui component system.
```bash
npm install class-variance-authority clsx tailwind-merge
```

### `lucide-react` — Icon library
**Purpose:** Clean, consistent icons throughout the UI. Tree-shakeable.
**Usage:** `import { AlertTriangle, Building2, TrendingUp } from 'lucide-react'`
```bash
npm install lucide-react
```

### `react-hot-toast` — Toast notifications
**Purpose:** Show alert toasts when Socket.io receives a `new_alert` event.
**Usage:** `<Toaster />` in App.jsx. `toast.error(message)`, `toast.success(message)`.
```bash
npm install react-hot-toast
```

---

## Complete Installation Command

```bash
npm install react-router-dom axios @tanstack/react-query @tanstack/react-query-devtools zustand recharts leaflet react-leaflet react-hook-form zod @hookform/resolvers socket.io-client class-variance-authority clsx tailwind-merge lucide-react react-hot-toast

# Tailwind CSS
npm install -D tailwindcss postcss autoprefixer
npx tailwindcss init -p
```

---
---

# PART 11: ENVIRONMENT VARIABLES

---

## client/.env

```bash
# client/.env

# Node.js API base URL — no trailing slash
VITE_API_URL=http://localhost:5000/api

# Socket.io server URL
VITE_SOCKET_URL=http://localhost:5000

# App display name (optional)
VITE_APP_NAME=SCRIP
```

**client/.env.example** (committed to git — `.env` is gitignored):
```bash
VITE_API_URL=http://localhost:5000/api
VITE_SOCKET_URL=http://localhost:5000
VITE_APP_NAME=SCRIP
```

---

## server/.env

```bash
# server/.env

# Server
PORT=5000
NODE_ENV=development

# MongoDB
MONGODB_URI=mongodb+srv://scrip_user:yourpassword@cluster0.xxxxx.mongodb.net/scrip_db?retryWrites=true&w=majority

# JWT
JWT_SECRET=your_super_long_random_secret_min_32_chars_here
JWT_ACCESS_EXPIRES=15m
JWT_REFRESH_EXPIRES=7d

# Redis (Upstash free tier)
REDIS_URL=rediss://default:yourpassword@us1-xxxxx.upstash.io:6379

# FastAPI ML Service URL — internal communication
ML_SERVICE_URL=http://localhost:8000

# Internal API secret — shared between Node.js and FastAPI for internal routes
INTERNAL_SECRET=another_long_random_secret_for_internal_routes

# n8n webhook secret (n8n sends this header for verification)
N8N_SECRET=n8n_webhook_secret_here

# Email (for n8n Gmail integration — optional, configure in n8n directly)
# SMTP_HOST=smtp.gmail.com
# SMTP_USER=your_email@gmail.com
# SMTP_PASS=your_app_password

# News API (used by n8n, but store here for reference)
NEWSAPI_KEY=your_newsapi_key_here

# OpenWeatherMap API Key
WEATHER_API_KEY=your_openweathermap_key_here

# Frontend URL (for CORS)
CLIENT_URL=http://localhost:5173
```

---

## ml-service/.env

```bash
# ml-service/.env

# Server
HOST=0.0.0.0
PORT=8000
ENV=development

# MongoDB (same DB as Node.js — for reading supplier embeddings)
MONGODB_URI=mongodb+srv://scrip_user:yourpassword@cluster0.xxxxx.mongodb.net/scrip_db?retryWrites=true&w=majority
MONGODB_DB=scrip_db

# Internal secret (same value as server/.env INTERNAL_SECRET)
INTERNAL_SECRET=another_long_random_secret_for_internal_routes

# Node.js server URL (FastAPI calls Node.js for internal events)
NODE_SERVER_URL=http://localhost:5000

# Sentence-BERT model name (cached after first download)
EMBEDDING_MODEL=all-MiniLM-L6-v2

# spaCy model
SPACY_MODEL=en_core_web_sm

# Optional: HuggingFace model for fine-tuned classifier (set when ready)
# CLASSIFIER_MODEL_PATH=./models/distilbert-supply-chain-v1
```

---
---

# PART 12: DOCKER SETUP

---

## docker/Dockerfile.client

```dockerfile
# docker/Dockerfile.client
FROM node:20-alpine AS builder

WORKDIR /app
COPY client/package*.json ./
RUN npm ci --only=production

COPY client/ .
RUN npm run build

# Production: serve with nginx
FROM nginx:alpine
COPY --from=builder /app/dist /usr/share/nginx/html
COPY docker/nginx.conf /etc/nginx/nginx.conf
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
```

## docker/Dockerfile.server

```dockerfile
# docker/Dockerfile.server
FROM node:20-alpine

WORKDIR /app
COPY server/package*.json ./
RUN npm ci --only=production

COPY server/ .
EXPOSE 5000
CMD ["node", "src/server.js"]
```

## docker/Dockerfile.ml

```dockerfile
# docker/Dockerfile.ml
FROM python:3.11-slim

WORKDIR /app

# Install system deps
RUN apt-get update && apt-get install -y gcc && rm -rf /var/lib/apt/lists/*

COPY ml-service/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Download spaCy model
RUN python -m spacy download en_core_web_sm

COPY ml-service/ .
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

## docker/nginx.conf

```nginx
events { worker_processes 1; }
http {
  include mime.types;
  server {
    listen 80;
    root /usr/share/nginx/html;
    index index.html;
    location / {
      try_files $uri $uri/ /index.html;  # SPA routing
    }
    location /api {
      proxy_pass http://server:5000;
      proxy_set_header Host $host;
    }
  }
}
```

---

## docker-compose.yml (Production)

```yaml
version: "3.8"

services:
  client:
    build:
      context: .
      dockerfile: docker/Dockerfile.client
    ports:
      - "80:80"
    depends_on:
      - server
    networks:
      - scrip-network

  server:
    build:
      context: .
      dockerfile: docker/Dockerfile.server
    ports:
      - "5000:5000"
    environment:
      - NODE_ENV=production
      - PORT=5000
      - MONGODB_URI=${MONGODB_URI}
      - JWT_SECRET=${JWT_SECRET}
      - REDIS_URL=${REDIS_URL}
      - ML_SERVICE_URL=http://ml:8000
      - INTERNAL_SECRET=${INTERNAL_SECRET}
      - CLIENT_URL=http://localhost
    depends_on:
      - ml
    networks:
      - scrip-network

  ml:
    build:
      context: .
      dockerfile: docker/Dockerfile.ml
    ports:
      - "8000:8000"
    environment:
      - ENV=production
      - MONGODB_URI=${MONGODB_URI}
      - MONGODB_DB=scrip_db
      - INTERNAL_SECRET=${INTERNAL_SECRET}
      - NODE_SERVER_URL=http://server:5000
    networks:
      - scrip-network

  n8n:
    image: n8nio/n8n:latest
    ports:
      - "5678:5678"
    environment:
      - N8N_HOST=0.0.0.0
      - N8N_PORT=5678
      - WEBHOOK_URL=http://localhost:5678
    volumes:
      - n8n_data:/home/node/.n8n
    networks:
      - scrip-network

networks:
  scrip-network:
    driver: bridge

volumes:
  n8n_data:
```

## docker-compose.dev.yml (Development — hot reload)

```yaml
version: "3.8"

services:
  server:
    build:
      context: .
      dockerfile: docker/Dockerfile.server
    volumes:
      - ./server:/app          # hot reload
      - /app/node_modules
    command: npm run dev       # nodemon
    ports:
      - "5000:5000"
    env_file:
      - ./server/.env

  ml:
    build:
      context: .
      dockerfile: docker/Dockerfile.ml
    volumes:
      - ./ml-service:/app      # hot reload
    command: uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
    ports:
      - "8000:8000"
    env_file:
      - ./ml-service/.env
```

**Run dev environment:**
```bash
docker-compose -f docker-compose.yml -f docker-compose.dev.yml up
```

---

## Container Communication

```
Browser → client:80 → nginx → server:5000 (API proxy)
Browser → server:5000 (direct, WebSocket)
server:5000 → ml:8000 (internal HTTP, by service name)
ml:8000 → server:5000 (internal HTTP, by service name)
n8n:5678 → server:5000 (webhooks)
n8n:5678 → ml:8000 (trigger pipeline)
server:5000 → MongoDB Atlas (external)
ml:8000 → MongoDB Atlas (external)
```

**Key:** In Docker Compose, services communicate using service names, not `localhost`. `ML_SERVICE_URL=http://ml:8000` not `http://localhost:8000`.

---
---

# PART 13: DEVELOPMENT SETUP CHECKLIST

---

## Prerequisites (Install Once)

```bash
# Required software versions
node --version    # Should be v20.x or higher
npm --version     # Should be 10.x or higher
python --version  # Should be 3.11.x
pip --version     # Should be 23.x or higher
git --version     # Any recent version
docker --version  # Any recent version (optional for Week 1)
```

---

## Step 1: Create Repository

```bash
# Windows (PowerShell) + Linux/Mac (bash)
mkdir scrip
cd scrip
git init
git remote add origin https://github.com/YOUR_USERNAME/scrip.git

# Create root .gitignore
cat > .gitignore << 'EOF'
node_modules/
.env
__pycache__/
*.pyc
.venv/
venv/
dist/
.DS_Store
*.log
datasets/raw/
datasets/processed/
models/
*.pt
*.pkl
EOF

echo "# SCRIP - Supply Chain Risk Intelligence Platform" > README.md
git add .
git commit -m "Initial commit: root structure"
```

---

## Step 2: Create React App (client/)

```bash
# Windows + Linux
cd scrip
npm create vite@latest client -- --template react
cd client
npm install

# Install all React dependencies
npm install react-router-dom axios @tanstack/react-query @tanstack/react-query-devtools zustand recharts leaflet react-leaflet react-hook-form zod @hookform/resolvers socket.io-client class-variance-authority clsx tailwind-merge lucide-react react-hot-toast

# Install Tailwind
npm install -D tailwindcss postcss autoprefixer
npx tailwindcss init -p
```

**Configure tailwind.config.js:**
```javascript
export default {
  content: ["./index.html", "./src/**/*.{js,ts,jsx,tsx}"],
  theme: { extend: {} },
  plugins: [],
}
```

**Configure src/index.css:**
```css
@tailwind base;
@tailwind components;
@tailwind utilities;
@import "leaflet/dist/leaflet.css";
```

**Create client/.env:**
```bash
# Windows
echo VITE_API_URL=http://localhost:5000/api > .env
echo VITE_SOCKET_URL=http://localhost:5000 >> .env

# Linux/Mac
cat > .env << 'EOF'
VITE_API_URL=http://localhost:5000/api
VITE_SOCKET_URL=http://localhost:5000
EOF
```

**Verify React works:**
```bash
npm run dev
# Open http://localhost:5173 — should show Vite + React landing page
```

---

## Step 3: Create Express App (server/)

```bash
cd ../     # back to scrip/
mkdir server
cd server
npm init -y

# Install all Node.js dependencies
npm install express dotenv cors mongoose jsonwebtoken bcryptjs cookie-parser helmet multer axios socket.io bull ioredis winston joi csv-parse node-cron
npm install --save-dev nodemon

# Create folder structure
# Windows
mkdir src src\config src\controllers src\services src\routes src\middleware src\models src\validators src\jobs src\jobs\workers src\utils src\sockets

# Linux/Mac
mkdir -p src/{config,controllers,services,routes,middleware,models,validators,jobs/workers,utils,sockets}
```

**Create server/src/app.js:**
```javascript
require('dotenv').config();
require('./config/env');

const express = require('express');
const cors = require('cors');
const helmet = require('helmet');
const cookieParser = require('cookie-parser');
const { errorHandler } = require('./middleware/error.middleware');
const routes = require('./routes/index');

const app = express();

// Security middleware
app.use(helmet());
app.use(cors({
  origin: process.env.CLIENT_URL,
  credentials: true,            // required for cookies
  methods: ['GET', 'POST', 'PUT', 'DELETE', 'PATCH'],
}));

// Parsing middleware
app.use(express.json({ limit: '10mb' }));
app.use(express.urlencoded({ extended: true }));
app.use(cookieParser());

// Routes
app.use('/api', routes);

// Health check
app.get('/ping', (req, res) => res.json({ status: 'ok', service: 'scrip-server' }));

// Global error handler (must be last)
app.use(errorHandler);

module.exports = app;
```

**Create server/src/server.js:**
```javascript
const http = require('http');
const { Server } = require('socket.io');
const app = require('./app');
const connectDB = require('./config/db');
const { initSocket } = require('./sockets/socketHandler');
const logger = require('./utils/logger');

const PORT = process.env.PORT || 5000;

async function startServer() {
  await connectDB();

  const httpServer = http.createServer(app);

  const io = new Server(httpServer, {
    cors: {
      origin: process.env.CLIENT_URL,
      credentials: true,
    }
  });

  // Make io accessible in routes via app.set
  app.set('io', io);
  initSocket(io);

  httpServer.listen(PORT, () => {
    logger.info(`Server running on port ${PORT}`);
  });
}

startServer().catch((err) => {
  console.error('Failed to start server:', err);
  process.exit(1);
});
```

**Create server/.env:**
```bash
# Windows
(
echo PORT=5000
echo NODE_ENV=development
echo MONGODB_URI=mongodb+srv://YOUR_CONNECTION_STRING
echo JWT_SECRET=your_jwt_secret_min_32_characters_long
echo JWT_ACCESS_EXPIRES=15m
echo JWT_REFRESH_EXPIRES=7d
echo REDIS_URL=your_upstash_redis_url
echo ML_SERVICE_URL=http://localhost:8000
echo INTERNAL_SECRET=your_internal_secret_min_32_chars
echo CLIENT_URL=http://localhost:5173
) > .env

# Linux/Mac
cat > .env << 'EOF'
PORT=5000
NODE_ENV=development
MONGODB_URI=mongodb+srv://YOUR_CONNECTION_STRING
JWT_SECRET=your_jwt_secret_min_32_characters_long
JWT_ACCESS_EXPIRES=15m
JWT_REFRESH_EXPIRES=7d
REDIS_URL=your_upstash_redis_url
ML_SERVICE_URL=http://localhost:8000
INTERNAL_SECRET=your_internal_secret_min_32_chars
CLIENT_URL=http://localhost:5173
EOF
```

**Update server/package.json scripts:**
```json
{
  "scripts": {
    "start": "node src/server.js",
    "dev": "nodemon src/server.js"
  }
}
```

**Verify server works:**
```bash
npm run dev
# curl http://localhost:5000/ping
# Should return: {"status":"ok","service":"scrip-server"}
```

---

## Step 4: Create FastAPI Service (ml-service/)

```bash
cd ../     # back to scrip/
mkdir ml-service
cd ml-service

# Create virtual environment
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate

# Install core packages
pip install fastapi uvicorn[standard] pydantic python-dotenv pymongo[srv] requests numpy scikit-learn

# Install NLP packages
pip install spacy sentence-transformers
python -m spacy download en_core_web_sm

# Save requirements
pip freeze > requirements.txt

# Create folder structure
# Windows
mkdir app app\api app\services app\models app\schemas app\pipelines app\utils tests

# Linux/Mac
mkdir -p app/{api,services,models,schemas,pipelines,utils} tests
```

**Create ml-service/app/main.py:**
```python
from fastapi import FastAPI, Header, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import os
from dotenv import load_dotenv

load_dotenv()

from app.api import classify, ner, embed, match, score, health

@asynccontextmanager
async def lifespan(app: FastAPI):
    print("Loading ML models...")
    from app.models import load_all_models
    load_all_models()
    print("ML models loaded.")
    yield

app = FastAPI(
    title="SCRIP ML Service",
    version="1.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[os.getenv("NODE_SERVER_URL", "http://localhost:5000")],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount routers
app.include_router(health.router, tags=["health"])
app.include_router(classify.router, prefix="/classify", tags=["classify"])
app.include_router(ner.router, prefix="/ner", tags=["ner"])
app.include_router(embed.router, prefix="/embed", tags=["embed"])
app.include_router(match.router, prefix="/match", tags=["match"])
app.include_router(score.router, prefix="/score", tags=["score"])
```

**Create ml-service/app/api/health.py:**
```python
from fastapi import APIRouter
from app.models import get_model_status

router = APIRouter()

@router.get("/health")
async def health_check():
    return {
        "status": "ok",
        "service": "scrip-ml",
        "models": get_model_status()
    }
```

**Create ml-service/.env:**
```bash
# Windows
(
echo HOST=0.0.0.0
echo PORT=8000
echo ENV=development
echo MONGODB_URI=mongodb+srv://YOUR_CONNECTION_STRING
echo MONGODB_DB=scrip_db
echo INTERNAL_SECRET=your_internal_secret_min_32_chars
echo NODE_SERVER_URL=http://localhost:5000
echo EMBEDDING_MODEL=all-MiniLM-L6-v2
echo SPACY_MODEL=en_core_web_sm
) > .env

# Linux/Mac
cat > .env << 'EOF'
HOST=0.0.0.0
PORT=8000
ENV=development
MONGODB_URI=mongodb+srv://YOUR_CONNECTION_STRING
MONGODB_DB=scrip_db
INTERNAL_SECRET=your_internal_secret_min_32_chars
NODE_SERVER_URL=http://localhost:5000
EMBEDDING_MODEL=all-MiniLM-L6-v2
SPACY_MODEL=en_core_web_sm
EOF
```

**Verify FastAPI works:**
```bash
uvicorn app.main:app --reload --port 8000
# Open http://localhost:8000/health
# Open http://localhost:8000/docs — auto-generated API docs
```

---

## Step 5: Connect MongoDB

**Step 5a: Create MongoDB Atlas cluster**
1. Go to https://cloud.mongodb.com
2. Create free M0 cluster
3. Create database user: username `scrip_user`, save password
4. Add network access: `0.0.0.0/0` (allow all IPs for development)
5. Get connection string: `mongodb+srv://scrip_user:<password>@cluster0.xxxxx.mongodb.net/scrip_db`
6. Paste into `server/.env` MONGODB_URI and `ml-service/.env` MONGODB_URI

**Step 5b: Create server/src/config/db.js:**
```javascript
const mongoose = require('mongoose');
const logger = require('../utils/logger');

async function connectDB() {
  try {
    const conn = await mongoose.connect(process.env.MONGODB_URI);
    logger.info(`MongoDB connected: ${conn.connection.host}`);
  } catch (err) {
    logger.error(`MongoDB connection error: ${err.message}`);
    process.exit(1);
  }
}

module.exports = connectDB;
```

**Verify MongoDB connection:**
```bash
cd server && npm run dev
# Should see: "MongoDB connected: cluster0.xxxxx.mongodb.net"
```

---

## Step 6: Run All Services

**Terminal 1 — React:**
```bash
cd scrip/client
npm run dev
# Running at http://localhost:5173
```

**Terminal 2 — Node.js:**
```bash
cd scrip/server
npm run dev
# Running at http://localhost:5000
```

**Terminal 3 — FastAPI:**
```bash
cd scrip/ml-service
# Windows: venv\Scripts\activate
# Linux: source venv/bin/activate
uvicorn app.main:app --reload --port 8000
# Running at http://localhost:8000
```

**Terminal 4 — n8n (optional for Week 1):**
```bash
docker run -it --rm \
  -p 5678:5678 \
  -v n8n_data:/home/node/.n8n \
  n8nio/n8n
# Running at http://localhost:5678
```

**Verify all services:**
```bash
# Windows (PowerShell)
Invoke-WebRequest http://localhost:5173  # React
Invoke-WebRequest http://localhost:5000/ping  # Node.js
Invoke-WebRequest http://localhost:8000/health  # FastAPI

# Linux/Mac
curl http://localhost:5173
curl http://localhost:5000/ping
curl http://localhost:8000/health
```

---
---

# PART 14: BUILD ORDER

---

## Complete Ordered Build Sequence

```
1.  Repository setup (folders, .gitignore, README)
2.  MongoDB Atlas cluster + connection verified
3.  Upstash Redis setup + connection verified
4.  Node.js project init + core middleware (cors, helmet, json)
5.  React project init + Tailwind configured
6.  FastAPI project init + health endpoint
7.  Environment variables (.env files for all 3 services)
8.  Node.js: User + Organization Mongoose models
9.  Node.js: Auth service (register + login + refresh + logout)
10. Node.js: Auth routes + middleware (verifyJWT)
11. React: Login page + Register page (UI only)
12. React: Axios api.js instance with interceptors (JWT inject + refresh logic)
13. React: Zustand authStore (accessToken, user, setAccessToken, clearAuth)
14. React: Connect login/register forms to real auth API
15. *** CHECKPOINT: Login works end-to-end ***
16. Node.js: Supplier Mongoose model (full schema)
17. Node.js: Supplier service + routes (CRUD + geocoding)
18. React: Supplier list page (table view, connect to API)
19. React: Add Supplier drawer + form (connect to POST /suppliers)
20. React: Supplier map view (Leaflet, circle markers)
21. *** CHECKPOINT: Add supplier → appears in table + map ***
22. FastAPI: keywords.py (RISK_KEYWORDS dict)
23. FastAPI: classifier.py (rule-based classify function)
24. FastAPI: ner_service.py (spaCy NER pipeline)
25. FastAPI: POST /classify endpoint
26. FastAPI: POST /ner endpoint
27. Node.js: NewsArticle + RiskEvent Mongoose models
28. Node.js: Bull queue setup (news-processing queue)
29. Node.js: newsProcessor.worker.js (poll queue → call FastAPI → store results)
30. Node.js: Internal route POST /internal/articles/batch
31. n8n: News ingestion workflow (cron → NewsAPI → POST /internal/articles/batch)
32. *** CHECKPOINT: News flows from NewsAPI → FastAPI → MongoDB ***
33. FastAPI: embedder.py (Sentence-BERT, all-MiniLM-L6-v2)
34. FastAPI: POST /embed endpoint
35. Node.js: Generate supplier embeddings (batch job on startup)
36. FastAPI: matcher.py (cosine similarity against supplier embeddings)
37. FastAPI: POST /match endpoint
38. FastAPI: risk_scorer.py (weighted formula)
39. FastAPI: POST /score endpoint
40. FastAPI: news_pipeline.py (chains classify + NER + embed in one call)
41. Node.js: Risk scoring service (calls FastAPI /score, updates supplier)
42. Node.js: Risk event creation from matched articles
43. *** CHECKPOINT: Article → classification → supplier matched → risk score updated ***
44. Node.js: Alert Mongoose model
45. Node.js: Alert creation service (creates alert when risk crosses threshold)
46. Node.js: Socket.io setup (org rooms, emit new_alert)
47. React: useSocket hook (join org room, listen for new_alert)
48. React: AlertToast (toast on new_alert)
49. React: AlertCenterPage (list + mark read + resolve)
50. n8n: Alert email workflow (webhook → Gmail)
51. *** CHECKPOINT: Risk detected → alert in app → email sent ***
52. Node.js: Dashboard service (aggregate KPIs)
53. React: DashboardPage (KPI cards, charts, top risks)
54. React: RiskFeedPage (list + filters)
55. React: NewsPage (processed articles)
56. React: SupplierDetailPage (tabs: overview, risk events, alerts)
57. *** CHECKPOINT: Core MVP complete — demo-able ***
58. FastAPI: Alternative supplier matching
59. React: Alternatives tab on SupplierDetailPage
60. Node.js: Executive report generation (weekly summary)
61. React: ReportsPage
62. Docker Compose setup + local test
63. Deploy to Railway (Node.js + FastAPI) + Vercel (React)
64. End-to-end smoke test on production
65. Demo script rehearsal + README finalization
```

---

## Why This Order Minimizes Risk

**Steps 1–7:** All infrastructure before any features. A broken database discovered in step 30 wastes weeks of work built on top of it.

**Steps 8–15:** Auth is the gatekeeper. Every subsequent feature goes behind JWT. Build it once, correctly, before anything else.

**Steps 16–21:** Supplier CRUD is the data foundation. The NLP pipeline maps events to suppliers — no suppliers means no demo.

**Steps 22–32:** Rule-based NLP pipeline before ML models. The platform ingests and classifies news from Day 1, regardless of whether distilBERT is trained. Never block integration on ML model readiness.

**Steps 33–43:** Embedding + matching + scoring. This is the unique intelligence of the platform. Built only after news flows reliably.

**Steps 44–51:** Alerts after scoring. You cannot alert before you have a risk score.

**Steps 52–57:** Dashboard and UI pages after their APIs exist. Frontend connects to real data, not mocks.

**Checkpoint 57:** This is the minimum working MVP. If Week 5 arrives and you are at step 57, you have a passing project. Steps 58–65 are improvement, not survival.

---
---

# PART 15: WEEK 1 DELIVERABLES

---

## Definition: Week 1 = Days 1–7

---

## Frontend Deliverables

### Must be working by end of Day 7:

**✅ Project scaffolding complete**
- Vite + React project created
- Tailwind CSS configured and working
- All libraries installed
- Folder structure created (pages/, components/, services/, store/, hooks/, routes/)

**✅ Routing working**
- React Router installed
- AppRoutes.jsx with all route paths defined
- Public routes (login, register) render without auth
- Protected routes redirect to `/login` if not authenticated

**✅ Login page functional**
- Form renders correctly (email + password)
- Calls POST `/api/auth/login` via Axios
- On success: stores token in Zustand, redirects to `/dashboard`
- On failure: shows error message (wrong credentials)
- No styling polish needed — functionality first

**✅ Register page functional**
- Form renders (firstName, lastName, email, password, organizationName)
- Calls POST `/api/auth/register`
- On success: redirects to `/login`

**✅ AppLayout renders**
- Sidebar with navigation links
- TopBar with user name
- Protected pages render inside AppLayout
- Dashboard page renders (can be placeholder text)

**Measurable outcome:** A team member can open `http://localhost:5173`, register a new account, log in, and see the app layout with navigation.

---

## Backend Deliverables

### Must be working by end of Day 7:

**✅ Server starts without errors**
```bash
npm run dev
# Output: "MongoDB connected" + "Server running on port 5000"
```

**✅ MongoDB connected**
- Mongoose connects to Atlas cluster
- Connection error causes graceful exit with clear message

**✅ All auth endpoints functional (verified with Postman)**

```
POST /api/auth/register
  - Creates user document in users collection
  - Creates organization document in organizations collection
  - Returns accessToken in body
  - Sets refreshToken httpOnly cookie

POST /api/auth/login
  - Validates email/password
  - Returns accessToken
  - Sets refreshToken httpOnly cookie
  - Updates lastLoginAt

POST /api/auth/refresh
  - Reads httpOnly cookie
  - Returns new accessToken
  - Rotates refresh token

POST /api/auth/logout
  - Clears httpOnly cookie
  - Invalidates refresh token

GET /api/auth/me
  - Returns current user + organization
  - Returns 401 if token invalid/expired
```

**✅ verifyJWT middleware working**
- Attach to a test route: GET /api/test-auth
- Returns 401 without token
- Returns user data with valid token

**✅ Error handling working**
- Invalid JSON body returns 400 with message
- Mongoose validation error returns 422 with field errors
- Uncaught error returns 500 with generic message (no stack trace in production)

**Measurable outcome:** Every auth endpoint in the API reference returns the documented response. All 5 auth flows work via Postman (register, login, refresh, logout, me).

---

## Database Deliverables

**✅ MongoDB Atlas cluster running**
- Cluster created and accessible
- Network access configured (0.0.0.0/0 for dev)
- `scrip_db` database created (auto-created on first insert)

**✅ Collections created with correct indexes**
After running the register flow, verify in MongoDB Atlas UI:
- `users` collection exists with 1 document
- `organizations` collection exists with 1 document
- `{ email: 1 }` unique index on users

**✅ Seed data script works**
```bash
node scripts/seed_suppliers.js
# Output: "Inserted 50 suppliers"
# Verify: 50 documents in suppliers collection
```

**Measurable outcome:** Atlas dashboard shows `users`, `organizations`, and `suppliers` collections with data. Indexes visible in Atlas UI.

---

## FastAPI Deliverables

**✅ Service starts without errors**
```bash
uvicorn app.main:app --reload --port 8000
# Output: "Loading ML models..." + "ML models loaded." + "Application startup complete."
```

**✅ Health endpoint works**
```bash
curl http://localhost:8000/health
# Returns: {"status":"ok","service":"scrip-ml","models":{"classifier":true,"ner":true,"embedder":true}}
```

**✅ Classification endpoint works**
```bash
curl -X POST http://localhost:8000/classify \
  -H "Content-Type: application/json" \
  -d '{"text": "Flood warning issued for Surat GIDC industrial area as river levels rise", "title": "Flood warning Surat"}'
# Returns: {"isRelevant":true,"riskType":"natural_disaster","severityScore":75,"confidence":0.9,"method":"rule_based"}
```

**✅ NER endpoint works**
```bash
curl -X POST http://localhost:8000/ner \
  -H "Content-Type: application/json" \
  -d '{"text": "Workers at Tata Motors Pune plant begin indefinite strike over wage dispute"}'
# Returns: {"locations":[{"text":"Pune","type":"GPE"}],"organizations":[{"text":"Tata Motors","type":"ORG"}],"commodities":[],"industries":["automotive"]}
```

**✅ Embedding endpoint works**
```bash
curl -X POST http://localhost:8000/embed \
  -H "Content-Type: application/json" \
  -d '{"texts": ["Surat textile supplier cotton fabric"]}'
# Returns: {"embeddings":[[0.023,-0.112,...384 values...]]}
```

**✅ Auto-documentation accessible**
```
http://localhost:8000/docs    # Swagger UI — all endpoints listed
http://localhost:8000/redoc   # ReDoc — alternative documentation
```

**Measurable outcome:** All 4 core FastAPI endpoints (health, classify, ner, embed) return correct responses. Swagger UI shows all routes.

---

## End of Week 1 Summary Test

Run this verification sequence as a team at the end of Day 7:

```
1. Open http://localhost:5173 — React app loads
2. Click Register — create a new account — success redirect to login
3. Log in with new account — redirect to dashboard
4. Check browser DevTools → Application → Cookies → httpOnly refreshToken cookie exists
5. Check browser DevTools → Application → Session Storage — NO token stored there
6. Refresh the page — still logged in (refresh token flow works)
7. Open Postman → POST /api/suppliers with valid token → new supplier created
8. Verify supplier appears in MongoDB Atlas
9. curl http://localhost:8000/classify with a flood article text → correct classification
10. curl http://localhost:8000/ner with article text → locations and orgs extracted
```

If all 10 checks pass, Week 1 is complete. The foundation is solid. Begin Week 2.
