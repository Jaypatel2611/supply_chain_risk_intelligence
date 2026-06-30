from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv
import os

load_dotenv()

MONGODB_URL = os.getenv("MONGODB_URI")
DATABASE_NAME = os.getenv("MONGODB_NAME")

if not MONGODB_URL:
    raise RuntimeError("MONGODB_URI is missing")
if not DATABASE_NAME:
    raise RuntimeError("MONGODB_NAME is missing")

client = AsyncIOMotorClient(MONGODB_URL)
db = client.get_database(DATABASE_NAME)

news_articles = db["news_articles"]