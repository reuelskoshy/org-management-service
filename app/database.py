"""
Database Connection Module
Handles MongoDB connection and provides utilities for dynamic collection management.
"""

from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase
from typing import Optional
import re

from app.config import get_settings


class DatabaseManager:
    """
    Manages MongoDB connections and dynamic collection operations.
    Implements singleton pattern for connection reuse.
    """
    
    _client: Optional[AsyncIOMotorClient] = None
    _database: Optional[AsyncIOMotorDatabase] = None
    
    @classmethod
    async def connect(cls) -> None:
        """Establish connection to MongoDB."""
        settings = get_settings()
        cls._client = AsyncIOMotorClient(settings.mongodb_uri)
        cls._database = cls._client[settings.database_name]
        
        # Verify connection
        await cls._client.admin.command('ping')
        print(f"✓ Connected to MongoDB: {settings.database_name}")
    
    @classmethod
    async def disconnect(cls) -> None:
        """Close MongoDB connection."""
        if cls._client:
            cls._client.close()
            cls._client = None
            cls._database = None
            print("✓ Disconnected from MongoDB")
    
    @classmethod
    def get_database(cls) -> AsyncIOMotorDatabase:
        """Get the master database instance."""
        if cls._database is None:
            raise RuntimeError("Database not connected. Call connect() first.")
        return cls._database
    
    @classmethod
    def get_collection(cls, name: str):
        """Get a collection from the master database."""
        return cls.get_database()[name]
    
    @classmethod
    def sanitize_collection_name(cls, org_name: str) -> str:
        """
        Sanitize organization name for use as collection name.
        - Convert to lowercase
        - Replace spaces and special chars with underscores
        - Prefix with 'org_'
        """
        # Remove special characters, keep alphanumeric and spaces
        sanitized = re.sub(r'[^a-zA-Z0-9\s]', '', org_name)
        # Replace spaces with underscores and convert to lowercase
        sanitized = sanitized.lower().replace(' ', '_')
        # Remove consecutive underscores
        sanitized = re.sub(r'_+', '_', sanitized)
        # Trim underscores from edges
        sanitized = sanitized.strip('_')
        
        return f"org_{sanitized}"
    
    @classmethod
    async def create_org_collection(cls, org_name: str) -> str:
        """
        Create a new collection for an organization.
        Returns the collection name.
        """
        collection_name = cls.sanitize_collection_name(org_name)
        db = cls.get_database()
        
        # Create collection (MongoDB creates on first insert, but we can explicitly create)
        await db.create_collection(collection_name)
        
        # Initialize with a schema document (optional but good practice)
        collection = db[collection_name]
        await collection.insert_one({
            "_schema_version": 1,
            "_created_at": "auto",
            "_description": f"Organization data collection for {org_name}"
        })
        
        print(f"✓ Created collection: {collection_name}")
        return collection_name
    
    @classmethod
    async def delete_org_collection(cls, collection_name: str) -> bool:
        """Delete an organization's collection."""
        db = cls.get_database()
        
        # Check if collection exists
        collections = await db.list_collection_names()
        if collection_name not in collections:
            return False
        
        await db.drop_collection(collection_name)
        print(f"✓ Deleted collection: {collection_name}")
        return True
    
    @classmethod
    async def sync_collection_data(cls, old_collection: str, new_collection: str) -> int:
        """
        Sync data from old collection to new collection.
        Returns the number of documents synced.
        """
        db = cls.get_database()
        
        # Get all documents from old collection
        old_docs = await db[old_collection].find({}).to_list(length=None)
        
        if old_docs:
            # Insert into new collection
            await db[new_collection].insert_many(old_docs)
        
        # Delete old collection
        await db.drop_collection(old_collection)
        
        print(f"✓ Synced {len(old_docs)} documents from {old_collection} to {new_collection}")
        return len(old_docs)
    
    @classmethod
    async def collection_exists(cls, collection_name: str) -> bool:
        """Check if a collection exists."""
        db = cls.get_database()
        collections = await db.list_collection_names()
        return collection_name in collections


# Convenience functions for dependency injection
async def get_database() -> AsyncIOMotorDatabase:
    """Dependency for getting database instance."""
    return DatabaseManager.get_database()
