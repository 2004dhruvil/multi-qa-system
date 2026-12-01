"""
Semantic retrieval service.
"""
import numpy as np
from typing import List, Dict, Any
from app.services.embeddings import generate_embedding
from app.services.vector_store import load_index, load_chunks
from dotenv import load_dotenv
import os

load_dotenv()

TOP_K = int(os.getenv('TOP_K_RESULTS', '5'))
MIN_SIMILARITY = 0.1

def retrieve_relevant_chunks(
    user_id: str,
    query: str,
    top_k: int = TOP_K,
) -> List[Dict[str, Any]]:
    index = load_index(user_id)
    if index is None or index.ntotal == 0:
        return []
    
    chunks = load_chunks(user_id)
    if not chunks:
        return []
    
    query_embedding = generate_embedding(query)
    query_embedding = query_embedding.reshape(1, -1)
    
    actual_k = min(top_k, index.ntotal)
    scores, indices = index.search(query_embedding, actual_k)
    
    results = []
    for score, idx in zip(scores[0], indices[0]):
        if idx == -1:
            continue
        if score < MIN_SIMILARITY:
            continue
        if idx >= len(chunks):
            continue
        
        chunk = chunks[idx].copy()
        chunk['score'] = float(score)
        results.append(chunk)
    
    results.sort(key=lambda x: x['score'], reverse=True)
    return results
