"""
FAISS vector store management service.
"""
import faiss
import numpy as np
import json
import os
from typing import List, Dict, Any, Optional
from dotenv import load_dotenv

load_dotenv()

VECTOR_STORE_DIR = os.getenv('VECTOR_STORE_DIR', 'vector_store')
EMBEDDING_DIM = 384

def _get_user_index_path(user_id: str) -> str:
    return os.path.join(VECTOR_STORE_DIR, user_id, 'index.faiss')

def _get_user_chunks_path(user_id: str) -> str:
    return os.path.join(VECTOR_STORE_DIR, user_id, 'chunks.json')

def _ensure_user_dir(user_id: str):
    user_dir = os.path.join(VECTOR_STORE_DIR, user_id)
    os.makedirs(user_dir, exist_ok=True)

def load_index(user_id: str) -> Optional[faiss.Index]:
    index_path = _get_user_index_path(user_id)
    if not os.path.exists(index_path):
        return None
    return faiss.read_index(index_path)

def load_chunks(user_id: str) -> List[Dict[str, Any]]:
    chunks_path = _get_user_chunks_path(user_id)
    if not os.path.exists(chunks_path):
        return []
    with open(chunks_path, 'r', encoding='utf-8') as f:
        return json.load(f)

def save_index(user_id: str, index: faiss.Index):
    _ensure_user_dir(user_id)
    faiss.write_index(index, _get_user_index_path(user_id))

def save_chunks(user_id: str, chunks: List[Dict[str, Any]]):
    _ensure_user_dir(user_id)
    with open(_get_user_chunks_path(user_id), 'w', encoding='utf-8') as f:
        json.dump(chunks, f, ensure_ascii=False, indent=2)

def add_chunks_to_index(
    user_id: str,
    chunks: List[Dict[str, Any]],
    embeddings: np.ndarray,
) -> int:
    _ensure_user_dir(user_id)
    
    existing_index = load_index(user_id)
    existing_chunks = load_chunks(user_id)
    
    if existing_index is None:
        index = faiss.IndexFlatIP(EMBEDDING_DIM)
    else:
        index = existing_index
    
    index.add(embeddings)
    all_chunks = existing_chunks + chunks
    
    save_index(user_id, index)
    save_chunks(user_id, all_chunks)
    
    return index.ntotal

def remove_document_chunks(user_id: str, document_id: str) -> int:
    from app.services.embeddings import generate_embeddings_batch
    
    existing_chunks = load_chunks(user_id)
    remaining_chunks = [c for c in existing_chunks if c['document_id'] != document_id]
    
    if len(remaining_chunks) == len(existing_chunks):
        return len(existing_chunks)
        
    if not remaining_chunks:
        index_path = _get_user_index_path(user_id)
        chunks_path = _get_user_chunks_path(user_id)
        if os.path.exists(index_path):
            os.remove(index_path)
        if os.path.exists(chunks_path):
            os.remove(chunks_path)
        return 0
    
    texts = [c['text'] for c in remaining_chunks]
    embeddings = generate_embeddings_batch(texts)
    
    index = faiss.IndexFlatIP(EMBEDDING_DIM)
    index.add(embeddings)
    
    save_index(user_id, index)
    save_chunks(user_id, remaining_chunks)
    
    return len(remaining_chunks)

def get_index_stats(user_id: str) -> Dict[str, int]:
    index = load_index(user_id)
    chunks = load_chunks(user_id)
    return {
        'total_vectors': index.ntotal if index else 0,
        'total_chunks': len(chunks),
    }
