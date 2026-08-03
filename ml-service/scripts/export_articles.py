# ml-service/scripts/export_articles.py
import asyncio
import json
import hashlib
from datetime import datetime
import sys
from pathlib import Path
from difflib import SequenceMatcher
from langdetect import detect, LangDetectException

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT / "ml-service"))
from app.database import news_articles

OUTPUT_FILE = PROJECT_ROOT / "datasets" / "processed" / "labeling_batch_source.json"

def is_english(text):
    if not text or len(text) < 50:
        return False
    try:
        return detect(text[:500]) == 'en'
    except LangDetectException:
        return False

def normalize_title(title):
    """Normalize title for comparison: lowercase, strip whitespace, remove common suffixes."""
    t = title.lower().strip()
    # Remove common outlet suffixes like "- AOL", "| Chattanooga Times Free Press"
    for sep in [' - ', ' | ', ' – ']:
        if sep in t:
            t = t.split(sep)[0].strip()
    return t

def is_title_duplicate(title, seen_titles, threshold=0.85):
    """Check if title is >85% similar to any already-seen title."""
    normalized = normalize_title(title)
    for seen in seen_titles:
        similarity = SequenceMatcher(None, normalized, seen).ratio()
        if similarity >= threshold:
            return True
    return False

async def export_articles():
    print("Exporting English articles for labeling...")
    cursor = news_articles.find(
        {
            "language": "eng",
            "content": {"$exists": True, "$ne": None, "$ne": ""},
            "is_active": True,
        },
        {
            "title": 1,
            "content": 1,
            "url": 1,
            "publishedAt": 1,
            "ruleFilter.score": 1,
            "_id": 1,
        },
    )
    articles = await cursor.to_list(length=None)
    print(f"Pulled {len(articles)} articles. Filtering for English and deduplicating...")

    seen_titles = []
    unique_articles = []
    duplicates_removed = 0

    for a in articles:
        title = a.get("title", "")
        content = a.get("content", "")

        if not is_english(title) or not is_english(content):
            continue

        # FUZZY TITLE MATCHING — catches syndicated near-duplicates
        if is_title_duplicate(title, seen_titles):
            duplicates_removed += 1
            continue

        seen_titles.append(normalize_title(title))
        a["_id"] = str(a["_id"])
        pub_date = a.get("publishedAt")
        a["publishedAt"] = pub_date.isoformat() if isinstance(pub_date, datetime) else str(pub_date)
        a["rule_filter_score"] = a.get("ruleFilter", {}).get("score", 0)
        if "ruleFilter" in a:
            del a["ruleFilter"]
        unique_articles.append(a)

    print(f"Duplicates removed (fuzzy title match): {duplicates_removed}")
    print(f"Unique English articles: {len(unique_articles)}")

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(unique_articles, f, indent=2, ensure_ascii=False)
    print(f"Saved to {OUTPUT_FILE}")

if __name__ == "__main__":
    asyncio.run(export_articles())