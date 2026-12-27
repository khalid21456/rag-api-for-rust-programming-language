import os

from pymongo import MongoClient


def get_client() -> MongoClient:
    return MongoClient(
        os.getenv("MONGODB_URI"),
        serverSelectionTimeoutMS=5000,
        tz_aware=True,
    )


def get_database_name() -> str:
    return os.getenv("MONGODB_DB", "rust_db")
