"""
MongoDB connection module using Motor async driver.
Provides async access to all collections.
"""
from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv
import os

load_dotenv()

MONGO_URI = os.getenv('MONGO_URI', 'mongodb://localhost:27017')
DB_NAME = os.getenv('DB_NAME', 'multi_qa_db')

client: AsyncIOMotorClient = None

async def connect_to_mongo():
    global client
    client = AsyncIOMotorClient(MONGO_URI)
    print(f'Connected to MongoDB at {MONGO_URI}')

async def close_mongo_connection():
    global client
    if client:
        client.close()

def get_database():
    return client[DB_NAME]

def get_users_collection():
    return get_database()['users']

def get_documents_collection():
    return get_database()['documents']

def get_conversations_collection():
    return get_database()['conversations']

def get_messages_collection():
    return get_database()['messages']

def get_quizzes_collection():
    return get_database()['quizzes']
