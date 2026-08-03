# ml-service/scripts/deduplicate_dataset.py
import json
import hashlib
from pathlib import Path

# Dynamic Pathing
PROJECT_ROOT = Path(__file__).resolve().parents[2]
INPUT_FILE = PROJECT_ROOT / "datasets" / "processed" / "labeling_batch_source.json"

def deduplicate():
    if not INPUT_FILE.exists():
        print(f"❌ Error: {INPUT_FILE.name} not found. Please run export_articles.py first.")
        return

    print(f"Loading data from: {INPUT_FILE}")
    with open(INPUT_FILE, "r", encoding="utf-8") as f:
        articles = json.load(f)

    print(f"Original article count: {len(articles)}")

    seen_hashes = set()
    unique_articles = []
    duplicates_removed = 0

    for article in articles:
        # Combine title and content to create a unique fingerprint
        text = (article.get("title", "") + " " + article.get("content", "")).strip()
        
        # Generate SHA-256 hash of the text
        text_hash = hashlib.sha256(text.encode('utf-8')).hexdigest()

        if text_hash not in seen_hashes:
            seen_hashes.add(text_hash)
            unique_articles.append(article)
        else:
            duplicates_removed += 1

    print(f"Duplicates removed: {duplicates_removed}")
    print(f"Unique article count: {len(unique_articles)}")

    # Overwrite the original file with the clean data
    with open(INPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(unique_articles, f, indent=2, ensure_ascii=False)
        
    print(f"✅ Saved cleaned dataset to {INPUT_FILE}")

if __name__ == "__main__":
    deduplicate()