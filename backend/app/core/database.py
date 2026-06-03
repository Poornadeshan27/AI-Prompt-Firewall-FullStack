"""
Async MongoDB connection via Motor.
All scan results and analytics are persisted here.
"""

import motor.motor_asyncio
from app.core.config import settings

client: motor.motor_asyncio.AsyncIOMotorClient = None
db = None


async def connect_db():
    global client, db
    client = motor.motor_asyncio.AsyncIOMotorClient(settings.MONGODB_URL)
    db = client[settings.MONGODB_DB_NAME]
    # Create indexes for fast queries
    await db.scans.create_index("timestamp")
    await db.scans.create_index("blocked")
    await db.scans.create_index("overall_severity")
    await db.scans.create_index([("ip_address", 1), ("timestamp", -1)])
    print(f"✅ Connected to MongoDB: {settings.MONGODB_DB_NAME}")


async def disconnect_db():
    global client
    if client:
        client.close()
        print("🔌 MongoDB disconnected")


def get_db():
    return db
