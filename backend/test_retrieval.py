import sys
import asyncio
from motor.motor_asyncio import AsyncIOMotorClient

async def check():
    client = AsyncIOMotorClient('mongodb://localhost:27017')
    db = client['multi_qa_db']
    user = await db.users.find_one({"email": "testuser@example.com"}) # assuming they are logged in as testuser
    
    if not user:
        users = await db.users.find().to_list(length=10)
        user = users[-1] # fallback to latest user
        
    user_id = str(user["_id"])
    print(f'Using User ID: {user_id}')
    
    from app.services.vector_store import load_index, load_chunks, get_index_stats
    stats = get_index_stats(user_id)
    chunks = load_chunks(user_id)
    print(f'User vectors={stats["total_vectors"]}, chunks={stats["total_chunks"]}')
    
    from app.services.retriever import retrieve_relevant_chunks
    q = "What is DNS?"
    results = retrieve_relevant_chunks(user_id, q)
    print(f'Query: "{q}"')
    print(f'Results: {len(results)}')
    for r in results:
        print(f"  Score: {r['score']:.4f} | File: {r['filename']} | Text: {r['text'][:100]}")
        
    print("\nLet's check raw FAISS scores for the query:")
    from app.services.embeddings import generate_embedding
    qe = generate_embedding(q).reshape(1,-1)
    index = load_index(user_id)
    if index:
        scores, idxs = index.search(qe, min(5, index.ntotal))
        print(f"Raw FAISS Scores: {scores[0]}")
        print(f"Raw FAISS Idxs: {idxs[0]}")

asyncio.run(check())
