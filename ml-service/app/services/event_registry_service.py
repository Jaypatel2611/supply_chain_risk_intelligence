from eventregistry import *
import os
from pathlib import Path
from dotenv import load_dotenv

env_path = Path(__file__).resolve().parents[2] / ".env"

load_dotenv(env_path)

er = EventRegistry(
    apiKey=os.getenv("EVENT_REGISTRY_API")
)

async def fetch_latest_news():
    keywords = QueryItems.OR([
        "supply chain",
        "logistics",
        "shipping",
        "port",
        "strike",
        "flood",
        "earthquake",
        "sanctions"
    ])

    query = QueryArticlesIter(keywords=keywords, lang="eng")

    articles = list(
        query.execQuery(er, sortBy="date", sortByAsc=False, maxItems=10)
    )

    return articles