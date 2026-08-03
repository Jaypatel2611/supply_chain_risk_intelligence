# 🚀 SCRIP Backend Integration Guide & ML Handoff

**Author:** *[Your Name]*  
**Role:** ML Engineer  
**Date:** Aug 3, 2026  
**Status:** ✅ **ML Phase Complete** — Ready for Backend Pipeline Integration

---

# 📌 Overview

The Machine Learning phase of the **Supply Chain Risk Intelligence Platform (SCRIP)** has been completed.

The backend developer **does not need to train, evaluate, or modify the machine learning model**. The remaining work is to integrate the existing ML service into the backend pipeline.

---

# ✅ 1. ML Deliverables (Completed)

The following components have been successfully implemented and are production-ready.

## Data Ingestion & Cleaning

- ✅ Async news ingestion pipeline
- ✅ Pseudo-labeling completed
- ✅ Fuzzy deduplication completed
- ✅ Language quality filtering completed
- ✅ English-only dataset generated
- ✅ Clean MongoDB dataset ready for inference

---

## Custom DistilBERT Model

A custom **SCRIPClassifier** has been fine-tuned.

### Model Tasks

- Binary Relevance Classification (Relevant / Not Relevant)
- Multi-class Risk Type Classification

---

## Model Optimization

The trained model has been dynamically quantized.

| Metric | Value |
|---------|------:|
| Original Model Size | ~260 MB |
| Quantized Model Size | ~65 MB |
| Quantization | Dynamic INT8 |
| Average CPU Inference | ~0.15 seconds/article |

---

## FastAPI Deployment

The model is deployed through a singleton **SCRIPPredictor** class and exposed as a local FastAPI service.

---

## Rule-Based Guard

A keyword-based guard has been implemented to reduce false positives for the **natural_disaster** class during inference.

---

# 🌐 2. ML API Contract

The backend communicates with the ML model through a single REST endpoint.

## Endpoint

```http
POST http://localhost:8000/api/v1/models/predict
```

---

## Request

```json
{
  "text": "Port of Los Angeles reports 3-day backlog after crane malfunction."
}
```

---

## Successful Response (200 OK)

```json
{
  "success": true,
  "data": {
    "relevant": 1,
    "relevant_confidence": 0.965,
    "risk_type": "port_congestion",
    "risk_type_confidence": 0.5446,
    "method": "distilbert"
  },
  "timestamp": "2026-08-03T08:45:55.761322"
}
```

---

## Response Field Definitions

| Field | Description |
|------|-------------|
| `relevant` | `1` if the article represents a supply chain disruption, otherwise `0`. |
| `risk_type` | One of: `port_congestion`, `natural_disaster`, `geopolitical`, `labor_strike`, `transport_delay`, `other`. If `relevant = 0`, this will always be `other`. |
| `relevant_confidence` | Confidence score for relevance prediction. |
| `risk_type_confidence` | Confidence score for risk type prediction. |
| `method` | Classification method (`distilbert`). |

Backend may optionally filter predictions using confidence thresholds (e.g., create alerts only when confidence > 0.70).

---

# ⚙️ 3. Backend Integration Roadmap

The backend pipeline should follow the sequence below:

```text
Ingest
   ↓
Clean
   ↓
Normalize
   ↓
Call ML
   ↓
Extract Entities
   ↓
Calculate Severity
   ↓
Save to MongoDB
   ↓
Generate Risk Events
   ↓
Trigger Alerts
```

---

# Step 1 — Wire the Cron Ingestion Pipeline

Create a scheduled job (e.g., `node-cron`) that runs every few hours.

### Responsibilities

- Fetch articles from Event Registry / NewsAPI
- Strip HTML tags
- Save raw article into MongoDB

---

# Step 2 — Call the ML Classification API

Once the article has been stored:

- Combine:

```text
title + " " + content
```

- Send it to:

```http
POST /api/v1/models/predict
```

using **Axios**.

Update the MongoDB document with:

- `classification.relevant`
- `classification.risk_type`
- `classification.confidence`
- `processedAt`

---

# Step 3 — Named Entity Recognition (NER)

Only execute this step if:

```text
relevant == 1
```

### Objective

Extract:

- Locations
- Organizations

### Current Status

The **spaCy** model is already loaded in:

```text
ml-service/app/nlp/normalizer.py
```

### Backend Requirement

Expose (or request) a FastAPI endpoint:

```http
POST /api/v1/ner
```

The endpoint should:

Input:

```json
{
    "text": "..."
}
```

Output:

```json
{
    "locations": [...],
    "organizations": [...]
}
```

Store the extracted entities inside:

```text
news_articles.entities
```

---

# Step 4 — Rule-Based Severity Calculation

The ML model **does not predict severity**.

Severity must be calculated by the backend.

---

## Rule

If:

```text
relevant == 0
```

Then:

```text
severity = 0
```

Otherwise:

Assign a severity score (1–5) using keyword-based rules.

Example:

| Keywords | Severity |
|----------|----------|
| shutdown | 4 |
| closure | 4 |
| major delay | 4 |
| strike | configurable |
| blockade | configurable |

Store the result in:

```text
classification.severityScore
```

---

# Step 5 — Risk Event Creation & Alert Triggering

When:

```text
relevant == 1
```

and confidence exceeds a defined threshold (e.g., > 0.60):

### Existing Event

If a matching `risk_event` already exists:

- Append the article ID to:

```text
sourceArticleIds
```

---

### New Event

Otherwise:

Create a new `risk_event` document.

---

### Alert Generation

If the event affects a supplier contained in:

```text
suppliers
```

Then:

- Create an `alert` document
- Emit a **Socket.io** event to notify the frontend in real time

---

# 📂 4. Key File Locations

## Model Files

```
ml-service/models/checkpoints/best_model_quantized.pt
ml-service/models/checkpoints/label_map.json
```

---

## Inference Logic

```
ml-service/app/inference/predictor.py
```

Contains:

- Singleton predictor
- Rule-based guard
- Prediction logic

---

## FastAPI Route

```
ml-service/app/routers/models.py
```

Provides:

```
POST /api/v1/models/predict
```

---

## Database Schema

```
ml-service/app/database_setup.py
```

Contains MongoDB schema definitions and collection setup.

---

## Model Documentation

```
ml-service/models/MODEL_REGISTRY.md
```

Includes:

- Model metrics
- Performance
- Deployment details
- Known limitations

---

# ✅ Backend Integration Checklist

## Cron Pipeline

- [ ] Schedule article ingestion
- [ ] Clean HTML
- [ ] Save raw article

## ML Integration

- [ ] Call `/api/v1/models/predict`
- [ ] Store relevance
- [ ] Store risk type
- [ ] Store confidence
- [ ] Update `processedAt`

## Named Entity Recognition

- [ ] Expose or integrate `/api/v1/ner`
- [ ] Save locations
- [ ] Save organizations

## Severity

- [ ] Implement keyword-based severity rules
- [ ] Store `classification.severityScore`

## Risk Events

- [ ] Merge into existing events
- [ ] Create new events when required

## Alerts

- [ ] Generate alert documents
- [ ] Emit Socket.io notifications

---

# 🎯 Current Project Status

✅ ML pipeline completed

The machine learning service is fully implemented, evaluated, optimized, and deployed locally. The remaining work is focused on integrating the backend pipeline with the existing FastAPI inference service and connecting downstream components such as entity extraction, severity calculation, risk event generation, and real-time alerts.