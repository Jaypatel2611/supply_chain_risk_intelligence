import sys
from pathlib import Path

# Ensure `app` is importable whether this file is run directly with
# `python test_normalizer.py` or via `pytest` from any working directory.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app.database import db
import asyncio
from pymongo import ASCENDING, DESCENDING
from pymongo.errors import OperationFailure

async def setup_database():
    collection_name = "news_articles"

    # =====================================================
    # Create Collection
    # =====================================================
    existing = await db.list_collection_names()

    if collection_name not in existing:
        await db.create_collection(collection_name)
        print(f"✅ Created collection: {collection_name}")
    else:
        print(f"ℹ️ Collection '{collection_name}' already exists.")

    collection = db[collection_name]

    # =====================================================
    # Indexes
    # =====================================================
    indexes = [
        # Duplicate prevention
        {
            "keys": [("urlHash", ASCENDING)],
            "kwargs": {"unique": True, "name": "urlHash_unique"}
        },
        # Timeline queries
        {
            "keys": [("publishedAt", DESCENDING)],
            "kwargs": {"name": "publishedAt_desc"}
        },
        # Date analytics
        {
            "keys": [("publishedDate", ASCENDING)],
            "kwargs": {"name": "published_date"}
        },
        {
            "keys": [("publishedYear", ASCENDING)],
            "kwargs": {"name": "published_year"}
        },
        {
            "keys": [("publishedMonth", ASCENDING)],
            "kwargs": {"name": "published_month"}
        },
        {
            "keys": [("publishedDay", ASCENDING)],
            "kwargs": {"name": "published_day"}
        },
        # Compound date index
        {
            "keys": [
                ("publishedYear", ASCENDING),
                ("publishedMonth", ASCENDING),
                ("publishedDay", ASCENDING)
            ],
            "kwargs": {"name": "published_ymd"}
        },
        # Relevant articles
        {
            "keys": [
                ("classification.isRelevant", ASCENDING),
                ("publishedAt", DESCENDING)
            ],
            "kwargs": {"name": "relevant_articles"}
        },
        # Risk category
        {
            "keys": [
                ("classification.riskType", ASCENDING),
                ("publishedAt", DESCENDING)
            ],
            "kwargs": {"name": "risk_type"}
        },
        # Severity
        {
            "keys": [("classification.severityScore", DESCENDING)],
            "kwargs": {"name": "severity_score"}
        },
        # Risk trend analytics
        {
            "keys": [
                ("classification.riskType", ASCENDING),
                ("publishedYear", ASCENDING),
                ("publishedMonth", ASCENDING)
            ],
            "kwargs": {"name": "risk_date_analysis"}
        },
        # Pipeline status
        {
            "keys": [("status.current", ASCENDING)],
            "kwargs": {"name": "processing_status"}
        },
        # Location search
        {
            "keys": [("entities.locations.text", ASCENDING)],
            "kwargs": {"name": "location_search"}
        },
        {
            "keys": [("entities.locations.text", ASCENDING), ("publishedAt", DESCENDING)],
            "kwargs": {"name": "location_timeline"}
        },
        # Rule Filter Score
        {
            "keys": [("ruleFilter.version", ASCENDING)],
            "kwargs": {"name": "rule_filter_version"}
        },
        {
            "keys": [("ruleFilter.score", DESCENDING)],
            "kwargs": {"name": "rule_filter_score"}
        },
        {
            "keys": [("ruleFilter.filteredOutReason", ASCENDING)],
            "kwargs": {"name": "filtered_out_reason"}
        },
        # Critical Events
        {
            "keys": [("ruleFilter.isCritical", ASCENDING)],
            "kwargs": {"name": "critical_events"}
        },
        # Organizations
        {
            "keys": [("entities.organizations.text", ASCENDING)],
            "kwargs": {"name": "organization_search"}
        },
        # Commodities
        {
            "keys": [("entities.commodities", ASCENDING)],
            "kwargs": {"name": "commodity_search"}
        },
        # Industries
        {
            "keys": [("entities.industries", ASCENDING)],
            "kwargs": {"name": "industry_search"}
        },
        # News source
        {
            "keys": [("source", ASCENDING)],
            "kwargs": {"name": "source_search"}
        },
        # Event Registry event (Intentionally NON-UNIQUE as multiple articles share one event)
        {
            "keys": [("eventUri", ASCENDING)],
            "kwargs": {"name": "event_uri"}
        }
    ]

    for index in indexes:
        try:
            await collection.create_index(
                index["keys"],
                **index["kwargs"]
            )
        except OperationFailure as e:
            print(
                f"⚠ Index warning for '{index['kwargs'].get('name')}': "
                f"{e.details.get('errmsg')}"
            )

    print("✅ Indexes Verified")

    # =====================================================
    # JSON Schema Validator
    # =====================================================
    validator = {
        "$jsonSchema": {
            "bsonType": "object",
            "required": ["url", "urlHash", "title", "source", "publishedAt", "ingestedAt"],
            "properties": {
                "url": {
                    "bsonType": "string",
                    "description": "must be a string and is required - Original URL of the article"
                },
                "urlHash": {
                    "bsonType": "string",
                    "description": "must be a string and is required - SHA-256 hash of the URL for deduplication"
                },
                "title": {
                    "bsonType": "string",
                    "description": "must be a string and is required - Headline of the article"
                },
                "content": {
                    "bsonType": ["string", "null"],
                    "description": "Article body text, can be null if parsing failed"
                },
                "source": {
                    "bsonType": "string",
                    "description": "must be a string and is required - Name of the publication"
                },
                "source_api": {"type": "string", "enum": ["event_registry", "gdelt", "gdacs", "acled", "opensky", "aisstream", "reliefweb"]},
                "source_type": {"type": "string", "enum": ["news", "disaster", "conflict", "aviation", "maritime", "humanitarian"]},
                "created_at": {"bsonType": "date"},
                "updated_at": {"bsonType": "date"},
                "publishedAt": {
                    "bsonType": "date",
                    "description": "must be a date and is required - Exact publishing timestamp"
                },
                "publishedDate": {
                    "bsonType": "string",
                    "description": "YYYY-MM-DD string format for easy analytics"
                },
                "publishedYear": {
                    "bsonType": "int",
                    "description": "Integer year of publication"
                },
                "publishedMonth": {
                    "bsonType": "int",
                    "description": "Integer month of publication (1-12)"
                },
                "publishedDay": {
                    "bsonType": "int",
                    "description": "Integer day of publication (1-31)"
                },
                "ingestedAt": {
                    "bsonType": "date",
                    "description": "must be a date and is required - When our system fetched the article"
                },
                "processedAt": {
                    "bsonType": ["date", "null"],
                    "description": "When the ML pipeline finished processing this article"
                },
                "ruleFilter": {
                    "bsonType": "object",
                    "properties": {
                        "version": {"bsonType": "string"},
                        "score": {"bsonType": "int"},
                        "matched": {"bsonType": "array"},
                        "isCritical": {"bsonType": "bool"},
                        "filteredOutReason": {
                            "bsonType": ["string", "null"]
                        },
                    },
                },
                "nlpNormalization": {
                    "bsonType": "object",
                    "properties": {
                        "method": {"bsonType": "string"},
                        "lemmatizedText": {"bsonType": "string"},
                    },
                },
                "classification": {
                    "bsonType": "object",
                    "description": "ML Classification results for the article",
                    "properties": {
                        "isRelevant": {"bsonType": "bool"},
                        "riskType": {"bsonType": "string"},
                        "severityScore": {"bsonType": ["int", "double"]},
                        "confidence": {"bsonType": ["int", "double"]},
                        "method": {"bsonType": "string"}
                    }
                },
                "entities": {
                    "bsonType": "object",
                    "description": "Extracted named entities from the article text",
                    "properties": {
                        "locations": {"bsonType": "array"},
                        "organizations": {"bsonType": "array"},
                        "commodities": {"bsonType": "array"},
                        "industries": {"bsonType": "array"}
                    }
                },
                "status": {
                    "bsonType": "object",
                    "description": "Current state of the article in the ML pipeline",
                    "properties": {
                        "current": {"bsonType": "string"},
                        "history": {"bsonType": "array"}
                    }
                }
            }
        }
    }

    try:
        await db.command({
            "collMod": collection_name,
            "validator": validator,
            "validationLevel": "moderate"
        })
        print("✅ Schema Validator Applied")
    except OperationFailure as e:
        print("⚠ Validator Warning:", e.details.get('errmsg'))

    print("🎉 Database Setup Complete")

if __name__ == "__main__":
    asyncio.run(setup_database())