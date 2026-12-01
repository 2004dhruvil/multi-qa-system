"""
Quiz generation service using Google Gemini.
Generates 5 multiple-choice questions from document text content.
"""
import os
import json
import re
import time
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


QUIZ_PROMPT_TEMPLATE = """You are an expert quiz creator. Based on the document text provided below, generate exactly {num_questions} multiple-choice questions that test understanding of the content.

DIFFICULTY LEVEL: {difficulty}
{topic_instructions}

DOCUMENT TEXT:
{text}

INSTRUCTIONS:
- Generate exactly {num_questions} questions
- Make the difficulty of the questions: {difficulty}
- Each question must have exactly 4 answer options labeled A, B, C, D
- Only one option should be correct
- The correct answer should be one of: "A", "B", "C", or "D"
- Write a brief explanation (1-2 sentences) for why the correct answer is right
- Base ALL questions strictly on the provided document text
- Make questions clear, unambiguous, and educational

Respond ONLY with a valid JSON array in exactly this format (no markdown, no extra text):
[
  {{
    "question": "Question text here?",
    "options": ["A) Option one", "B) Option two", "C) Option three", "D) Option four"],
    "correct_answer": "A",
    "explanation": "Brief explanation of why A is correct."
  }},
  ...
]"""


def _call_gemini(prompt: str, filename: str, retries: int = 3) -> str:
    """Call Gemini API with automatic retry on 503 (model busy)."""
    for attempt in range(retries):
        try:
            response = client.models.generate_content(
                model=GEMINI_MODEL,
                contents=prompt,
                config=types.GenerateContentConfig(
                    temperature=0.5,
                    max_output_tokens=8192,
                )
            )
            return response.text.strip() if response.text else ''
        except Exception as e:
            err_str = str(e)
            if '503' in err_str and attempt < retries - 1:
                wait = 20 * (attempt + 1)
                print(f'[Quiz] Model busy for "{filename}", retrying in {wait}s... (attempt {attempt + 1})')
                time.sleep(wait)
            else:
                raise
    return ''


def generate_quiz_from_text(document_text: str, filename: str, num_questions: int = 5, difficulty: str = "Medium", topic: str = "") -> List[Dict[str, Any]]:
    """
    Generate multiple-choice questions from the given document text using Gemini.
    Returns list of validated question dicts, or empty list on failure.
    """
    if not client:
        print('Quiz generation skipped: Gemini API key not configured.')
        return []

    # Truncate to ~6000 chars to stay within token limits but give enough context for more questions
    truncated_text = document_text[:6000]
    
    topic_instructions = f"TOPIC FOCUS: Specifically focus the questions ONLY on the following topic: '{topic}'" if topic and topic.strip() else "TOPIC FOCUS: Cover the general concepts found in the text."
    
    prompt = QUIZ_PROMPT_TEMPLATE.format(text=truncated_text, num_questions=num_questions, difficulty=difficulty, topic_instructions=topic_instructions)

    try:
        raw = _call_gemini(prompt, filename)

        if not raw:
            print(f'[Quiz] Empty response from Gemini for "{filename}"')
            return []

        # Strip markdown code fences if present
        raw = re.sub(r'^```(?:json)?\s*', '', raw)
        raw = re.sub(r'\s*```$', '', raw)
        raw = raw.strip()

        # Find the start of the JSON array
        start = raw.find('[')
        if start == -1:
            print(f'[Quiz] No JSON array found in response for "{filename}"')
            return []

        raw = raw[start:]

        # Try direct JSON parse first
        try:
            questions = json.loads(raw)
        except json.JSONDecodeError:
            # Salvage any complete {...} objects from a truncated array
            questions = []
            depth = 0
            obj_start = None
            for i, ch in enumerate(raw):
                if ch == '{':
                    if depth == 0:
                        obj_start = i
                    depth += 1
                elif ch == '}':
                    depth -= 1
                    if depth == 0 and obj_start is not None:
                        try:
                            obj = json.loads(raw[obj_start:i + 1])
                            questions.append(obj)
                        except json.JSONDecodeError:
                            pass
                        obj_start = None

        if not questions:
            print(f'[Quiz] Could not parse any questions for "{filename}"')
            return []

        # Validate and keep up to num_questions well-formed questions
        validated = []
        for q in questions[:num_questions]:
            if (
                isinstance(q, dict)
                and q.get('question')
                and isinstance(q.get('options'), list)
                and len(q['options']) == 4
                and q.get('correct_answer')
                and q.get('explanation')
            ):
                validated.append(q)

        print(f'[Quiz] Generated {len(validated)} questions for "{filename}"')
        return validated

    except Exception as e:
        print(f'[Quiz] Error generating quiz for "{filename}": {e}')
        return []
