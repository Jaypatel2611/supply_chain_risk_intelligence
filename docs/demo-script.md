# SCRIP — Demo Script

Step-by-step walkthrough for a 10-minute project presentation.

---

## Before the Demo (Pre-setup)

1. Seed the database: `node datasets/seed/seed_suppliers.js && node datasets/seed/seed_news.js && node datasets/seed/seed_risk_events.js`
2. Start all 3 services (client, server, ml-service)
3. Open browser at `http://localhost:5173` — incognito mode recommended
4. Open a second tab at `http://localhost:8000/docs`

---

## Demo Flow

### 1. Registration & Login (1 min)

- Open `http://localhost:5173`
- Click **Register your organization**
- Fill in: Name `Demo User`, Email `demo@acme.com`, Password, Org `Acme Manufacturing`
- After redirect, **log in** with those credentials
- **Point out:** Token stored in memory, refresh token in httpOnly cookie (show DevTools → Application → Cookies)

---

### 2. Dashboard (2 min)

- Show the KPI cards: supplier count, high risk count, active events, unread alerts
- Show the **Risk Score Trend** chart — explain it shows portfolio risk over 30 days
- Show **Suppliers by Risk Level** donut chart
- Show **Top Active Risks** panel — click one to navigate to Risk Feed
- **Talking point:** "This is the executive view — one screen tells you the health of your entire supply chain."

---

### 3. Supplier Management (2 min)

- Navigate to **Suppliers**
- Show the **table view** — sortable, filterable, risk score column with trend arrow
- Toggle to **Map view** — show India map with color-coded supplier pins
  - Red = critical, orange = high, yellow = medium, green = low
- Click **Add Supplier** — fill in a new supplier, submit
- Watch it appear in the table immediately
- Click a supplier name — show the **Detail page** tabs:
  - Overview: performance metrics, certifications
  - Risk: gauge + component breakdown bars
  - Alternatives: lower-risk suppliers in same category

---

### 4. ML Service Demo (2 min)

- Switch to the `http://localhost:8000/docs` tab
- Open **POST /classify** → Try it out
- Paste: `"Flood warning for Surat GIDC industrial estate as Tapi river levels rise"`
- Hit Execute — show response: `isRelevant: true, riskType: natural_disaster, severityScore: 72`
- Open **POST /ner** → paste same text → show extracted location `Surat`, industry `textile`
- **Talking point:** "This is the intelligence layer. Every news article gets classified and entities extracted automatically every 4 hours."

---

### 5. Risk Feed (1 min)

- Navigate to **Risk Feed**
- Show active events with severity badges
- Click a card — show the right-side drawer with affected suppliers
- Filter by `natural_disaster` — show only disaster events

---

### 6. Real-time Alerts (1 min)

- Navigate to **Alert Center**
- Show unread alerts with severity badges and suggested actions
- Click **Mark read** on one
- Click **Resolve** on another
- **Talking point:** "Alerts are pushed in real-time via WebSocket — no polling required."

---

### 7. News Monitor (30 sec)

- Navigate to **News**
- Show processed articles with risk type badges and extracted entities
- **Talking point:** "Every article that flows through the system is stored here with full classification metadata."

---

### 8. Executive Reports (30 sec)

- Navigate to **Reports**
- Click **Generate This Week** — watch the report appear
- Show the summary: supplier count, avg risk score, risk score change, narrative text
- **Talking point:** "One click generates a weekly brief ready to share with management."

---

## Anticipated Questions

**Q: How does the risk score work?**
A: Weighted formula — geographic risk (25%), supplier performance (25%), news event severity (35%), single-source concentration (15%). Calculated by the Python ML service.

**Q: How is news ingested?**
A: n8n workflow runs every 4 hours, fetches from NewsAPI, sends to the Node.js server which queues articles in Bull (Redis). Workers call the FastAPI pipeline: classify → NER → embed → match suppliers → update scores → fire alerts.

**Q: Is this real-time?**
A: Alerts are real-time via Socket.io. Risk scores update as news events arrive. The news fetch schedule is configurable (default 4 hours).

**Q: Why Python + Node.js?**
A: Node.js for high-throughput API and WebSocket handling. Python for NLP — the ecosystem (spaCy, sentence-transformers, scikit-learn) is far better than the JS alternatives for ML tasks.

**Q: Can this scale?**
A: Yes — MongoDB Atlas scales horizontally. Bull queue handles async ML processing. The architecture is microservice-based and can be deployed to Kubernetes.
