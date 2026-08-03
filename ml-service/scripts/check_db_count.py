# ml-service/scripts/check_db_counts.py
import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app.database import news_articles

async def check_counts():
    print("Checking actual document counts in MongoDB...\n")
    
    total = await news_articles.count_documents({"is_active": True})
    print(f"Total active articles: {total}")
    
    high_score = await news_articles.count_documents({"ruleFilter.score": {"$gte": 5}})
    print(f"Articles with rule_filter_score >= 5: {high_score}")
    
    categories = {
        "port_congestion": "port|berth|backlog|container|customs",
        "natural_disaster": "earthquake|flood|hurricane|wildfire|storm|typhoon",
        "geopolitical": "sanction|tariff|war|embargo|trade war|conflict",
        "labor_strike": "strike|union|walkout|labor dispute",
        "transport_delay": "rail|truck|freight|airline|flight delay|border crossing"
    }
    
    print("\n--- Keyword Distribution ---")
    for risk_type, regex in categories.items():
        query = {
            "is_active": True,
            "content": {"$regex": regex, "$options": "i"}
        }
        count = await news_articles.count_documents(query)
        print(f"{risk_type}: {count} articles matched")

if __name__ == "__main__":
    asyncio.run(check_counts())