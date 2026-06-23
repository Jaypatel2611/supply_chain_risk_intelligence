# SCRIP API Reference

Base URL: `http://localhost:5000/api`

All protected endpoints require `Authorization: Bearer <accessToken>` header.

---

## Authentication

### POST /auth/register
Create a new user and organization.

**Body:**
```json
{
  "firstName": "Arjun",
  "lastName": "Mehta",
  "email": "arjun@acme.com",
  "password": "SecurePass123",
  "organizationName": "Acme Manufacturing Pvt Ltd",
  "industry": "automotive"
}
```
**Response 201:**
```json
{
  "success": true,
  "data": {
    "user": { "id": "...", "email": "arjun@acme.com", "role": "admin" },
    "accessToken": "eyJhbGc..."
  }
}
```
Sets `refreshToken` httpOnly cookie.

---

### POST /auth/login
```json
{ "email": "arjun@acme.com", "password": "SecurePass123" }
```
**Response 200:** Same shape as register. Sets refresh cookie.

---

### POST /auth/refresh
No body. Reads `refreshToken` from cookie. Returns new `accessToken`.

---

### POST /auth/logout
Requires auth header. Clears refresh cookie, invalidates token in DB.

---

### GET /auth/me
Returns current user + organization details.

---

## Suppliers

### GET /api/suppliers
**Query params:** `page`, `limit`, `sortBy`, `order`, `category`, `riskLevel`, `tier`, `search`

**Response:**
```json
{
  "suppliers": [...],
  "total": 47,
  "page": 1,
  "totalPages": 3
}
```

### GET /api/suppliers/map
Returns minimal supplier data for map rendering (name, coordinates, riskScore, tier).

### GET /api/suppliers/:id
Returns full supplier with `recentAlerts` and `activeRiskEvents`.

### POST /api/suppliers
```json
{
  "name": "Surat Textiles Pvt Ltd",
  "tier": 1,
  "category": "Textile",
  "criticality": "high",
  "isSingleSource": true,
  "location": { "city": "Surat", "state": "Gujarat", "country": "IN" },
  "annualSpendINR": 4500000
}
```

### PUT /api/suppliers/:id
Partial update — send only changed fields.

### DELETE /api/suppliers/:id
Soft delete (sets `isActive: false`).

### GET /api/suppliers/:id/alternatives
Returns up to 5 lower-risk suppliers in the same category.

---

## Risk Events

### GET /api/risk-events
**Query:** `page`, `limit`, `severity`, `riskType`, `country`, `status`, `dateFrom`, `dateTo`

### GET /api/risk-events/my-network
Returns only events affecting the caller's supplier network.

### GET /api/risk-events/stats
Returns `{ totalActive, bySeverity, byType, last7Days }`.

### GET /api/risk-events/:id
Returns full event with populated `affectedSuppliers` and `sourceArticles`.

---

## Alerts

### GET /api/alerts
**Query:** `page`, `limit`, `status` (unread/read/resolved), `severity`

### GET /api/alerts/unread-count
Returns `{ count: 7 }`.

### GET /api/alerts/:id

### PATCH /api/alerts/:id/read
Marks alert as read.

### PATCH /api/alerts/:id/resolve
```json
{ "resolutionNote": "Contacted supplier, alternative arranged." }
```

---

## News

### GET /api/news
**Query:** `page`, `limit`, `riskType`, `isRelevant` (true/false), `dateFrom`

### GET /api/news/stats
Returns `{ today: { total, relevant, byType } }`.

---

## Dashboard

### GET /api/dashboard/overview
Returns all KPIs in a single call:
```json
{
  "supplierCount": 47,
  "highRiskSuppliers": 6,
  "activeRiskEvents": 12,
  "unreadAlerts": 3,
  "avgRiskScore": 42.3,
  "riskScoreTrend": [{ "date": "2025-06-01", "avgScore": 38.2 }],
  "topRisks": [...],
  "riskByType": { "natural_disaster": 4, "geopolitical": 3 },
  "suppliersByRiskLevel": { "critical": 2, "high": 4, "medium": 18, "low": 23 }
}
```

---

## Reports

### GET /api/reports
### GET /api/reports/latest
### POST /api/reports/generate
Generates a report for the current week.

---

## Internal Routes (X-Internal-Secret header required)

### POST /api/internal/articles/batch
Called by n8n. Queues articles for ML processing.
```json
{ "articles": [{ "url", "title", "content", "source", "publishedAt" }] }
```

### POST /api/internal/risk-events
Called by the news processor worker after ML pipeline output.

### POST /api/internal/suppliers/:id/risk-score
Called by FastAPI to push updated risk scores.

---

## FastAPI ML Service (Port 8000)

### GET /health
### POST /classify — `{ text, title }` → risk classification
### POST /ner — `{ text }` → named entities
### POST /embed — `{ texts: [...] }` → embeddings array
### POST /match — `{ event_embedding, supplier_embeddings, top_k }` → matched suppliers
### POST /score — supplier data → composite risk score
### POST /pipeline/process-article — full pipeline in one call

Full interactive docs: `http://localhost:8000/docs`
