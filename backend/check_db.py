import sys
import asyncio
from motor.motor_asyncio import AsyncIOMotorClient

async def check():
    client = AsyncIOMotorClient('mongodb://localhost:27017')
    db = client['multi_qa_db']
    docs = await db.documents.find().to_list(length=100)
    print(f'Total docs in DB: {len(docs)}')
    for d in docs:
        print(f"- {d['filename']}: status={d.get('status')}, chunks={d.get('chunk_count')}, size={d.get('file_size')}")

asyncio.run(check())
