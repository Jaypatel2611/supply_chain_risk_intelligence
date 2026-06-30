from app.services.event_registry_service import (fetch_latest_news)
from app.database import (news_articles)
import hashlib
from datetime import datetime, timezone


async def ingest_news():

    articles = await fetch_latest_news()

    inserted = 0

    for article in articles:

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
                datetime.fromisoformat(
                    article["dateTime"].replace("Z", "+00:00")
                ),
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

        # ==============================================
        # Check if article already exists
        # ==============================================

        existing = await news_articles.find_one({
            "urlHash": document["urlHash"]
        })

        if existing:
            continue
        # ==============================================
        # Insert article
        # ==============================================
        await news_articles.insert_one(document)

        inserted += 1

    print(f"Inserted {inserted} articles")