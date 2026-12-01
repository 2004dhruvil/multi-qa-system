"""
PDF text extraction service using pypdf.

pypdf is a pure python library, which prevents compilation errors on environments
without a C++ compiler.
"""
from pypdf import PdfReader
from typing import List, Dict, Any
import os

def extract_text_from_pdf(file_path: str) -> List[Dict[str, Any]]:
    if not os.path.exists(file_path):
        raise ValueError(f'File not found: {file_path}')
    
    try:
        reader = PdfReader(file_path)
    except Exception as e:
        raise ValueError(f'Failed to open PDF: {str(e)}')
    
    if len(reader.pages) == 0:
        raise ValueError('PDF has no pages')
    
    pages = []
    for page_num, page in enumerate(reader.pages):
        text = page.extract_text() or ""
        pages.append({
            'page_number': page_num + 1,
            'text': text,
        })
    
    total_text = ' '.join(p['text'] for p in pages).strip()
    if not total_text:
        raise ValueError('PDF appears to have no extractable text (may be a scanned image PDF)')
    
    return pages

def get_page_count(file_path: str) -> int:
    reader = PdfReader(file_path)
    return len(reader.pages)
