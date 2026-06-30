import asyncio
from app.pipelines.news_ingestion import ingest_news

asyncio.run(
    ingest_news()
)