import asyncio
from pymongo import ASCENDING, DESCENDING
from app.database import db


async def setup_database():

    collection_name = "news_articles"

    # =====================================================
    # Create Collection
    # =====================================================

    existing = await db.list_collection_names()

    if collection_name not in existing:
        await db.create_collection(collection_name)
        print(f"✅ Created collection: {collection_name}")

    collection = db[collection_name]

    # =====================================================
    # Indexes
    # =====================================================

    indexes = [

        # ----------------------------------------------
        # Duplicate prevention
        # ----------------------------------------------
        {
            "keys": [("urlHash", ASCENDING)],
            "kwargs": {
                "unique": True,
                "name": "urlHash_unique"
            }
        },

        # ----------------------------------------------
        # Timeline queries
        # ----------------------------------------------
        {
            "keys": [("publishedAt", DESCENDING)],
            "kwargs": {
                "name": "publishedAt_desc"
            }
        },

        # ----------------------------------------------
        # Date analytics
        # ----------------------------------------------
        {
            "keys": [("publishedDate", ASCENDING)],
            "kwargs": {
                "name": "published_date"
            }
        },

        {
            "keys": [("publishedYear", ASCENDING)],
            "kwargs": {
                "name": "published_year"
            }
        },

        {
            "keys": [("publishedMonth", ASCENDING)],
            "kwargs": {
                "name": "published_month"
            }
        },

        {
            "keys": [("publishedDay", ASCENDING)],
            "kwargs": {
                "name": "published_day"
            }
        },

        # ----------------------------------------------
        # Compound date index
        # ----------------------------------------------
        {
            "keys": [
                ("publishedYear", ASCENDING),
                ("publishedMonth", ASCENDING),
                ("publishedDay", ASCENDING)
            ],
            "kwargs": {
                "name": "published_ymd"
            }
        },

        # ----------------------------------------------
        # Relevant articles
        # ----------------------------------------------
        {
            "keys": [
                ("classification.isRelevant", ASCENDING),
                ("publishedAt", DESCENDING)
            ],
            "kwargs": {
                "name": "relevant_articles"
            }
        },

        # ----------------------------------------------
        # Risk category
        # ----------------------------------------------
        {
            "keys": [
                ("classification.riskType", ASCENDING),
                ("publishedAt", DESCENDING)
            ],
            "kwargs": {
                "name": "risk_type"
            }
        },

        # ----------------------------------------------
        # Severity
        # ----------------------------------------------
        {
            "keys": [
                ("classification.severityScore", DESCENDING)
            ],
            "kwargs": {
                "name": "severity_score"
            }
        },

        # ----------------------------------------------
        # Risk trend analytics
        # ----------------------------------------------
        {
            "keys": [
                ("classification.riskType", ASCENDING),
                ("publishedYear", ASCENDING),
                ("publishedMonth", ASCENDING)
            ],
            "kwargs": {
                "name": "risk_date_analysis"
            }
        },

        # ----------------------------------------------
        # Pipeline status
        # ----------------------------------------------
        {
            "keys": [
                ("status.current", ASCENDING)
            ],
            "kwargs": {
                "name": "processing_status"
            }
        },

        # ----------------------------------------------
        # Location search
        # ----------------------------------------------
        {
            "keys": [
                ("entities.locations.text", ASCENDING)
            ],
            "kwargs": {
                "name": "location_search"
            }
        },

        {
            "keys": [
                ("entities.locations.text", ASCENDING),
                ("publishedAt", DESCENDING)
            ],
            "kwargs": {
                "name": "location_timeline"
            }
        },

        # ----------------------------------------------
        # Organizations
        # ----------------------------------------------
        {
            "keys": [
                ("entities.organizations.text", ASCENDING)
            ],
            "kwargs": {
                "name": "organization_search"
            }
        },

        # ----------------------------------------------
        # Commodities
        # ----------------------------------------------
        {
            "keys": [
                ("entities.commodities", ASCENDING)
            ],
            "kwargs": {
                "name": "commodity_search"
            }
        },

        # ----------------------------------------------
        # Industries
        # ----------------------------------------------
        {
            "keys": [
                ("entities.industries", ASCENDING)
            ],
            "kwargs": {
                "name": "industry_search"
            }
        },

        # ----------------------------------------------
        # News source
        # ----------------------------------------------
        {
            "keys": [
                ("source", ASCENDING)
            ],
            "kwargs": {
                "name": "source_search"
            }
        },

        # ----------------------------------------------
        # Event Registry event
        # ----------------------------------------------
        {
            "keys": [
                ("eventUri", ASCENDING)
            ],
            "kwargs": {
                "name": "event_uri"
            }
        }
    ]

    for index in indexes:
        await collection.create_index(
            index["keys"],
            **index["kwargs"]
        )

    print("✅ Indexes Created")

    # =====================================================
    # JSON Schema Validator
    # =====================================================

    validator = {

        "$jsonSchema": {

            "bsonType": "object",

            "required": [
                "url",
                "urlHash",
                "title",
                "source",
                "publishedAt",
                "ingestedAt"
            ],

            "properties": {

                "url": {
                    "bsonType": "string"
                },

                "urlHash": {
                    "bsonType": "string"
                },

                "title": {
                    "bsonType": "string"
                },

                "content": {
                    "bsonType": [
                        "string",
                        "null"
                    ]
                },

                "source": {
                    "bsonType": "string"
                },

                "publishedAt": {
                    "bsonType": "date"
                },

                "publishedDate": {
                    "bsonType": "string"
                },

                "publishedYear": {
                    "bsonType": "int"
                },

                "publishedMonth": {
                    "bsonType": "int"
                },

                "publishedDay": {
                    "bsonType": "int"
                },

                "ingestedAt": {
                    "bsonType": "date"
                },

                "processedAt": {
                    "bsonType": [
                        "date",
                        "null"
                    ]
                },

                "classification": {

                    "bsonType": "object",

                    "properties": {

                        "isRelevant": {
                            "bsonType": "bool"
                        },

                        "riskType": {
                            "bsonType": "string"
                        },

                        "severityScore": {
                            "bsonType": [
                                "int",
                                "double"
                            ]
                        },

                        "confidence": {
                            "bsonType": [
                                "int",
                                "double"
                            ]
                        },

                        "method": {
                            "bsonType": "string"
                        }
                    }
                },

                "entities": {

                    "bsonType": "object",

                    "properties": {

                        "locations": {
                            "bsonType": "array"
                        },

                        "organizations": {
                            "bsonType": "array"
                        },

                        "commodities": {
                            "bsonType": "array"
                        },

                        "industries": {
                            "bsonType": "array"
                        }
                    }
                },

                "status": {

                    "bsonType": "object",

                    "properties": {

                        "current": {
                            "bsonType": "string"
                        },

                        "history": {
                            "bsonType": "array"
                        }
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

    except Exception as e:

        print("⚠ Validator Warning:", e)

    print("🎉 Database Setup Complete")


if __name__ == "__main__":
    asyncio.run(setup_database())