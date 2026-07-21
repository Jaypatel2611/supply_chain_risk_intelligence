# ml-service/scripts/backfill_labor.py
import asyncio
import hashlib
import os
import re
from datetime import datetime, timezone
from pymongo import UpdateOne
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dotenv import load_dotenv
load_dotenv(Path(__file__).resolve().parents[1] / ".env")

from app.database import news_articles

async def backfill_labor():
    print("Initializing Event Registry for Labor Strike backfill...")
    try:
        from eventregistry import EventRegistry, QueryArticlesIter
    except ImportError:
        print("❌ Error: 'eventregistry' package not installed.")
        return

    api_key = os.getenv("EVENT_REGISTRY_API")
    if not api_key:
        print("❌ Error: EVENT_REGISTRY_API missing in .env")
        return

    er = EventRegistry(apiKey=api_key)
    
    print("Fetching up to 500 labor strike articles...")
    q = QueryArticlesIter(
        keywords="labor strike", 
        lang="eng"
    )
    
    articles = list(q.execQuery(er, sortBy="date", sortByAsc=False, maxItems=500))
    
    if not articles:
        print("❌ Event Registry returned 0 articles for 'labor strike'.")
        print("Trying broader query: 'strike'...")
        q = QueryArticlesIter(keywords="strike", lang="eng")
        articles = q.execQuery(er, sortBy="date", sortByAsc=False, maxItems=500)
        
    print(f"Event Registry returned {len(articles)} articles. Running quality checks...")
    
    operations = []
    now = datetime.now(timezone.utc)
    skipped = 0
    
    supply_chain_regex = re.compile(r'(port|factory|warehouse|logistics|supply chain|rail|shipping|truck|manufacturing|union|worker)', re.IGNORECASE)
    
    for article in articles:
        url = article.get("url", "")
        title = article.get("title", "No Title")
        content = article.get("body", "")
        
        if not url or not content or len(content) < 200:
            skipped += 1
            continue

        if not supply_chain_regex.search(title + " " + content):
            skipped += 1
            continue

        # Parse publish date from Event Registry, fallback to now
        pub_date_str = article.get("dateTime", "")
        try:
            pub_date = datetime.fromisoformat(pub_date_str.replace("Z", "+00:00"))
        except Exception:
            pub_date = now

        url_hash = hashlib.sha256(url.encode()).hexdigest()

        document = {
            "url": url,
            "urlHash": url_hash,
            "title": title,
            "content": content[:5000],
            "source": "EventRegistry",
            "source_api": "event_registry",
            "source_type": "news",
            "publishedAt": pub_date,
            "publishedDate": pub_date.strftime("%Y-%m-%d"),
            "publishedYear": pub_date.year,
            "publishedMonth": pub_date.month,
            "publishedDay": pub_date.day,
            "ingestedAt": now,
            "processedAt": None,
            "language": "eng",
            "sentiment": article.get("sentiment", 0.0),
            "eventUri": article.get("uri"),
            "entities": {"locations": [], "organizations": [], "commodities": [], "industries": []},
            "ruleFilter": {
                "score": 5,
                "matched": [{"category": "labor", "keyword": "strike", "matchSource": "manual_backfill"}],
                "isCritical": True
            },
            "classification": {
                "isRelevant": True, 
                "riskType": "labor_strike", 
                "severityScore": 0, 
                "confidence": 0.0, 
                "method": "rule_based"
            },
            "status": {
                "current": "RAW",
                "history": [
                    {"stage": "FETCHED", "timestamp": now, "details": "Fetched from Event Registry"},
                    {"stage": "RAW", "timestamp": now, "details": "Stored in MongoDB"}
                ]
            },
            "created_at": now, 
            "updated_at": now,
            "created_by": "labor_backfill_quality", 
            "updated_by": "labor_backfill_quality",
            "deleted_at": None, 
            "is_active": True, 
            "version": 1
        }
        operations.append(UpdateOne({"urlHash": url_hash}, {"$setOnInsert": document}, upsert=True))

    if operations:
        result = await news_articles.bulk_write(operations, ordered=False)
        print(f"\n✅ Successfully injected {result.upserted_count} high-quality Labor Strike articles!")
        print(f"⚠️ Skipped {skipped} low-quality/irrelevant articles during quality control.")
    else:
        print("❌ Still no articles passed the quality checks.")

if __name__ == "__main__":
    asyncio.run(backfill_labor())