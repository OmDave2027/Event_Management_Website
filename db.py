import os
from pymongo import MongoClient
from pymongo.errors import ServerSelectionTimeoutError

# MongoDB connection pool
_client = None
_db = None

def get_client():
    """Get or create MongoDB client connection."""
    global _client
    if _client is None:
        mongo_uri = os.getenv('MONGODB_URI', 'mongodb://localhost:27017')
        try:
            _client = MongoClient(
                mongo_uri,
                serverSelectionTimeoutMS=5000,
                connectTimeoutMS=10000,
                retryWrites=True,
                w='majority'
            )
            # Test connection
            _client.admin.command('ping')
        except ServerSelectionTimeoutError:
            raise Exception("Failed to connect to MongoDB")
    return _client

def get_db():
    """Get database instance."""
    global _db
    if _db is None:
        client = get_client()
        _db = client[os.getenv('MONGODB_DB', 'event_management')]
    return _db

def close_connection():
    """Close MongoDB connection."""
    global _client
    if _client:
        _client.close()
        _client = None
        _db = None

def get_collection(collection_name):
    """Get a collection from the database."""
    db = get_db()
    return db[collection_name]
