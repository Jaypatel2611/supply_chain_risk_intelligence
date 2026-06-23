# SCRIP — Local Development Setup Guide

Complete step-by-step instructions to get all services running on your local machine.

## Prerequisites

| Tool | Version | Check |
|---|---|---|
| Node.js | v20+ | `node --version` |
| npm | v10+ | `npm --version` |
| Python | 3.11+ | `python --version` |
| pip | 23+ | `pip --version` |
| Git | Any | `git --version` |
| Docker | Any (Week 4+) | `docker --version` |

---

## Step 1: Clone and configure

```bash
git clone https://github.com/YOUR_USERNAME/scrip.git
cd scrip

# Copy all .env files
cp client/.env.example client/.env
cp server/.env.example server/.env
cp ml-service/.env.example ml-service/.env
```

**Fill in these values before continuing:**

`server/.env`:
- `MONGODB_URI` — MongoDB Atlas connection string (see Step 2)
- `JWT_SECRET` — Run: `node -e "console.log(require('crypto').randomBytes(64).toString('hex'))"`
- `REDIS_URL` — Upstash Redis URL (see Step 3)
- `INTERNAL_SECRET` — Any random 32+ char string

`ml-service/.env`:
- `MONGODB_URI` — Same as server
- `INTERNAL_SECRET` — Same as server

---

## Step 2: MongoDB Atlas Setup

1. Go to [https://cloud.mongodb.com](https://cloud.mongodb.com)
2. Create a free **M0 cluster** (free forever)
3. Create a **Database User**: username `scrip_user`, save the password
4. Add **Network Access**: IP `0.0.0.0/0` (allow all — fine for development)
5. Click **Connect** → **Connect your application** → copy the connection string
6. Replace `<password>` with your actual password
7. Paste into `server/.env` and `ml-service/.env` as `MONGODB_URI`

---

## Step 3: Upstash Redis Setup (for Bull job queue)

1. Go to [https://console.upstash.com](https://console.upstash.com)
2. Create a free **Redis database** (region: pick closest)
3. Copy the **Redis URL** (format: `rediss://default:password@host:port`)
4. Paste into `server/.env` as `REDIS_URL`

---

## Step 4: Start the Node.js Backend

```bash
cd server
npm install
npm run dev
```

Expected output:
```
✅ SCRIP server running on port 5000 [development]
   API: http://localhost:5000/api
   Health: http://localhost:5000/ping
MongoDB connected: cluster0.xxxxx.mongodb.net
Redis connected.
News processor worker started (concurrency: 3)
```

Verify: `curl http://localhost:5000/ping`

---

## Step 5: Start the FastAPI ML Service

```bash
cd ml-service

# Windows
python -m venv venv
venv\Scripts\activate

# Mac/Linux
python3 -m venv venv
source venv/bin/activate

pip install -r requirements.txt
python -m spacy download en_core_web_sm

uvicorn app.main:app --reload --port 8000
```

Expected output:
```
🚀 SCRIP ML Service starting...
  ✓ spaCy model loaded: en_core_web_sm
  ✓ Sentence transformer loaded: all-MiniLM-L6-v2
✅ All ML models loaded.
```

Verify: `curl http://localhost:8000/health`
API docs: `http://localhost:8000/docs`

> **Note:** First startup downloads the `all-MiniLM-L6-v2` model (~90MB). This may take a minute.

---

## Step 6: Start the React Frontend

```bash
cd client
npm install
npm run dev
```

Open: `http://localhost:5173`

---

## Step 7: Seed the Database

With all services running, seed initial data:

```bash
cd server
node ../datasets/seed/seed_suppliers.js
node ../datasets/seed/seed_news.js
node ../datasets/seed/seed_risk_events.js
```

---

## Step 8: Start n8n (Optional — Week 2+)

```bash
docker run -it --rm \
  -p 5678:5678 \
  -v n8n_data:/home/node/.n8n \
  -e N8N_HOST=0.0.0.0 \
  n8nio/n8n
```

Open: `http://localhost:5678`
Import workflows from `n8n/workflows/`

---

## Step 9: Verify Everything Works

Run the smoke test:
```bash
chmod +x scripts/test_api.sh
./scripts/test_api.sh
```

Or run the ML service test:
```bash
python scripts/test_nlp_pipeline.py
```

---

## Quick Terminal Reference

| Terminal | Command | URL |
|---|---|---|
| 1 — Frontend | `cd client && npm run dev` | http://localhost:5173 |
| 2 — Backend | `cd server && npm run dev` | http://localhost:5000 |
| 3 — ML | `cd ml-service && uvicorn app.main:app --reload --port 8000` | http://localhost:8000 |
| 4 — n8n | `docker run -p 5678:5678 n8nio/n8n` | http://localhost:5678 |

---

## Common Issues

**MongoDB connection refused:**
- Check that your IP is whitelisted in Atlas Network Access
- Verify the connection string has the correct password

**Redis connection refused:**
- Ensure Upstash Redis URL uses `rediss://` (TLS) not `redis://`

**spaCy model not found:**
```bash
python -m spacy download en_core_web_sm
```

**Sentence transformer download hangs:**
- Models download from HuggingFace on first run. Check your internet connection.
- If behind a proxy, set `HF_DATASETS_OFFLINE=1` and pre-download manually.

**Port already in use:**
```bash
# Windows — find and kill process on port 5000
netstat -ano | findstr :5000
taskkill /PID <PID> /F
```
