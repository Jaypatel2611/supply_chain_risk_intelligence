from app.services.event_registry_service import (fetch_latest_news)
from app.database import (news_articles)
import hashlib
from datetime import datetime, timezone
from pymongo import UpdateOne


async def ingest_news():
    articles = await fetch_latest_news()
    if not articles:
        print("No articles fetched.")
        return

    operations = []

    for article in articles:

        url_hash = hashlib.sha256(article.get("url", "").encode()).hexdigest()
        published_dt = datetime.fromisoformat(article["dateTime"].replace("Z", "+00:00"))

        document = {
    # ==================================================
    # Basic Article Information
    # =================================================
            "url":
                article.get("url"),
            "urlHash":
                hashlib.sha256(
                    article.get("url", "").encode()
                ).hexdigest(),
            "title":
                article.get("title"),
            # Store only first 500 chars initially
            "content":
                (
                    article.get("body", "")[:500]
                    if article.get("body")
                    else None
                ),
            "source":
                article.get("source", {}).get("title"),
            # ==================================================
            # Dates
            # ==================================================
            "publishedAt":
                published_dt,
            "publishedDate":
                published_dt.strftime("%Y-%m-%d"),
            "publishedYear":
                published_dt.year,
            "publishedMonth":
                published_dt.month,
            "publishedDay":
                published_dt.day,
            "ingestedAt":
                datetime.now(timezone.utc),
            "processedAt":
                None,
            # ==================================================
            # Metadata
            # ==================================================
            "language":
                article.get("lang"),
            "sentiment":
                article.get("sentiment"),
            "eventUri":
                article.get("eventUri"),
            # ==================================================
            # Classification
            # ==================================================
            "classification": {
                "isRelevant": False,

                "riskType": "unknown",

                "severityScore": 0,

                "confidence": 0.0,

                "method": "pending"
            },
            # ==================================================
            # Entities
            # ==================================================
            "entities": {
                "locations": [],
                "organizations": [],
                "commodities": [],
                "industries": []
            },
            # ==================================================
            # Processing Status
            # ==================================================
            "status": {
                "current":
                    "RAW",
                "history": [
                    {
                        "stage":
                            "FETCHED",
                        "timestamp":
                            datetime.now(timezone.utc),
                        "details":
                            "Fetched from Event Registry"
                    },
                    {
                        "stage":
                            "RAW",
                        "timestamp":
                            datetime.now(timezone.utc),
                        "details":
                            "Stored in MongoDB"
                    }
                ]
            }
        }

        # Create an upsert operation: If urlHash exists, do nothing ($setOnInsert). 
        # If it doesn't exist, insert the document.

        operations.append(
            UpdateOne(
                {"urlHash": url_hash}, 
                {"$setOnInsert": document}, 
                upsert=True
            )
        )


    # Execute all operations in a single database trip
    if operations:
        result = await news_articles.bulk_write(operations, ordered=False)
        print(f"✅ Processed {len(articles)} articles. Inserted {result.upserted_count} new articles.")
    else:
        print("No operations to execute.")
