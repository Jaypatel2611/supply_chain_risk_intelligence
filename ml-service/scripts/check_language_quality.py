# ml-service/scripts/check_language_quality.py
import asyncio
import json
import sys
from pathlib import Path
from langdetect import detect, LangDetectException, DetectorFactory

# langdetect gives non-deterministic results on short/ambiguous text unless seeded
DetectorFactory.seed = 0

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT / "ml-service"))
from app.database import news_articles

OUTPUT_FILE = PROJECT_ROOT / "datasets" / "processed" / "non_english_ids.json"
SAMPLE_LOG_FILE = PROJECT_ROOT / "datasets" / "processed" / "language_mismatch_sample.json"

CONTENT_CHECK_LEN = 500   # how much content to feed langdetect — enough to be
                          # reliable, short enough to be fast across 6k rows
MIN_CONTENT_LEN = 50      # below this, langdetect is unreliable — flag separately


def detect_lang(text):
    """Returns detected lang code, or None if detection fails/text too short."""
    if not text or len(text.strip()) < MIN_CONTENT_LEN:
        return None
    try:
        return detect(text[:CONTENT_CHECK_LEN])
    except LangDetectException:
        return None


async def check_language_quality():
    print("Pulling docs tagged language='eng' from MongoDB...")
    cursor = news_articles.find(
        {"is_active": True, "language": "eng"},
        {"title": 1, "content": 1, "_id": 1}
    )
    docs = await cursor.to_list(length=None)
    print(f"Loaded {len(docs)} docs tagged as English. Running langdetect...\n")

    mismatched_ids = []
    mismatched_langs = {}   # Used when translation logic is ready was: mismatched_ids = []
    unreliable_ids = []      # content too short/empty to trust either way
    mismatch_samples = []    # small human-readable log for spot-checking
    checked = 0

    for doc in docs:
        content = doc.get("content", "") or ""
        detected = detect_lang(content)
        checked += 1

        if detected is None:
            unreliable_ids.append(str(doc["_id"]))
            mismatched_langs[str(doc["_id"])] = detected    # Used when translation logic is ready
            continue

        if detected != "en":
            mismatched_ids.append(str(doc["_id"]))
            if len(mismatch_samples) < 50:  # keep a readable sample, not all of them
                mismatch_samples.append({
                    "_id": str(doc["_id"]),
                    "title": doc.get("title", ""),
                    "detected_language": detected,
                    "content_preview": content[:150]
                })

        if checked % 1000 == 0:
            print(f"  ...checked {checked}/{len(docs)}")

    print(f"\n✅ Checked: {checked}")
    print(f"✅ Confirmed English: {checked - len(mismatched_ids) - len(unreliable_ids)}")
    print(f"🚩 Mismatched (tagged 'eng', detected otherwise): {len(mismatched_ids)}")
    print(f"⚠️  Unreliable (too short/empty to detect): {len(unreliable_ids)}")

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump({
            "mismatched_ids": mismatched_ids,
            "mismatched_langs": mismatched_langs,     # Used when translation logic is ready
            "unreliable_ids": unreliable_ids
        }, f, indent=2)
    print(f"\n✅ Saved exclusion candidate ids to {OUTPUT_FILE}")

    with open(SAMPLE_LOG_FILE, "w", encoding="utf-8") as f:
        json.dump(mismatch_samples, f, indent=2, ensure_ascii=False)
    print(f"✅ Saved {len(mismatch_samples)} readable mismatch samples to {SAMPLE_LOG_FILE}")


if __name__ == "__main__":
    asyncio.run(check_language_quality())