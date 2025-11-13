import os
from motor.motor_asyncio import AsyncIOMotorClient
from typing import Optional, List
from bson import ObjectId
from datetime import datetime
from app.domain.models import User, UserCreate, UserUpdate
from app.security.jwt_handler import hash_password


class Database:
    client: Optional[AsyncIOMotorClient] = None

    @classmethod
    async def connect(cls):
        mongo_uri = os.getenv("MONGO_URI")
        if not mongo_uri:
            raise ValueError("MONGO_URI environment variable not set")

        cls.client = AsyncIOMotorClient(
            mongo_uri,
            serverSelectionTimeoutMS=60000,
            connectTimeoutMS=60000,
            socketTimeoutMS=60000,
        )

        # Test connection
        try:
            await cls.client.admin.command('ping')
            print("✅ Connected to MongoDB Atlas successfully")
        except Exception as e:
            print(f"❌ MongoDB connection failed: {e}")
            raise

    @classmethod
    async def close(cls):
        if cls.client:
            cls.client.close()
            print("❌ MongoDB connection closed")

    @classmethod
    def get_db(cls):
        db_name = os.getenv("DB_NAME", "user_db")
        return cls.client[db_name]


class UserRepository:
    @staticmethod
    def get_collection():
        return Database.get_db().users

    @staticmethod
    async def create(user: UserCreate) -> Optional[User]:
        collection = UserRepository.get_collection()

        # Check if user exists
        existing = await collection.find_one({"email": user.email})
        if existing:
            return None

        user_dict = {
            "email": user.email,
            "username": user.username,
            "full_name": user.full_name,
            "phone": user.phone,
            "hashed_password": hash_password(user.password),
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }

        result = await collection.insert_one(user_dict)
        user_dict["_id"] = str(result.inserted_id)
        return User(**user_dict)

    @staticmethod
    async def get_by_email(email: str) -> Optional[User]:
        collection = UserRepository.get_collection()
        doc = await collection.find_one({"email": email})
        if doc:
            doc["_id"] = str(doc["_id"])
            return User(**doc)
        return None

    @staticmethod
    async def get_by_id(user_id: str) -> Optional[User]:
        collection = UserRepository.get_collection()
        doc = await collection.find_one({"_id": ObjectId(user_id)})
        if doc:
            doc["_id"] = str(doc["_id"])
            return User(**doc)
        return None

    @staticmethod
    async def get_all() -> List[User]:
        collection = UserRepository.get_collection()
        users = []
        async for doc in collection.find():
            doc["_id"] = str(doc["_id"])
            users.append(User(**doc))
        return users

    @staticmethod
    async def update(user_id: str, user_update: UserUpdate) -> Optional[User]:
        collection = UserRepository.get_collection()
        update_data = {k: v for k, v in user_update.model_dump().items() if v is not None}

        if not update_data:
            return await UserRepository.get_by_id(user_id)

        # Hash password if provided
        if "password" in update_data:
            update_data["hashed_password"] = hash_password(update_data["password"])
            del update_data["password"]

        update_data["updated_at"] = datetime.utcnow()

        result = await collection.update_one(
            {"_id": ObjectId(user_id)},
            {"$set": update_data}
        )

        if result.modified_count or result.matched_count:
            return await UserRepository.get_by_id(user_id)
        return None

    @staticmethod
    async def delete(user_id: str) -> bool:
        collection = UserRepository.get_collection()
        result = await collection.delete_one({"_id": ObjectId(user_id)})
        return result.deleted_count > 0