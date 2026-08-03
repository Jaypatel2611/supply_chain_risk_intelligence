# SCRIP_Full_Execution_Guide_Jul22_Aug3

# SCRIP — Full Team Execution Guide (Jul 22 → Aug 3)

### Picks up where Jul 19-21 left off. All three roles, day by day.

---

## Where Things Actually Stand (Jul 21 EOD)

**AI/ML (ahead of original plan, more rigorous):**
- 90 manually labeled articles (ground truth)
- Dedup fixed (content-based, not the broken title field) — 400 real duplicates removed
- Language quality fixed — 3,376 non-English articles correctly excluded (55.8% of corpus was mistagged)
- Pseudo-labels LLM-verified: 261 relevant / 1,467 not-relevant, real distribution:
- `geopolitical`: 82, `transport_delay`: 64 → **enough volume for DistilBERT multiclass**
- `labor_strike`: 11, `natural_disaster`: 5, `port_congestion`: 1 → **too thin, falls back to rule-based tagging**
- Architecture locked: **two-stage model** — DistilBERT does binary relevance + multiclass for the 2 well-populated categories; regex/rule-based handles the 3 thin categories as a post-processing tag, not ML output
- Translation (Gemini API) — built as optional rescue path, not started, P2 if time allows

**Backend (from Jul 19-21 tasks, assumed on track):** auth, events, risk-scores, alerts APIs functional.
**Frontend (from Jul 19-21 tasks, assumed on track):** routing, auth wired, protected routes, dashboard/events shells built.

---

## Mon Jul 22

### 🧠 AI/ML

- **Task 1:** Spot-check the 98 “relevant=1, risk_type=other” rows (flagged earlier as schema-breaking volume). Decide: keep as `other`, reassign to existing category, or — only if an obvious 6th pattern emerges in 5+ rows — note as a documented limitation, don’t add a new category this late.
- **Task 2:** Update `merge_and_split.py` — stratify key only on ML-target classes (`relevant` + `geopolitical`/`transport_delay`/other-relevant), not on the 3 thin categories (they’re not part of the ML head anymore).
- **Task 3:** Run merge: 90 manual + 261 LLM-verified relevant + a downsampled negative set (~350-400, not all 1,467 — keep roughly balanced per the locked 3-step imbalance fix).
- **Output:** `train_data.json`, `test_data.json` ready.
- **Watch:** don’t skip the downsample on negatives — 1,467 negatives vs ~350 positives is still a 4:1 imbalance even after “fixing” it once with weights; better to cut volume than lean entirely on `class_weight` to do all the work.

### 🎨 Frontend

- **Task 1:** Dashboard overview wired to mock JSON matching `/dashboard/overview` envelope shape (real wiring comes Jul 27).
- **Task 2:** Suppliers list/detail page shells (mirroring events page pattern from Jul 21).
- **Watch:** keep mock JSON shape identical to backend’s actual envelope (`{success, data, meta, timestamp}`) — swapping mock→real later should be a one-line change, not a rewrite.

### ⚙️ Backend

- **Task 1:** `/suppliers` (GET), `/suppliers/:id` (GET), `/suppliers/:id/risk` — same CRUD-lite pattern as events.
- **Task 2:** `/health`, `/metrics` — confirm these actually respond (per earlier known issue: `main.py` had commented-out router setup in ml-service; confirm Node side isn’t inheriting a similar gap).
- **Watch:** reuse the `_baseFields.js` audit-field pattern for Supplier model — don’t hand-roll fields again.

---

## Tue Jul 23

### 🧠 AI/ML

- **Task 1:** Write the PyTorch `Dataset` class wrapping `train_data.json`/`test_data.json`. Tokenize with DistilBERT tokenizer, max_length ~256-512 depending on article length distribution (check average token count first, don’t guess).
- **Task 2:** Implement the 3-step imbalance fix for real: `class_weight` (compute via sklearn `compute_class_weight`, don’t hand-pick 5.0 — derive from actual class counts), `WeightedRandomSampler` for the DataLoader.
- **Task 3:** Sanity training run — 1-2 epochs, just confirm loss decreases and nothing crashes. Not the real run.
- **Output:** Dataset class + sanity-checked training loop.
- **Watch:** tokenization bugs (label encoding mismatches, wrong max_length truncating mid-sentence on longer articles) are the #1 first-run failure — budget debugging time, don’t expect first run clean.

### 🎨 Frontend

