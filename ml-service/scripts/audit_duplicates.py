# ml-service/scripts/audit_duplicates.py
import asyncio
import json
import random
import sys
from pathlib import Path
from difflib import SequenceMatcher

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT / "ml-service"))
from app.database import news_articles

DUPLICATE_IDS_FILE = PROJECT_ROOT / "datasets" / "processed" / "db_duplicate_ids.json"
SAMPLE_SIZE = 25
CONTENT_PREFIX_LEN = 300   # must match the value used in check_db_duplicates.py


async def audit():
    with open(DUPLICATE_IDS_FILE, "r", encoding="utf-8") as f:
        dup_ids = set(json.load(f))

    print(f"Loaded {len(dup_ids)} flagged duplicate ids. Sampling {SAMPLE_SIZE} for manual check...\n")

    # NOTE: audits against content, not title — title is unreliable (GDELT rows
    # all share the literal placeholder "GDELT Supply Chain Event"), so auditing
    # on title would just re-confirm the same false match, not catch it.
    cursor = news_articles.find(
        {"is_active": True, "language": "eng"},
        {"title": 1, "content": 1, "_id": 1}
    )
    docs = await cursor.to_list(length=None)
    docs.sort(key=lambda d: (d.get("content") or "")[:CONTENT_PREFIX_LEN].lower())

    id_to_doc = {
        str(d["_id"]): {
            "title": d.get("title") or "",
            "content_prefix": (d.get("content") or "")[:CONTENT_PREFIX_LEN]
        }
        for d in docs
    }

    sample_ids = random.sample(list(dup_ids), min(SAMPLE_SIZE, len(dup_ids)))

    for dup_id in sample_ids:
        dup = id_to_doc.get(dup_id)
        if not dup:
            print(f"FLAGGED id={dup_id} — not found in current doc set, skipping")
            print("-" * 80)
            continue

        dup_text = dup["content_prefix"].lower()

        # find the closest content-matching neighbor NOT in dup_ids
        # (i.e. its likely "original" that it was flagged against)
        best_match_id, best_ratio = None, 0
        for other_id, other in id_to_doc.items():
            if other_id == dup_id or other_id in dup_ids:
                continue
            ratio = SequenceMatcher(None, dup_text, other["content_prefix"].lower()).ratio()
            if ratio > best_ratio:
                best_ratio, best_match_id = ratio, other_id

        match = id_to_doc.get(best_match_id, {"title": "??? none found", "content_prefix": ""})

        print(f"FLAGGED TITLE   : {dup['title']}")
        print(f"FLAGGED CONTENT : {dup_text[:150]}...")
        print(f"MATCHED TITLE   : {match['title']}")
        print(f"MATCHED CONTENT : {match['content_prefix'][:150].lower()}...")
        print(f"RATIO           : {best_ratio:.2f}")
        print("-" * 80)


if __name__ == "__main__":
    asyncio.run(audit())