"""
One-time migration script: generate quizzes for all existing processed documents.
"""
import asyncio
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from dotenv import load_dotenv
load_dotenv()

from motor.motor_asyncio import AsyncIOMotorClient
from app.services.vector_store import load_chunks
from app.services.quiz_generator import generate_quiz_from_text
from app.models.quiz import create_quiz_document

MONGO_URI = os.getenv('MONGO_URI', 'mongodb://localhost:27017')
DB_NAME = os.getenv('DB_NAME', 'multi_qa_db')


async def migrate():
    client = AsyncIOMotorClient(MONGO_URI)
    db = client[DB_NAME]

    docs_col = db['documents']
    quizzes_col = db['quizzes']

    # Find all processed documents
    docs = await docs_col.find({'status': 'processed'}).to_list(length=None)
    print(f'Found {len(docs)} processed documents.')

    # Deduplicate: only process one document per (user_id, filename) pair
    seen = set()
    unique_docs = []
    for doc in docs:
        key = (doc['user_id'], doc['filename'])
        if key not in seen:
            seen.add(key)
            unique_docs.append(doc)

    print(f'Unique documents to process: {len(unique_docs)} (skipping {len(docs) - len(unique_docs)} duplicates)\n')

    for i, doc in enumerate(unique_docs):
        doc_id = str(doc['_id'])
        user_id = doc['user_id']
        filename = doc['filename']

        # Skip if quiz already exists for this document
        existing = await quizzes_col.find_one({'document_id': doc_id, 'user_id': user_id})
        if existing:
            print(f'  [SKIP] Quiz already exists for "{filename}"')
            continue

        print(f'  [GEN]  Generating quiz for "{filename}" ...')

        # Load chunks from vector store
        chunks = load_chunks(user_id)
        doc_chunks = [c for c in chunks if c.get('document_id') == doc_id]

        if not doc_chunks:
            print(f'  [WARN] No chunks found in vector store for "{filename}", skipping.')
            continue

        full_text = ' '.join(c['text'] for c in doc_chunks)

        questions = generate_quiz_from_text(full_text, filename)

        if questions:
            quiz_doc = create_quiz_document(doc_id, user_id, filename, questions)
            await quizzes_col.insert_one(quiz_doc)
            print(f'  [OK]   Saved {len(questions)} questions for "{filename}"')
        else:
            print(f'  [FAIL] Quiz generation returned no questions for "{filename}"')

        # Rate limit: wait 15 seconds between requests (free tier = 5 req/min)
        if i < len(unique_docs) - 1:
            print('         Waiting 15s to avoid rate limit...')
            await asyncio.sleep(15)

    print('\nMigration complete!')
    client.close()


asyncio.run(migrate())
