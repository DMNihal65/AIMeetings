"""Database configuration and connection management."""
import asyncio
from typing import Optional
from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase
from beanie import init_beanie
import structlog

from app.config import settings
from app.models.user import User
from app.models.analysis import Analysis

logger = structlog.get_logger(__name__)


class MongoDB:
    """MongoDB connection manager."""
    
    client: Optional[AsyncIOMotorClient] = None
    database: Optional[AsyncIOMotorDatabase] = None


db = MongoDB()


async def connect_to_mongo():
    """Create database connection and initialize Beanie ODM."""
    try:
        logger.info("Connecting to MongoDB", url=settings.mongodb_url)
        
        # Create MongoDB client
        db.client = AsyncIOMotorClient(
            settings.mongodb_url,
            maxPoolSize=10,
            minPoolSize=10,
            serverSelectionTimeoutMS=5000,
        )
        
        # Get database
        db.database = db.client[settings.database_name]
        
        # Test connection
        await db.client.admin.command('ping')
        logger.info("Successfully connected to MongoDB")
        
        # Initialize Beanie with document models
        await init_beanie(
            database=db.database,
            document_models=[User, Analysis]
        )
        logger.info("Beanie ODM initialized successfully")
        
    except Exception as e:
        logger.error("Failed to connect to MongoDB", error=str(e))
        raise


async def close_mongo_connection():
    """Close database connection."""
    if db.client:
        logger.info("Closing MongoDB connection")
        db.client.close()


def get_database() -> AsyncIOMotorDatabase:
    """Get database instance."""
    if db.database is None:
        raise RuntimeError("Database not initialized. Call connect_to_mongo() first.")
    return db.database


# Health check function
async def ping_database() -> bool:
    """Check if database is accessible."""
    try:
        if db.client:
            await db.client.admin.command('ping')
            return True
        return False
    except Exception as e:
        logger.error("Database ping failed", error=str(e))
        return False
