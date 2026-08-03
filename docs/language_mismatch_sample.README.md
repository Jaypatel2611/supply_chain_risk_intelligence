# language_mismatch_sample.json

## Purpose

A diagnostic sample of GDELT Supply Chain Event records where the detected language is **not English**. Used to audit language quality in the pipeline — these records represent content that may be irrelevant, mislabeled, or require filtering/translation before training.

---

## Schema

Each record is a JSON object with the following fields:

| Field | Type | Description |
|---|---|---|
| `_id` | string | MongoDB ObjectId of the source document |
| `title` | string | Always `"GDELT Supply Chain Event"` in this sample |
| `detected_language` | string | ISO 639-1 language code detected by the language classifier |
| `content_preview` | string | First ~150 characters of the article body |

---

## Language Distribution (this sample, 48 records)

| Code | Language | Count |
|---|---|---|
| `es` | Spanish | 13 |
| `uk` | Ukrainian | 6 |
| `ru` | Russian | 6 |
| `el` | Greek | 5 |
| `fr` | French | 3 |
| `no` | Norwegian | 2 |
| `bg` | Bulgarian | 2 |
| `ar` | Arabic | 1 |
| `bn` | Bengali | 1 |
| `ca` | Catalan | 1 |
| `cs` | Czech | 1 |
| `de` | German | 1 |
| `hr` | Croatian | 1 |
| `id` | Indonesian | 1 |
| `it` | Italian | 1 |
| `lt` | Lithuanian | 1 |
| `mk` | Macedonian | 1 |
| `pt` | Portuguese | 1 |
| `ro` | Romanian | 1 |
| `sq` | Albanian | 1 |
| `tr` | Turkish | 1 |

---

## Content Observations

- **Spanish** articles are the largest group, sourced from Latin American and Spanish outlets (Dominican Republic, Mexico, Argentina, Peru, Spain).
- **Ukrainian / Russian** articles are geopolitically focused — war coverage, sanctions, and energy topics that GDELT tagged as supply-chain-relevant.
- **Greek** articles include a mix of agricultural protests and entertainment portals — potential noise.
- Several records contain **boilerplate / navigation text** rather than article content (e.g., the Norwegian and some Spanish entries), suggesting scraping quality issues upstream.
- The **Portuguese** entry (`6a636cc57ceeb0c1165cfb72`) discusses Japan-China tensions with supply chain relevance — a candidate for translation rather than discard.

---

## Typical Use

```python
# Load the sample
import json

with open("datasets/processed/language_mismatch_sample.json") as f:
    records = json.load(f)

# Filter to a specific language
ukrainian = [r for r in records if r["detected_language"] == "uk"]

# Get all IDs for bulk DB operations
ids = [r["_id"] for r in records]
```

---

## Related Files

| File | Relationship |
|---|---|
| `non_english_ids.json` | Full list of non-English document IDs (this file is a human-readable sample) |
| `labeling_batch1.json` / `labeled_batch1.json` | English records selected for annotation |
| `gdelt_training_ready.csv` | Downstream training set — non-English records should be excluded from here |
| `ml-service/scripts/check_language_quality.py` | Script that generated / inspects this sample |

---

## Notes

- Language codes follow **ISO 639-1** (2-letter). `uk` = Ukrainian, not to be confused with United Kingdom.
- Records in this file are **not included** in training batches by default — see `check_language_quality.py` for filtering logic.
- If a non-English article is supply-chain-relevant and high quality, it can be routed to translation before labeling.
