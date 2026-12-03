"""
FAISS vector store management service with automatic NumPy fallback
when the native FAISS extension cannot be loaded (e.g. OS policy).
"""
import json
import os
from typing import List, Dict, Any, Optional, Tuple
import numpy as np
from dotenv import load_dotenv

try:
    import faiss
    _FAISS_AVAILABLE = True
except (ImportError, OSError) as exc:
    faiss = None
    _FAISS_AVAILABLE = False
    print(f'[VectorStore] FAISS unavailable ({exc}); using NumPy fallback index.')

load_dotenv()

VECTOR_STORE_DIR = os.getenv('VECTOR_STORE_DIR', 'vector_store')
EMBEDDING_DIM = 384


class _NumpyFlatIPIndex:
    """Drop-in inner-product index matching faiss.IndexFlatIP."""

    def __init__(self, dim: int = EMBEDDING_DIM, vectors: Optional[np.ndarray] = None):
        self.dim = dim
        if vectors is not None and len(vectors) > 0:
            self._vectors = np.asarray(vectors, dtype=np.float32)
        else:
            self._vectors = np.empty((0, dim), dtype=np.float32)

    @property
    def ntotal(self) -> int:
        return int(self._vectors.shape[0])

    def add(self, embeddings: np.ndarray) -> None:
        arr = np.asarray(embeddings, dtype=np.float32)
        if arr.ndim == 1:
            arr = arr.reshape(1, -1)
        if arr.shape[0] == 0:
            return
        if self._vectors.shape[0] == 0:
            self._vectors = arr.copy()
        else:
            self._vectors = np.vstack([self._vectors, arr])

    def search(self, query_embedding: np.ndarray, k: int) -> Tuple[np.ndarray, np.ndarray]:
        if self.ntotal == 0 or k <= 0:
            return np.empty((1, 0), dtype=np.float32), np.empty((1, 0), dtype=np.int64)
        q = np.asarray(query_embedding, dtype=np.float32)
        if q.ndim == 1:
            q = q.reshape(1, -1)
        # Inner product across all stored vectors
        sims = (q @ self._vectors.T)[0]
        actual_k = min(k, self.ntotal)
        top_idx = np.argsort(sims)[::-1][:actual_k]
        top_scores = sims[top_idx]
        return top_scores.reshape(1, -1).astype(np.float32), top_idx.reshape(1, -1).astype(np.int64)


def _get_user_index_path(user_id: str) -> str:
    return os.path.join(VECTOR_STORE_DIR, user_id, 'index.faiss')


def _get_user_numpy_path(user_id: str) -> str:
    return os.path.join(VECTOR_STORE_DIR, user_id, 'embeddings.npy')


def _get_user_chunks_path(user_id: str) -> str:
    return os.path.join(VECTOR_STORE_DIR, user_id, 'chunks.json')


def _ensure_user_dir(user_id: str):
    user_dir = os.path.join(VECTOR_STORE_DIR, user_id)
    os.makedirs(user_dir, exist_ok=True)


def _new_index():
    return faiss.IndexFlatIP(EMBEDDING_DIM) if _FAISS_AVAILABLE else _NumpyFlatIPIndex(EMBEDDING_DIM)


def load_index(user_id: str) -> Optional[Any]:
    if _FAISS_AVAILABLE:
        index_path = _get_user_index_path(user_id)
        if not os.path.exists(index_path):
            return None
        return faiss.read_index(index_path)

    numpy_path = _get_user_numpy_path(user_id)
    if os.path.exists(numpy_path):
        vectors = np.load(numpy_path)
        return _NumpyFlatIPIndex(EMBEDDING_DIM, vectors)

    # Rebuild NumPy cache once from existing chunks.json if a legacy .faiss index exists
    chunks = load_chunks(user_id)
    if chunks:
        from app.services.embeddings import generate_embeddings_batch
        embeddings = generate_embeddings_batch([c['text'] for c in chunks])
        index = _NumpyFlatIPIndex(EMBEDDING_DIM, embeddings)
        save_index(user_id, index)
        return index
    return None


def load_chunks(user_id: str) -> List[Dict[str, Any]]:
    chunks_path = _get_user_chunks_path(user_id)
    if not os.path.exists(chunks_path):
        return []
    with open(chunks_path, 'r', encoding='utf-8') as f:
        return json.load(f)


def save_index(user_id: str, index: Any):
    _ensure_user_dir(user_id)
    if _FAISS_AVAILABLE:
        faiss.write_index(index, _get_user_index_path(user_id))
    else:
        np.save(_get_user_numpy_path(user_id), index._vectors)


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

    index = existing_index if existing_index is not None else _new_index()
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
        for path in (_get_user_index_path(user_id), _get_user_numpy_path(user_id), _get_user_chunks_path(user_id)):
            if os.path.exists(path):
                os.remove(path)
        return 0

    texts = [c['text'] for c in remaining_chunks]
    embeddings = generate_embeddings_batch(texts)

    index = _new_index()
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
