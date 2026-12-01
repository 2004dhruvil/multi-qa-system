"""
Embedding generation service using Sentence Transformers.
"""
from sentence_transformers import SentenceTransformer
import numpy as np
from typing import List
from dotenv import load_dotenv
import os

load_dotenv()

EMBEDDING_MODEL = os.getenv('EMBEDDING_MODEL', 'all-MiniLM-L6-v2')

print(f'Loading embedding model: {EMBEDDING_MODEL}...')
_model = SentenceTransformer(EMBEDDING_MODEL)
print('Embedding model loaded successfully.')

def generate_embedding(text: str) -> np.ndarray:
    embedding = _model.encode(text, convert_to_numpy=True, normalize_embeddings=True)
    return embedding.astype(np.float32)

def generate_embeddings_batch(texts: List[str]) -> np.ndarray:
    embeddings = _model.encode(
        texts,
        batch_size=32,
        convert_to_numpy=True,
        normalize_embeddings=True,
        show_progress_bar=False,
    )
    return embeddings.astype(np.float32)
