from app.services.event_registry_service import fetch_latest_news
from app.pipelines.relevance_filter import is_supply_chain_relevant
from app.database import news_articles
import hashlib
from datetime import datetime, timezone
from pymongo import UpdateOne


async def ingest_news(store_irrelevant: bool = False):
    articles = await fetch_latest_news()

    if not articles:
        print("No articles fetched.")
        return

    operations = []

    for article in articles:
        url = article.get("url", "")
        url_hash = hashlib.sha256(url.encode()).hexdigest()
        published_dt = datetime.fromisoformat(
            article["dateTime"].replace("Z", "+00:00")
        )

        relevance = is_supply_chain_relevant(
            article.get("title", ""),
            article.get("body", "")
        )

        if not relevance["isRelevant"] and not store_irrelevant:
            continue

        document = {
            # ==================================================
            # Basic Article Information
            # ==================================================
            "url": url,
            "urlHash": url_hash,
            "title": article.get("title"),
            "content": (
                article.get("body", "")[:500]
                if article.get("body")
                else None
            ),
            "source": article.get("source", {}).get("title"),

            # ==================================================
            # Dates
            # ==================================================
            "publishedAt": published_dt,
            "publishedDate": published_dt.strftime("%Y-%m-%d"),
            "publishedYear": published_dt.year,
            "publishedMonth": published_dt.month,
            "publishedDay": published_dt.day,
            "ingestedAt": datetime.now(timezone.utc),
            "processedAt": None,

            # ==================================================
            # Metadata
            # ==================================================
            "language": article.get("lang"),
            "sentiment": article.get("sentiment"),
            "eventUri": article.get("eventUri"),

            # ==================================================
            # Rule-Based Pre-filter
            # ==================================================
            "ruleFilter": {
                "version": relevance["version"],
                "score": relevance["score"],
                "matched": relevance["matched"],
                "isCritical": relevance["isCritical"],
                "filteredOutReason": relevance["filteredOutReason"],
            },
            # ==================================================
            # NLP Normalization
            # ==================================================
            "nlpNormalization": {
                "method": relevance["normalization"]["method"],
                "lemmatizedText": relevance["normalization"]["lemmatizedText"],
            },

            # ==================================================
            # Classification
            # ==================================================
            "classification": {
                "isRelevant": relevance["isRelevant"],
                "riskType": "unknown",
                "severityScore": 0,
                "confidence": 0.0,
                "method": "rule_based",
            },

            # ==================================================
            # Entities
            # ==================================================
            "entities": {
                "locations": [],
                "organizations": [],
                "commodities": [],
                "industries": [],
            },

            # ==================================================
            # Processing Status
            # ==================================================
            "status": {
                "current": "RAW",
                "history": [
                    {
                        "stage": "FETCHED",
                        "timestamp": datetime.now(timezone.utc),
                        "details": "Fetched from Event Registry",
                    },
                    {
                        "stage": "RAW",
                        "timestamp": datetime.now(timezone.utc),
                        "details": (
                            "Stored in MongoDB"
                            if relevance["isRelevant"]
                            else "Stored for audit despite being filtered out"
                        ),
                    },
                ],
            },
        }

        # Create an upsert operation: If urlHash exists, do nothing ($setOnInsert). 
        # If it doesn't exist, insert the document.

        operations.append(
            UpdateOne(
                {"urlHash": url_hash},
                {"$setOnInsert": document},
                upsert=True,
            )
        )

    # Execute all operations in a single database trip

    if operations:
        result = await news_articles.bulk_write(operations, ordered=False)
        print(
            f"✅ Processed {len(articles)} articles. "
            f"Inserted {result.upserted_count} new articles."
        )
    else:
        print("No operations to execute.")