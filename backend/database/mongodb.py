from pymongo import MongoClient
from pymongo.database import Database
from backend.config import MONGODB_URI, MONGODB_DATABASE

client = MongoClient(MONGODB_URI, serverSelectionTimeoutMS=5000)
db: Database = client[MONGODB_DATABASE]


def check_mongodb() -> bool:
    client.admin.command("ping")
    return True


def close_mongodb() -> None:
    client.close()
