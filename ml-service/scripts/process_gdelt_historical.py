# ml-service/scripts/process_gdelt_historical.py
import asyncio
import aiohttp
from bs4 import BeautifulSoup
import pandas as pd
import hashlib
from datetime import datetime, timezone
from pymongo import UpdateOne
import sys
from pathlib import Path

# Dynamic Pathing
PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT / "ml-service"))

from app.database import news_articles
# REMOVED: from app.pipelines.relevance_filter import is_supply_chain_relevant

# File Paths
CSV_FILE = PROJECT_ROOT / "datasets" / "processed" / "gdelt_training_ready.csv"

def parse_gdelt_date(sqldate):
    """Convert GDELT YYYYMMDD to datetime object."""
    try:
        return datetime.strptime(str(int(sqldate)), "%Y%m%d").replace(tzinfo=timezone.utc)
    except Exception:
        return None

async def scrape_gdelt_urls(session, url):
    """Asynchronously scrapes text from GDELT URLs."""
    try:
        headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}
        async with session.get(url, timeout=10, headers=headers) as response:
            if response.status == 200:
                html = await response.text()
                soup = BeautifulSoup(html, "html.parser")
                paragraphs = soup.find_all("p")
                text = " ".join([p.get_text() for p in paragraphs])
                return text[:5000] if len(text) > 50 else None
    except Exception:
        return None
    return None

async def fetch_all_urls(df_chunk):
    """Phase 1: Fetch all HTML concurrently without blocking the event loop."""
    async with aiohttp.ClientSession() as session:
        tasks = [scrape_gdelt_urls(session, str(row['SourceURL'])) for _, row in df_chunk.iterrows()]
        return await asyncio.gather(*tasks)

async def process_nlp_and_db(df_chunk, texts):
    """Phase 2: Async DB upserts using CSV's pre-calculated risk_type."""
    operations = []
    
    for index, (_, row) in enumerate(df_chunk.iterrows()):
        content = texts[index]
        if not content or len(content) < 50:
            continue 
            
        title = str(row.get('Title', 'Unknown Title'))
        url = str(row['SourceURL'])
        url_hash = hashlib.sha256(url.encode()).hexdigest()
        
        # Read risk_type directly from the CSV (No spaCy needed!)
        risk_type = str(row.get('risk_type', 'unknown'))
        
        published_at = parse_gdelt_date(row.get('SQLDATE'))
        if not published_at:
            continue 
            
        now = datetime.now(timezone.utc)
        
        document = {
            "url": url,
            "urlHash": url_hash,
            "title": title,
            "content": content,
            "source": "GDELT",
            "source_api": "gdelt",
            "source_type": "news",
            "publishedAt": published_at,
            "publishedDate": published_at.strftime("%Y-%m-%d"),
            "publishedYear": published_at.year,
            "publishedMonth": published_at.month,
            "publishedDay": published_at.day,
            "ingestedAt": now,
            "processedAt": None,
            "language": "eng",
            "sentiment": 0.0,
            "eventUri": None,
            "entities": {"locations": [], "organizations": [], "commodities": [], "industries": []},
            "ruleFilter": {
                "score": 10, 
                "matched": [{"category": "cameo", "keyword": risk_type, "matchSource": "csv_mapping"}],
                "isCritical": True if risk_type in ["natural_disaster", "geopolitical", "labor_strike"] else False,
                "filteredOutReason": None
            },
            "classification": {
                "isRelevant": True,
                "riskType": risk_type,
                "severityScore": 0,
                "confidence": 1.0,
                "method": "cameo_rule_based"
            },
            "status": {
                "current": "RAW",
                "history": [
                    {"stage": "FETCHED", "timestamp": now, "details": "Scraped from GDELT URL"},
                    {"stage": "RAW", "timestamp": now, "details": "Stored in MongoDB"}
                ]
            },
            "created_at": now,
            "updated_at": now,
            "created_by": "gdelt_backfill_script",
            "updated_by": "gdelt_backfill_script",
            "deleted_at": None,
            "is_active": True,
            "version": 1
        }

        operations.append(
            UpdateOne(
                {"urlHash": url_hash}, 
                {"$setOnInsert": document}, 
                upsert=True
            )
        )

    if operations:
        # FIX: Added 'await' because Motor (async MongoDB) returns a coroutine
        result = await news_articles.bulk_write(operations, ordered=False)
        print(f"✅ Upserted {result.upserted_count} new GDELT articles.")

async def main():
    print(f"Loading GDELT CSV from: {CSV_FILE}")
    if not CSV_FILE.exists():
        print(f"❌ Error: {CSV_FILE.name} not found. Please run clean_events.py first.")
        return
        
    df = pd.read_csv(CSV_FILE)
    print(f"Found {len(df)} URLs to scrape. Starting async fetch...")
    
    batch_size = 50
    for i in range(0, len(df), batch_size):
        chunk = df.iloc[i:i+batch_size]
        print(f"Processing rows {i} to {i+len(chunk)}...")
        
        # 1. Fetch concurrently (Async)
        texts = await fetch_all_urls(chunk)
        
        # 2. Process NLP + DB (Async, safely decoupled from network I/O)
        # FIX: Added 'await' here too
        await process_nlp_and_db(chunk, texts)
        
        await asyncio.sleep(1) # Be polite to servers

    print("\n🚀 GDELT Historical Ingestion Complete.")

if __name__ == "__main__":
    asyncio.run(main())