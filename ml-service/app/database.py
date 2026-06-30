from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv
from motor.motor_asyncio import AsyncIOMotorClient
import os

load_dotenv()

MONGODB_URL = os.getenv("MONGODB_URI")
DATABASE_NAME = os.getenv("MONGODB_NAME")

client = AsyncIOMotorClient(MONGODB_URL)

db = client[DATABASE_NAME]


# Collections
# suppliers_collection = db["suppliers"]
# news_collection = db["news_articles"]
# risk_collection = db["risk_events"]
# alerts_collection = db["alerts"]
news_articles = db["news_articles"]