# SCRIP — Maritime Intelligence MVP Specification
## Supply Chain Risk Intelligence Platform
### Module: Demo-Scale Marine Tracking & Visualization

---

## 1. Objective
To provide a visually impressive, real-time maritime tracking overlay for the SCRIP frontend without introducing database bloat, stream processing bottlenecks, or infrastructure collapse. The module will rely on the NLP pipeline for actual disruption intelligence while using live AIS data purely for real-time UI visualization of a single, high-value geopolitical chokepoint.

---

## 2. The NLP-First Risk Strategy
Instead of calculating complex mathematical congestion indexes from raw ship coordinates, SCRIP will derive maritime risk from global news.

* **The Mechanism:** The existing Event Registry + spaCy NER pipeline will monitor for terms like "Port of Rotterdam", "Red Sea", "Suez Canal", combined with risk keywords like "strike", "congestion", "blockade", or "attack"[cite: 1, 4].
* **The Output:** When a maritime disruption is detected in the news, it becomes a standard `risk_event` in MongoDB.
* **The Advantage:** Zero heavy data engineering required. The system leverages the AI pipeline you are already building.

---

## 3. Real-Time Visualization (The "Wow" Factor)
To satisfy the requirement for real-time maritime monitoring during the project demo, we will implement a restricted, lightweight AIS WebSocket stream.

### 3.1 Constraints
* **Scope:** Track vessels in **ONE** critical bounding box only (e.g., The Red Sea / Bab-el-Mandeb Strait).
* **Vessel Types:** Filter for Cargo (Type 70-79) and Tanker (Type 80-89) vessels only.
* **History:** Absolutely **NO** historical data will be stored. The database will only hold the current state of the ships.

### 3.2 Data Flow Architecture
1. **Connection:** Node.js backend establishes a WebSocket connection to AISStream.io.
2. **Filter:** Backend ignores all messages outside the target bounding box and target vessel types.
3. **Database Write:** Backend performs an `Upsert` (Update or Insert) on the MongoDB `current_vessels` collection, keyed by the vessel's MMSI.
4. **Client Read:** The React frontend polls the Node.js API (or listens via Socket.io) every 5-10 seconds to fetch the `current_vessels` collection.
5. **Render:** React-Leaflet plots the coordinates as moving icons on the map.

---

## 4. Database Schema
Create a new, highly restricted collection in MongoDB.

**Collection:** `current_vessels`
**Index:** `{ "mmsi": 1 }` (Unique)
**TTL Index:** `{ "lastUpdated": 1 }` (Set to expire after 3600 seconds — if a ship drops off AIS, it auto-deletes from the map).

```json
{
  "mmsi": 235113000,
  "name": "EVER GIVEN",
  "type": "Cargo",
  "location": {
    "type": "Point",
    "coordinates": [32.5802, 29.9251] 
  },
  "speed": 14.5,
  "heading": 180,
  "destination": "ROTTERDAM",
  "lastUpdated": "2025-10-24T14:32:00Z"
}
```

## 5. UI / Frontend Integration
The maritime tracking will exist as a toggleable overlay on the main Dashboard or Risk Map[cite: 1].

Leaflet Map Layer: Add a "Maritime Traffic (Red Sea)" toggle switch.

Markers: Use **react-leaflet** to plot custom ship icons based on the coordinates in the **current_vessels** collection[cite: 1].

Interactivity: Clicking a ship shows a simple tooltip: Name, Speed, Destination.

Risk Overlay: If the NLP pipeline detects a **risk_event** in the Red Sea, a large red "Risk Zone" circle (GDACS style) is rendered over the live ship traffic[cite: 4].

---

## 6. Explicit Exclusions (Do Not Build for MVP)
To ensure project completion within the 8-week timeline[cite: 2], the following features from the original enterprise specification are explicitly excluded:

❌ Global Coverage: Unfiltered global AIS data will crash the free-tier infrastructure.
❌ Time-Series Metric Computation: No calculating 5-minute averages, port congestion indexes, or queue lengths.
❌ Machine Learning on AIS Data: No route deviation detection or anomaly detection models.
❌ Apache Kafka / Flink: No heavy stream-processing frameworks.

---

## 7. Development Steps

### 1. Create a free AISStream.io account and generate an API key.
### 2. Define the exact Latitude/Longitude bounding box for the Red Sea.
### 3. Build a simple Node.js WebSocket client that listens to the stream.
### 4. Implement the MongoDB **UpdateOne(upsert=True)** logic.
### 5. Create a **GET /api/marine/vessels** endpoint.
### 6. Add the fetch and render logic to the React-Leaflet map component[cite: 1].