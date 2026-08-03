# ml-service/scripts/pseudo_label.py
import asyncio
import json
import sys
from pathlib import Path
from bson import ObjectId
from language_policy import classify_language_ids

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT / "ml-service"))
from app.database import news_articles

OUTPUT_FILE = PROJECT_ROOT / "datasets" / "processed" / "training_data_pseudo4.json"
MANUAL_LABELS_FILE = PROJECT_ROOT / "datasets" / "processed" / "labeling_batch1.json"
DB_DUPLICATE_FILE = PROJECT_ROOT / "datasets" / "processed" / "db_duplicate_ids.json"

# FIX: Added raw strings and word boundaries to prevent substring false positives
SUPPLY_CHAIN_CONTEXT = r"\b(port|container|shipping|freight|factory|manufacturing|cargo|logistics|rail|truck|export|import|trade)\b|supply chain"

CATEGORIES = {
    "port_congestion": r"\b(port|berth|backlog|container|customs)\b",
    "natural_disaster": r"\b(earthquake|flood|hurricane|wildfire|storm|typhoon)\b",
    "geopolitical": r"\b(sanction|tariff|war|embargo|conflict)\b|trade war",
    "labor_strike": r"\b(strike|union|walkout)\b|labor dispute",
    "transport_delay": r"\b(rail|truck|freight|airline|border crossing)\b|flight delay"
}

def load_exclusion_ids():
    """Load manual labels AND DB duplicate IDs to exclude them from pseudo-labeling."""
    seen_ids = set()
    
    # 1. Load Manual Labels
    if MANUAL_LABELS_FILE.exists():
        with open(MANUAL_LABELS_FILE, "r", encoding="utf-8") as f:
            manual_data = json.load(f)
            for item in manual_data:
                art_id = item.get("article_id") or item.get("_id")
                if art_id:
                    seen_ids.add(str(art_id).strip())
        print(f"Loaded {len(seen_ids)} manual labels to exclude.")
    else:
        print("⚠ Warning: labeled_batch1.json not found.")
        
    # 2. Load DB Duplicates
    if DB_DUPLICATE_FILE.exists():
        with open(DB_DUPLICATE_FILE, "r", encoding="utf-8") as f:
            dupe_ids = json.load(f)
            initial_count = len(seen_ids)
            for art_id in dupe_ids:
                seen_ids.add(str(art_id).strip())
            print(f"Loaded {len(dupe_ids)} DB duplicate IDs to exclude. Total exclusions: {len(seen_ids)}")
    else:
        print("⚠ Warning: db_duplicate_ids.json not found. Run check_db_duplicates.py first.")

    return seen_ids

NON_ENGLISH_FILE = PROJECT_ROOT / "datasets" / "processed" / "non_english_ids.json"


def load_language_exclusions():
    if not NON_ENGLISH_FILE.exists():
        print(f"⚠ Warning: {NON_ENGLISH_FILE.name} not found. Proceeding without language exclusion.")
        return set(), set()

    with open(NON_ENGLISH_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)

    lang_map = data.get("mismatched_langs", {})
    exclude_ids, translate_ids = classify_language_ids(lang_map)

    print(f"Loaded {len(lang_map)} non-English ids "
          f"({len(exclude_ids)} excluded, {len(translate_ids)} queued for translation).")
    return exclude_ids, translate_ids

def load_non_english_ids():
    if not NON_ENGLISH_FILE.exists():
        print(f"⚠ Warning: {NON_ENGLISH_FILE.name} not found. Proceeding without language exclusion.")
        return set()
    with open(NON_ENGLISH_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
    ids = set(data.get("mismatched_ids", []))
    print(f"Loaded {len(ids)} non-English ids to exclude.")
    return ids

async def generate_pseudo_labels():
    print("Generating pseudo-labels from MongoDB...")
    
    seen_ids = load_exclusion_ids()
    seen_ids.update(load_non_english_ids())
    print(f"Starting with {len(seen_ids)} article IDs already excluded.")
    training_data = []
    positive_ids = set()

    # Load language exclusion IDs
    lang_exclude_ids, lang_translate_ids = load_language_exclusions()
    seen_ids.update(lang_exclude_ids)

    # Translation queue sits ready but unused until a translator exists —
    # doesn't block or change anything today.
    if lang_translate_ids:
        TRANSLATE_QUEUE_FILE = PROJECT_ROOT / "datasets" / "processed" / "translation_queue.json"
        with open(TRANSLATE_QUEUE_FILE, "w", encoding="utf-8") as f:
            json.dump(list(lang_translate_ids), f, indent=2)
    
    # 1. Get POSITIVE examples (Relevant = 1)
    for risk_type, regex in CATEGORIES.items():
        query = {
            "is_active": True,
            "language": "eng",
            "$and": [
                {"content": {"$regex": regex, "$options": "i"}},
                {"$or": [
                    {"content": {"$regex": SUPPLY_CHAIN_CONTEXT, "$options": "i"}},
                    {"title": {"$regex": SUPPLY_CHAIN_CONTEXT, "$options": "i"}}
                ]}
            ]
        }
        
        pipeline = [
            {"$match": query},
            {"$sample": {"size": 500}}
        ]
        
        cursor = news_articles.aggregate(pipeline)
        articles = await cursor.to_list(length=500)
        
        count = 0
        for a in articles:
            art_id_str = str(a["_id"])
            if art_id_str in seen_ids:
                continue
            
            seen_ids.add(art_id_str)
            positive_ids.add(art_id_str)
            training_data.append({
                "article_id": art_id_str,
                "text": a.get("title", "") + " " + a.get("content", ""),
                "relevant": 1,
                "risk_type": risk_type,
                "severity": 0,
                "confidence": 0.75
            })
            count += 1
        print(f"  Pulled {count} for {risk_type}")

    # 2. Get NEGATIVE examples (Relevant = 0)
    valid_excluded_ids = [ObjectId(pid) for pid in seen_ids if ObjectId.is_valid(pid)]
    
    neg_query = {
        "is_active": True,
        "language": "eng",
        "_id": {"$nin": valid_excluded_ids}
    }
    
    neg_pipeline = [
        {"$match": neg_query},
        {"$sample": {"size": 1000}}
    ]
    
    neg_cursor = news_articles.aggregate(neg_pipeline)
    neg_articles = await neg_cursor.to_list(length=1000)
    
    count = 0
    for a in neg_articles:
        art_id_str = str(a["_id"])
        if art_id_str in seen_ids:
            continue
            
        seen_ids.add(art_id_str)
        training_data.append({
            "article_id": art_id_str,
            "text": a.get("title", "") + " " + a.get("content", ""),
            "relevant": 0,
            "risk_type": "other",
            "severity": 0,
            "confidence": 0.75
        })
        count += 1
    print(f"  Pulled {count} for other (negatives)")

    # 3. Save to JSON
    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(training_data, f, indent=2)
        
    print(f"\n✅ Pseudo-labeling complete! Saved {len(training_data)} rows to {OUTPUT_FILE}")

if __name__ == "__main__":
    asyncio.run(generate_pseudo_labels())