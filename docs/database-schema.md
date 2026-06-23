# SCRIP — Database Schema

Database: `scrip_db` (MongoDB Atlas)

---

## Collections

| Collection | Purpose | Primary Index |
|---|---|---|
| `users` | Authentication, user profiles | `{ email: 1 }` unique |
| `organizations` | Tenant grouping for all data | `{ _id: 1 }` |
| `suppliers` | Supplier master data + risk scores | `{ organizationId: 1, riskScore.current: -1 }` |
| `news_articles` | Ingested + classified news | `{ urlHash: 1 }` unique |
| `risk_events` | Detected supply chain risk events | `{ status: 1, createdAt: -1 }` |
| `alerts` | In-app notifications per org | `{ organizationId: 1, status: 1, createdAt: -1 }` |
| `executive_reports` | Weekly risk summaries | `{ organizationId: 1, weekStart: -1 }` |

---

## Multi-tenancy Pattern

Every document owned by an organization includes `organizationId: ObjectId`. Every query that reads tenant data filters by `organizationId: req.user.organizationId`. Never expose cross-org data.

---

## Risk Score Architecture

Supplier risk score is stored on the `suppliers` collection as:
```json
{
  "riskScore": {
    "current": 74.2,
    "previous": 58.0,
    "trend": "increasing",
    "components": {
      "geographic": 60,
      "performance": 48.6,
      "news": 80,
      "concentration": 90
    },
    "calculatedAt": "2025-06-22T06:00:00Z"
  }
}
```

Weight breakdown (calculated by FastAPI):
- Geographic: 25%
- Performance: 25%
- News/Events: 35%
- Concentration: 15%

---

## GeoJSON for Map Queries

Supplier coordinates follow GeoJSON format:
```json
{
  "coordinates": {
    "type": "Point",
    "coordinates": [72.8311, 21.1702]
  }
}
```
Order is `[longitude, latitude]` — GeoJSON standard. The `2dsphere` index enables proximity queries.

---

## Embedding Storage

Supplier profile embeddings (384-dimensional Sentence-BERT vectors) are stored as a flat array:
```json
{ "embedding": [0.023, -0.112, 0.445, ...] }
```
The `embedding` field is excluded from default queries (`select: false`) to keep normal queries fast. Only retrieved explicitly for ML matching.
