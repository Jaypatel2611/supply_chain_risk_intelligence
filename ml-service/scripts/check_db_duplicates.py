# ml-service/scripts/check_db_duplicates.py
import asyncio
import json
import sys
from pathlib import Path
from difflib import SequenceMatcher

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT / "ml-service"))
from app.database import news_articles

OUTPUT_FILE = PROJECT_ROOT / "datasets" / "processed" / "db_duplicate_ids.json"
SIMILARITY_THRESHOLD = 0.85
CONTENT_PREFIX_LEN = 300   # compare only the first N chars of content — enough to
                           # catch syndicated/re-published articles without doing
                           # a full-body comparison on every pair
WINDOW = 15                # only compare each doc against the next N sorted neighbors


async def check_duplicates():
    print("Pulling content from MongoDB (active, English only)...")
    cursor = news_articles.find(
        {"is_active": True, "language": "eng"},
        {"content": 1, "_id": 1}
    )
    docs = await cursor.to_list(length=None)
    print(f"Loaded {len(docs)} documents. Comparing content (this takes a bit)...")

    # NOTE: title field is NOT reliable for dedup — GDELT-sourced rows all share
    # the literal placeholder "GDELT Supply Chain Event" (see clean_events.py),
    # which caused every GDELT article to false-match every other GDELT article
    # regardless of actual content. Content is always populated and discriminates
    # correctly, so we sort/compare on that instead.

    # Sort by content prefix so near-duplicates land close together — lets us
    # skip most of the O(n^2) pairs instead of comparing everything against
    # everything.
    docs.sort(key=lambda d: (d.get("content") or "")[:CONTENT_PREFIX_LEN].lower())

    duplicate_ids = set()
    kept_count = 0

    for i in range(len(docs)):
        id_i = str(docs[i]["_id"])
        if id_i in duplicate_ids:
            continue
        text_i = (docs[i].get("content") or "")[:CONTENT_PREFIX_LEN].lower().strip()
        if not text_i:
            continue

        kept_count += 1
        for j in range(i + 1, min(i + 1 + WINDOW, len(docs))):
            id_j = str(docs[j]["_id"])
            if id_j in duplicate_ids:
                continue
            text_j = (docs[j].get("content") or "")[:CONTENT_PREFIX_LEN].lower().strip()
            if not text_j:
                continue

            ratio = SequenceMatcher(None, text_i, text_j).ratio()
            if ratio >= SIMILARITY_THRESHOLD:
                duplicate_ids.add(id_j)  # keep the first, mark the rest as dupes

    print(f"\n✅ Unique articles (by content): {kept_count}")
    print(f"🗑️  Duplicate articles flagged: {len(duplicate_ids)}")
    print(f"   Total: {len(docs)}")

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(list(duplicate_ids), f, indent=2)
    print(f"\n✅ Saved duplicate id list to {OUTPUT_FILE}")


if __name__ == "__main__":
    asyncio.run(check_duplicates())