- **Task 1:** Events list page — wire filtering/sorting UI against the now-real `/events` endpoint (backend’s been up since Jul 21).
- **Task 2:** Error boundaries + toast notification pattern established (reusable component, not per-page).
- **Watch:** this is the first real (non-mock) API integration — expect to hit envelope-shape mismatches, that’s normal, not a sign something’s broken.

### ⚙️ Backend

- **Task 1:** `/risk-scores` (GET), `/risk-scores/:id` (GET) — link to Event model (per Jul 22 roadmap task, may already be partially done).
- **Task 2:** `/alerts` (GET), `/alerts/:id/acknowledge`, `/alerts/:id/resolve` — status transition logic (open → acknowledged → resolved).
- **Watch:** confirm `risk_type` enum values in the Event schema still match your AI/ML label schema exactly — this was flagged as a cross-team risk back on Jul 21, re-confirm nothing drifted.

---

## Wed Jul 24

### 🧠 AI/ML

- **Task 1:** Full training run — proper epochs, early stopping on validation loss.
- **Task 2:** Evaluate: precision/recall/F1/confusion matrix per class. Expect `geopolitical`/`transport_delay` to perform reasonably; binary relevance should be the strongest signal (most data).
- **Task 3:** Record metrics + model version + dataset version + git commit hash in a model registry doc (per your ML-versioning plan from Day 1).
- **Output:** Trained checkpoint + eval report.
- **Watch:** if F1 is weak on `transport_delay` (only 64 examples), don’t panic-tune — this is documented, expected, and still an improvement over “no ML classifier at all.” Note it as a known limitation, move on.

### 🎨 Frontend

- **Task 1:** Alerts page — wired to real `/alerts`, acknowledge/resolve buttons functional.
- **Task 2:** Loading skeletons for all data-fetching pages (dashboard, events, alerts).
- **Watch:** confirm optimistic UI updates (acknowledge button should update instantly, not wait for round-trip) don’t desync from actual server state if the request fails — needs a rollback path.

### ⚙️ Backend

- **Task 1:** Confirm `/health`, `/metrics` fully wired (carried from Jul 22 if not done).
- **Task 2:** Start `/suppliers/:id/alternatives` (P1, present per docs) — supplier recommendation logic, rule-based for now (not ML — that’s a P3/future feature per your feature registry).
- **Watch:** don’t confuse this with the “AI Supply Chain Builder” / “Intelligent Alternate Supplier Recommendation” P3 features from your feature registry — this is the basic documented endpoint, keep it simple.

---

## Thu Jul 25

### 🧠 AI/ML

- **Task 1:** Wrap trained model in FastAPI `/models/predict` endpoint. Load model once at startup (module-level, not per-request) — measure cold-start time now, matters for cron timing later.
- **Task 2:** Write the rule-based fallback tagger for the 3 thin categories (`port_congestion`, `natural_disaster`, `labor_strike`) — same regex dict from `pseudo_label.py`/`clean_events.py`’s CAMEO mapping, applied as post-processing after DistilBERT’s binary relevance call.
- **Task 3:** Combine into one inference function: DistilBERT → relevant? → if yes, DistilBERT risk_type (geopolitical/transport_delay/other) OR rule-based tag (if keywords match one of the 3 thin categories more strongly) — decide a simple precedence rule (e.g., rule-based tag wins if it fires with high keyword density, otherwise trust DistilBERT’s “other”).
- **Output:** `/models/predict` live, returns combined ML+rule-based classification.
- **Watch:** this precedence logic is a real design decision, not busywork — document it clearly, evaluators will ask “why two systems,” have a one-paragraph answer ready (data volume constraint, documented tradeoff).

### 🎨 Frontend

- **Task 1:** Event detail page — risk score, severity, explain panel UI.
- **Task 2:** Search bar UI (backend endpoint lands tomorrow, build against mock today).
- **Watch:** explain panel should show confidence + which system produced the label (ML vs rule-based) if you want that transparency — nice evaluator-facing touch, not required.

### ⚙️ Backend

- **Task 1:** `/events/:id/explain` — surface model confidence + matched keywords/entities (P0, documented requirement).
- **Task 2:** Alert auto-creation logic — trigger when risk score crosses threshold (threshold value comes from AI/ML’s eval-informed decision, sync today).
- **Watch:** this is a cross-team sync point — backend needs AI/ML’s chosen confidence threshold (from eval metrics) before wiring the trigger correctly.

---

## Fri Jul 26 — Cross-Team Sync Day (Highest Risk)

### 🧠 AI/ML

