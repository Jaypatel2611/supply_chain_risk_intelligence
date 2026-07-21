# SCRIP Label Schema v1.0

## Decision: Two-Stage Classifier

### Stage 1
**Model:** DistilBERT Binary Classifier

**Task:** Determine whether an article is related to a supply chain disruption.

- **0** → Not Relevant
- **1** → Relevant

### Stage 2
**Method:** Rule-Based Risk Type Assignment *(to be replaced with an ML model in a future version)*

### Rationale

A two-stage approach is chosen because it is:

- Simpler to implement
- Faster to train and evaluate
- Easier to debug
- Achievable before the **August 3** project deadline

---

# Label Fields

| Field | Type | Allowed Values | Purpose |
|--------|------|----------------|---------|
| **relevant** | Binary | `0`, `1` | Indicates whether the article is related to a supply chain disruption. |
| **risk_type** | Categorical | `port_congestion`, `natural_disaster`, `geopolitical`, `labor_strike`, `transport_delay`, `other` | Identifies the primary disruption category. |
| **severity** | Ordinal | `1`–`5` | Measures the overall impact of the disruption. |
| **confidence** | Float | `0.0`–`1.0` | Labeler's confidence in the assigned labels. Useful for quality assurance and future review. |

---

# Severity Scale

| Severity | Definition | Example |
|----------|------------|---------|
| **1 – Minor** | Minor mention with **no active disruption**. | "Supply chains mentioned during an earnings call." |
| **2 – Low** | Small, isolated incident with a quick resolution. | "Port temporarily closed for two hours due to maintenance." |
| **3 – Medium** | Regional disruption causing delays of several days. | "Port of Los Angeles reports a three-day backlog." |
| **4 – High** | Major route or port closure leading to weeks of disruption. | "A vessel blocks the Suez Canal." |
| **5 – Critical** | Global disruption causing widespread cascading supply chain failures. | "A major earthquake strikes a key manufacturing hub." |

---

# Example Labeled Record

```json
{
  "text": "Port of Los Angeles reports a three-day backlog after a crane malfunction...",
  "relevant": 1,
  "risk_type": "port_congestion",
  "severity": 3,
  "confidence": 0.90
}
```

---

# Annotation Instructions

Before beginning the labeling process:

1. Verify that the dataset file exists.
2. Read the dataset once to understand its overall content.
3. Carefully review the **Severity Scale** above.
4. Label each article consistently according to this schema.
5. If uncertain, assign the most appropriate label and lower the **confidence** score rather than skipping the article.

---

## Version

**Schema:** SCRIP Label Schema v1.0
**Classification Pipeline:** Two-Stage (DistilBERT → Rule-Based Risk Classification)
**Project:** Supply Chain Risk Intelligence Platform (SCRIP)