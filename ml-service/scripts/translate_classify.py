# ml-service/scripts/translate_classify.py
import json
import os
import sys
import time
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from bson import ObjectId

PROJECT_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(PROJECT_ROOT / "ml-service" / ".env")

sys.path.insert(0, str(PROJECT_ROOT / "ml-service"))
from app.database import news_articles

from google import genai

GEMINI_KEY = os.getenv("GEMINI_API_KEY")
client = genai.Client(api_key=GEMINI_KEY)

QUEUE_FILE = PROJECT_ROOT / "datasets" / "processed" / "non_english_ids.json"
OUTPUT_FILE = PROJECT_ROOT / "datasets" / "processed" / "translated_labeled.json"

# FIX 2: Initialize existing as an empty list to prevent NameError
existing = []
if OUTPUT_FILE.exists():
    with open(OUTPUT_FILE, "r", encoding="utf-8") as f:
        existing = json.load(f)
    print(f"Already translated: {len(existing)}")

MIN_TRANSLATIONS = len(existing) if OUTPUT_FILE.exists() else 0
MAX_TRANSLATIONS = 500 
BATCH_SIZE = 15 
MAX_RETRIES = 8  

LABELING_RULES = """
You are a Supply Chain Risk Analyst. I will provide you with {batch_size} non-English news articles.
For EACH article, translate it to English, then label it for a supply chain risk classification dataset.

Rules:
relevant (0 or 1): 1 = actual/imminent supply chain disruption (goods, shipping, logistics, manufacturing). 0 = unrelated.
risk_type (pick ONE): port_congestion | natural_disaster | geopolitical | labor_strike | transport_delay | other
severity (1-5, use 0 if relevant=0): 1=minor, 2=localized, 3=regional/week delay, 4=major/multi-week, 5=severe/systemic
confidence (0.0-1.0): your certainty.

Input Format:
Article ID: <id1>
Content: <content1>

Article ID: <id2>
Content: <content2>
...

Output ONLY a valid JSON array containing exactly {batch_size} objects, with no extra text or markdown:
[
  {{"article_id": "<id1>", "translated_text": "...", "relevant": 0, "risk_type": "...", "severity": 0, "confidence": 0.0}},
  {{"article_id": "<id2>", "translated_text": "...", "relevant": 0, "risk_type": "...", "severity": 0, "confidence": 0.0}}
]
"""

async def fetch_articles_async(queue_ids):
    """Fetch article content from MongoDB (Asynchronous)."""
    cursor = news_articles.find(
        {"_id": {"$in": [ObjectId(i) for i in queue_ids]}},
        {"content": 1, "_id": 1}
    )
    docs = await cursor.to_list(length=None)
    return {str(d["_id"]): d.get("content", "") for d in docs}

def process_batch_with_backoff(batch_items):
    """Process a batch with exponential backoff on 429 errors."""
    prompt_intro = LABELING_RULES.format(batch_size=len(batch_items))
    article_texts = []
    
    for art_id, content in batch_items:
        article_texts.append(f"Article ID: {art_id}\nContent: {content[:1500]}")
        
    prompt = f"{prompt_intro}\n\n{'-'*40}\n\n" + "\n\n".join(article_texts)
    
    for attempt in range(MAX_RETRIES):
        try:
            response = client.models.generate_content(
                model="gemini-3.5-flash-lite",  # FIX 1: Use a valid, existing model name
                contents=prompt
            )
            text = response.text.strip()

            if text.startswith("```json"):
                text = text[7:]

            if text.endswith("```"):
                text = text[:-3]

            text = text.strip()
            if not text.startswith("[") or not text.endswith("]"):
                raise ValueError("Invalid JSON format: not an array")
            
            results = json.loads(text)
            
            formatted = []
            for res in results:
                if "translated_text" in res:
                    res["text"] = res.pop("translated_text")
                    res["source"] = "translated_llm"
                    formatted.append(res)
            return formatted
            
        except Exception as e:
            err = str(e)

            if "GenerateRequestsPerDayPerProjectPerModel-FreeTier" in err:
                print("\nDaily quota reached.")
                return None
            elif "429" in err:
                wait = min(60, 2 ** attempt)
                print(f"Waiting {wait}s...")
                time.sleep(wait)
            else:
                print(f"  ⚠ Batch failed (non-retryable): {e}")
                return []
                
    print(f"  ❌ Batch failed after {MAX_RETRIES} retries.")
    return []

def main():
    if not QUEUE_FILE.exists():
        print(f"❌ Error: {QUEUE_FILE.name} not found.")
        return

    with open(QUEUE_FILE, "r", encoding="utf-8") as f:
        queue_data = json.load(f)

    if isinstance(queue_data, dict) and "mismatched_ids" in queue_data:
        queue_ids = queue_data["mismatched_ids"]
    else:
        queue_ids = queue_data

    queue_ids = queue_ids[MIN_TRANSLATIONS:MAX_TRANSLATIONS]
    print(f"Loaded {len(queue_ids)} articles. Processing in batches of {BATCH_SIZE}...")

    articles_map = asyncio.run(fetch_articles_async(queue_ids))

    results = existing.copy() if OUTPUT_FILE.exists() else []
    batches = [queue_ids[i:i + BATCH_SIZE] for i in range(0, len(queue_ids), BATCH_SIZE)]
    
    for i, batch_ids in enumerate(batches):
        batch_items = [(aid, articles_map.get(aid, "")) for aid in batch_ids if articles_map.get(aid, "") and len(articles_map.get(aid, "")) >= 50]
        if not batch_items:
            continue
            
        batch_results = process_batch_with_backoff(batch_items)

        if batch_results is None:
            break
            
        results.extend(batch_results)
        
        processed_count = min((i + 1) * BATCH_SIZE, len(queue_ids))
        print(f"  ...processed ~{processed_count}/{len(queue_ids)} articles")
        
        with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
            json.dump(results, f, indent=2, ensure_ascii=False)
            
        time.sleep(1)

    print(f"\n✅ Done. Saved {len(results)} translated+labeled rows to {OUTPUT_FILE}")

if __name__ == "__main__":
    main()