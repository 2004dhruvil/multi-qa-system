"""
Text preprocessing and cleaning service.

This module performs basic NLP preprocessing to clean extracted PDF text.
The goal is to remove noise (extra whitespace, artifacts) while preserving
the original meaning required for accurate question answering.
"""
import re

def clean_text(text: str) -> str:
    if not text:
        return ''
    
    text = re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]', '', text)
    text = re.sub(r'[\u00a0\u1680\u2000-\u200a\u202f\u205f\u3000]', ' ', text)
    text = re.sub(r'\n{3,}', '\n\n', text)
    text = re.sub(r'[ \t]+', ' ', text)
    
    lines = text.split('\n')
    cleaned_lines = []
    for line in lines:
        stripped = line.strip()
        if stripped and (re.search(r'[a-zA-Z]', stripped) or len(stripped) > 5):
            cleaned_lines.append(stripped)
    
    text = '\n'.join(cleaned_lines)
    return text.strip()

def is_meaningful_text(text: str, min_length: int = 20) -> bool:
    if not text:
        return False
    cleaned = text.strip()
    return len(cleaned) >= min_length and bool(re.search(r'[a-zA-Z]{3,}', cleaned))
