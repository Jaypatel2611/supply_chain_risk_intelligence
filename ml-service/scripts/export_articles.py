# ml-service/scripts/export_articles.py
import asyncio
import json
from datetime import datetime
import sys
from pathlib import Path

# Dynamic Pathing
PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT / "ml-service"))

from app.database import news_articles

# Output to the processed datasets folder
OUTPUT_FILE = PROJECT_ROOT / "datasets" / "processed" / "labeling_batch_source.json"

async def export_articles():
    print("Exporting articles for labeling...")
    
    # Query all English articles that have actual content text
    # Removed the 4-week cutoff so we get the historical GDELT data
    cursor = news_articles.find(
        {
            "language": "eng",
            "content": {"$exists": True, "$ne": None, "$ne": ""},
            "is_active": True
        },
        {
            "title": 1, 
            "content": 1, 
            "url": 1, 
            "publishedAt": 1, 
            "ruleFilter.score": 1, 
            "_id": 1
        }
    )
    
    articles = await cursor.to_list(length=None)
    print(f"Pulled {len(articles)} articles")

    # Safe JSON serialization
    for a in articles:
        a["_id"] = str(a["_id"])
        
        # Handle datetime serialization safely
        pub_date = a.get("publishedAt")
        if isinstance(pub_date, datetime):
            a["publishedAt"] = pub_date.isoformat()
        else:
            a["publishedAt"] = str(pub_date)
            
        # Flatten ruleFilter.score for the labeling script
        a["rule_filter_score"] = a.get("ruleFilter", {}).get("score", 0)
        # Clean up the nested dict to keep the JSON clean
        if "ruleFilter" in a:
            del a["ruleFilter"]

    # Ensure output directory exists
    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(articles, f, indent=2, ensure_ascii=False)
        
    print(f"✅ Saved to {OUTPUT_FILE}")

if __name__ == "__main__":
    asyncio.run(export_articles())