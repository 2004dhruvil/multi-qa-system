"""
Question Answering engine using Google Gemini API with strict grounding.
All blocking Gemini calls run in a thread pool to avoid freezing the event loop.
"""
import os
import time
import asyncio
from typing import List, Dict, Any
from dotenv import load_dotenv

load_dotenv()

GEMINI_API_KEY = os.getenv('GEMINI_API_KEY', '')
GEMINI_MODEL = 'gemini-3.5-flash-lite'

from google import genai
from google.genai import types

if GEMINI_API_KEY and GEMINI_API_KEY != 'your-gemini-api-key-here':
    client = genai.Client(api_key=GEMINI_API_KEY)
else:
    client = None

NOT_FOUND_RESPONSE = "I couldn't find this information in the uploaded documents."

SYSTEM_PROMPT = """You are a precise document question-answering assistant.

Your role:
- Answer the user's question using ONLY the document context provided below
- Do NOT use any outside knowledge, prior training, or assumptions
- If the answer cannot be found in the provided context, respond EXACTLY with: "I couldn't find this information in the uploaded documents."
- Be concise and accurate
- Do not invent facts, numbers, or details not present in the context
- You may quote directly from the context when appropriate
- Do not mention that you are using a 'context' or 'documents provided to you' — just answer naturally"""


def build_context_string(chunks: List[Dict[str, Any]]) -> str:
    """Build a formatted context string from retrieved document chunks."""
    if not chunks:
        return ''
    context_parts = []
    for i, chunk in enumerate(chunks, 1):
        context_parts.append(
            f'[Source {i}: {chunk["filename"]}, Page {chunk["page_number"]}]\n{chunk["text"]}'
        )
    return '\n\n---\n\n'.join(context_parts)


def _sync_generate_answer(question: str, chunks: List[Dict[str, Any]]) -> str:
    """
    Synchronous Gemini call with retry on 503/429.
    Designed to be run via asyncio.to_thread() so it never blocks the event loop.
    """
    if not client:
        return 'Gemini API key not configured.'
    if not chunks:
        return NOT_FOUND_RESPONSE

    context = build_context_string(chunks)
    prompt = f"{SYSTEM_PROMPT}\n\n=== DOCUMENT CONTEXT ===\n{context}\n\n=== END OF CONTEXT ===\n\nQuestion: {question}\n\nAnswer:"

    # Short retries - don't make user wait long
    wait_times = [1, 2, 3]
    last_error = None

    for attempt, wait in enumerate(wait_times):
        try:
            response = client.models.generate_content(
                model=GEMINI_MODEL,
                contents=prompt,
                config=types.GenerateContentConfig(
                    temperature=0.1,
                    max_output_tokens=1024,
                )
            )
            answer = response.text.strip() if response.text else ''
            return answer if answer else NOT_FOUND_RESPONSE
        except Exception as e:
            last_error = str(e)
            is_retryable = '503' in last_error or 'UNAVAILABLE' in last_error
            if is_retryable and attempt < len(wait_times) - 1:
                print(f'[QA] Gemini busy, quick retry in {wait}s...')
                time.sleep(wait)
            else:
                break

    # All retries exhausted
    if last_error and ('503' in last_error or 'UNAVAILABLE' in last_error):
        return 'The AI model is currently busy. Please try your question again in a few seconds.'
    if last_error and ('429' in last_error or 'RESOURCE_EXHAUSTED' in last_error):
        return 'API quota reached. Please wait a moment and try again.'
    return f'Error generating answer: {last_error}'


async def generate_answer(question: str, chunks: List[Dict[str, Any]]) -> str:
    """
    Async wrapper: runs the blocking Gemini call in a thread pool.
    This ensures the FastAPI event loop is never blocked.
    """
    return await asyncio.to_thread(_sync_generate_answer, question, chunks)