- **Task 1:** Support the pipeline wiring below — be available, this is the riskiest integration day of the sprint.
- **Task 2:** If time allows and pipeline wiring goes smoothly: start Gemini translation rescue for the 3 thin categories (P2, only if ahead of schedule — do not let this delay pipeline wiring).

### 🎨 Frontend

- **Task 1:** Dashboard overview switched from mock to real `/dashboard/overview`.
- **Task 2:** Support/wait — today’s critical path is backend+ML integration, frontend continues on schedule but isn’t the bottleneck.

### ⚙️ Backend

- **Task 1 (all-day, highest complexity):** Wire full risk pipeline end-to-end — cron ingestion → clean → normalize → call `/models/predict` → entity extraction → risk severity calc → write Event + RiskScore to DB.
- **Watch:** per original roadmap flag — this is the single most complex integration point in the whole project. Nothing else heavy scheduled today for a reason. Confirm one real article flows end-to-end into a risk-scored DB record before calling today done.

---

## Sat Jul 27 — Buffer Day

- **All roles:** Close any gaps from Jul 22-26. If ahead: AI/ML can push translation rescue further; backend can start `/search`; frontend can start analytics charts.
- **Completion criteria:** every P0 item from your priority list is functionally working (even if rough), pipeline produces at least a handful of real risk-scored events in the DB.

---

## Sun Jul 28

### 🧠 AI/ML

- **Task 1:** Active-learning pass — pull lowest-confidence real predictions from the now-live pipeline, spot-check/relabel ~30-50. Note for future retrain (optional, not required before Aug 3).
- **Task 2:** Finalize model registry doc — version, metrics, dataset version, artifact path, known limitations (thin categories, severity out of scope, non-English handling).

### 🎨 Frontend

- **Task 1:** Search results page wired to real `/search`.
- **Task 2:** Analytics charts (Recharts) wired to `/dashboard/analytics`.

### ⚙️ Backend

- **Task 1:** `/search` (basic text/field search over events).
- **Task 2:** `/dashboard/analytics`.

---

## Mon Jul 29

### 🧠 AI/ML

- Support role — validate real pipeline output data quality, spot-check a sample of DB-stored predictions against source articles.

### 🎨 Frontend

- **Task 1:** Datasets/Models admin pages — list views, trigger buttons (validate/balance/split, train/evaluate/predict).

### ⚙️ Backend

- **Task 1:** Wire `/datasets`, `/models` GET endpoints to real stored metadata.
- **Task 2:** Full regression pass — confirm all previously-written tests still green.

---

## Tue Jul 30

### 🧠 AI/ML

- Support role — assist with export data validation (spot-check exported CSV/PDF matches DB).

### 🎨 Frontend

- **Task 1:** Reports page, export buttons (CSV/PDF).

### ⚙️ Backend

- **Task 1:** `/reports/export`, `/export/csv`, `/export/pdf`.

---

## Wed Jul 31 — Buffer Day

- **All roles:** Close Week 2 gaps. Re-run full pipeline once with fresh data to confirm stability. No new features today.

---

## Thu Aug 1 / Fri Aug 2 — Hardening (Not Features)

### 🧠 AI/ML

- Freeze the model checkpoint used for the submission demo. Re-run final eval, confirm numbers are stable (not from a stale/overwritten checkpoint).
- Write the “known limitations” section of the final report — thin categories, severity out of scope, non-English handling, translation status.

### 🎨 Frontend

- Error boundaries, empty states, responsive check across all pages.

### ⚙️ Backend

- Input validation everywhere, consistent error envelope check across all routes.

### All roles

- Full click-through test of every page. README finalized (setup, architecture diagram, known limitations). No new scope today — only fix what’s broken.

---

## Sat Aug 3 — Submission Day

- Final smoke test, freeze code, prepare demo script, submit.

---

## Standing Cross-Team Watch Items (apply every day, not just once)

1. **`risk_type` enum values** must stay identical across: AI/ML label schema, Backend Event model, Frontend display logic. Any drift breaks the pipeline silently. Confirm at every sync point, not just once.
2. **Confidence/severity fields** — pseudo/rule-based rows have placeholder values (`confidence: 0.75` flat, `severity: 0`). Don’t let frontend display these as if they were real precision numbers — label them appropriately in the UI (e.g., “estimated” vs “model-scored”).
3. **Two-stage architecture is a documented tradeoff, not a hidden gap** — if an evaluator asks why 3 categories are rule-based instead of ML, the answer is ready: data volume constraint, explicitly decided, documented in model registry.