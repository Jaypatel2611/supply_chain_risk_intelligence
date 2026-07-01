"""
MongoDB connection module.

AsyncIOMotorClient is safe to create at import time — it does not open a
network socket until the first actual async database operation is awaited.
No connection is attempted when tests import this module.
"""
import sys
from pathlib import Path

# Allow running `python database.py` or importing from any working directory.
_root = str(Path(__file__).resolve().parents[1])
if _root not in sys.path:
    sys.path.insert(0, _root)

import os
from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parents[1] / ".env")

MONGODB_URL = os.getenv("MONGODB_URI")
DATABASE_NAME = os.getenv("MONGODB_NAME") or os.getenv("MONGODB_DB")

if not MONGODB_URL:
    raise RuntimeError(
        "MONGODB_URI is not set. "
        "Copy ml-service/.env.example to ml-service/.env and fill in the value."
    )
if not DATABASE_NAME:
    raise RuntimeError(
        "MONGODB_NAME is not set. "
        "Copy ml-service/.env.example to ml-service/.env and fill in the value."
    )

# Client is instantiated here but no socket is opened until the first await.
client = AsyncIOMotorClient(MONGODB_URL)
db = client.get_database(DATABASE_NAME)
news_articles = db["news_articles"]
