"""
Text chunking service for the RAG pipeline.
"""
from typing import List, Dict, Any
from dotenv import load_dotenv
import os
import uuid

load_dotenv()

CHUNK_SIZE = int(os.getenv('CHUNK_SIZE', '500'))
CHUNK_OVERLAP = int(os.getenv('CHUNK_OVERLAP', '50'))

def chunk_page_text(
    text: str,
    document_id: str,
    filename: str,
    page_number: int,
    chunk_size: int = CHUNK_SIZE,
    overlap: int = CHUNK_OVERLAP,
) -> List[Dict[str, Any]]:
    if not text or not text.strip():
        return []
    
    words = text.split()
    if not words:
        return []
    
    chunks = []
    start = 0
    
    while start < len(words):
        end = min(start + chunk_size, len(words))
        chunk_words = words[start:end]
        chunk_text = ' '.join(chunk_words)
        
        if len(chunk_words) >= 10:
            chunks.append({
                'chunk_id': str(uuid.uuid4()),
                'document_id': document_id,
                'filename': filename,
                'page_number': page_number,
                'text': chunk_text,
                'word_count': len(chunk_words),
            })
        
        if end == len(words):
            break
        start += chunk_size - overlap
    
    return chunks

def chunk_document_pages(
    pages: List[Dict[str, Any]],
    document_id: str,
    filename: str,
) -> List[Dict[str, Any]]:
    all_chunks = []
    for page in pages:
        page_chunks = chunk_page_text(
            text=page['text'],
            document_id=document_id,
            filename=filename,
            page_number=page['page_number'],
        )
        all_chunks.extend(page_chunks)
    return all_chunks
