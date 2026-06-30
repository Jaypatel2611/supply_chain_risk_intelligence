import os
import requests
import pandas as pd
from dotenv import load_dotenv
from google.cloud import bigquery
from eventregistry import EventRegistry, QueryArticlesIter, QueryItems

# ---------------------------------------------------
# Load Environment Variables
# ---------------------------------------------------

load_dotenv()

EVENT_REGISTRY_API = os.getenv("EVENT_REGISTRY_API")
GOOGLE_CLOUD_PROJECT = os.getenv("GOOGLE_CLOUD_PROJECT")

# ---------------------------------------------------
# Initialize BigQuery Client
# ---------------------------------------------------

client = bigquery.Client(project='scrip-500503')

# ---------------------------------------------------
# STEP 1 : FETCH LATEST ARTICLES FROM EVENT REGISTRY
# ---------------------------------------------------

print("=" * 70)
print("Fetching latest Event Registry articles...")
print("=" * 70)

er = EventRegistry(apiKey=EVENT_REGISTRY_API)

keywords = QueryItems.OR([
    "supply chain",
    "logistics",
    "port",
    "shipping",
    "warehouse",
    "supplier",
    "trade",
    "strike",
    "flood",
    "earthquake",
    "sanctions"
])

query = QueryArticlesIter(
    keywords=keywords,
    lang="eng"
)


articles = list(
    query.execQuery(
        er,
        sortBy="date",
        sortByAsc=False,
        maxItems=10,
        return_info={
            "articleInfo": {
                "title": True,
                "body": False,
                "summary": False,
                "url": True,
                "date": True,
                "sourceLocation": False,
                "sourceTitle": True
            }
        }
    )
)

news_data = []

for article in articles:

    news_data.append({

        "title": article.get("title"),

        "url": article.get("url"),

        "publishedAt": article.get("dateTime"),

        "source": article.get("source", {}).get("title"),

        "sentiment": article.get("sentiment"),

        "language": article.get("lang"),

        "body": article.get("body"),

        "uri": article.get("uri"),

        "eventUri": article.get("eventUri")

    })

news_df = pd.DataFrame(news_data)

# print(news_df.head())

# ===================================================
# STEP 2 : FETCH RELATED EVENTS FROM GDELT
# ===================================================

print("\n")
print("=" * 70)
print("Fetching GDELT Events...")
print("=" * 70)

query = """
SELECT
    SQLDATE,
    Actor1Name,
    Actor2Name,
    EventCode,
    EventRootCode,
    GoldsteinScale,
    AvgTone,
    ActionGeo_FullName,
    ActionGeo_CountryCode,
    ActionGeo_Lat,
    ActionGeo_Long,
    SourceURL
FROM
    `gdelt-bq.gdeltv2.events_partitioned`
WHERE

    DATE(_PARTITIONTIME) >= DATE_SUB(CURRENT_DATE(), INTERVAL 7 DAY)

    AND EventCode IN (
        '1431',   -- Strike
        '1432',   -- Hunger Strike
        '163',    -- Sanctions
        '1631',   -- Embargo
        '172',    -- Blockade
        '1831'    -- Natural Disaster
    )

ORDER BY
    SQLDATE DESC

LIMIT 100
"""

gdelt_df = client.query(query).to_dataframe()

print(gdelt_df.head())

# ===================================================
# STEP 3 : SAVE RESULTS
# ===================================================

os.makedirs("data", exist_ok=True)

news_df.to_csv("data/newsapi_articles.csv", index=False)
gdelt_df.to_csv("data/gdelt_events.csv", index=False)

print("\n")
print("=" * 70)
print("Files Saved Successfully")
print("=" * 70)

print("data/newsapi_articles.csv")
print("data/gdelt_events.csv")

# ===================================================
# STEP 4 : BASIC STATISTICS
# ===================================================

print("\n")
print("=" * 70)
print("Summary")
print("=" * 70)

print(f"News Articles : {len(news_df)}")
print(f"GDELT Events  : {len(gdelt_df)}")