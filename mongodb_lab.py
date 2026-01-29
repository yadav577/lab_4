"""Small MongoDB demo — idempotent and robust.

This script is safe to run multiple times:
- ensures a unique index on `name`
- uses upserts instead of blind inserts
- handles MongoDB connection errors with clear messages

Requires: pymongo
"""

from pymongo import MongoClient, errors
from pymongo.collection import Collection
import sys


def safe_print(*args, sep: str = " ", end: str = "\n", file=None) -> None:
    """Print safely to consoles that may not accept UTF-8 — replaces unencodable characters."""
    if file is None:
        file = sys.stdout
    text = sep.join(str(a) for a in args) + end
    enc = getattr(file, "encoding", None) or "utf-8"
    try:
        # write bytes using the underlying buffer, replacing unencodable chars
        file.buffer.write(text.encode(enc, errors="replace"))
    except Exception:
        # fallback to text.write (should rarely be necessary)
        file.write(text.encode(enc, errors="replace").decode(enc))
    try:
        file.flush()
    except Exception:
        pass

DEFAULT_USERS = [
    {"name": "Alice", "age": 30, "salary": 55000, "skills": ["Python", "AI"]},
    {"name": "Bob", "age": 28, "salary": 48000, "skills": ["SQL", "Excel"]},
    {"name": "Charlie", "age": 35, "salary": 62000, "skills": ["Management"]},
]

MONGO_URI = "mongodb://localhost:27017/"
DB_NAME = "my_database"
COLLECTION_NAME = "users_collection"


def get_client(uri: str = MONGO_URI, timeout_ms: int = 2000) -> MongoClient:
    return MongoClient(uri, serverSelectionTimeoutMS=timeout_ms)


def ensure_indexes(coll: Collection) -> None:
    """Create a unique index on `name` so upserts don't create duplicates."""
    coll.create_index("name", unique=True)


def upsert_users(coll: Collection, users: list[dict]) -> None:
    for u in users:
        coll.update_one({"name": u["name"]}, {"$set": u}, upsert=True)


def print_all(coll: Collection, include_id: bool = False) -> None:
    projection = None if include_id else {"_id": 0}
    for doc in coll.find({}, projection):
        safe_print(doc)


def main() -> int:
    try:
        client = get_client()
        # quick connectivity check
        client.admin.command("ping")
    except errors.ServerSelectionTimeoutError:
        safe_print("⚠️  Cannot connect to MongoDB at localhost:27017 — is the server running?", file=sys.stderr)
        return 2

    db = client[DB_NAME]
    users = db[COLLECTION_NAME]

    try:
        ensure_indexes(users)
        upsert_users(users, DEFAULT_USERS)

        safe_print("\n✅ All users after upsert:")
        print_all(users)

        # Update Alice's salary (idempotent)
        users.update_one({"name": "Alice"}, {"$set": {"salary": 70000}})
        safe_print("\n🔧 After salary update for Alice:")
        safe_print(users.find_one({"name": "Alice"}, {"_id": 0}))

        # Delete Bob (idempotent)
        users.delete_one({"name": "Bob"})
        safe_print("\n🗑️  After deleting Bob:")
        print_all(users)

    except Exception as exc:
        safe_print("❌ Unexpected error:", exc, file=sys.stderr)
        return 3

    return 0


if __name__ == "__main__":
    raise SystemExit(main())