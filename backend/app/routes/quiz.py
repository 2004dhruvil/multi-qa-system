"""
Quiz routes — auto-generated MCQ quizzes per document.
"""
from fastapi import APIRouter, Depends, HTTPException
from typing import List
from bson import ObjectId

from app.utils.auth import get_current_user
from app.database.mongodb import get_quizzes_collection

router = APIRouter()


def _serialize_quiz(q: dict) -> dict:
    """Convert MongoDB quiz doc to JSON-safe dict."""
    return {
        'id': str(q['_id']),
        'document_id': q['document_id'],
        'user_id': q['user_id'],
        'filename': q['filename'],
        'questions': q.get('questions', []),
        'created_at': q['created_at'].isoformat() if hasattr(q.get('created_at'), 'isoformat') else str(q.get('created_at', '')),
    }


@router.get('')
async def list_quizzes(current_user: dict = Depends(get_current_user)):
    """Return all quizzes belonging to the current user (one per document)."""
    user_id = str(current_user['_id'])
    col = get_quizzes_collection()
    cursor = col.find({'user_id': user_id}).sort('created_at', -1)
    quizzes = await cursor.to_list(length=None)
    return [
        {
            'id': str(q['_id']),
            'document_id': q['document_id'],
            'filename': q['filename'],
            'question_count': len(q.get('questions', [])),
            'created_at': q['created_at'].isoformat() if hasattr(q.get('created_at'), 'isoformat') else str(q.get('created_at', '')),
        }
        for q in quizzes
    ]


@router.get('/{document_id}')
async def get_quiz(document_id: str, current_user: dict = Depends(get_current_user)):
    """Return the full quiz (with all questions) for a specific document."""
    user_id = str(current_user['_id'])
    col = get_quizzes_collection()
    quiz = await col.find_one({'document_id': document_id, 'user_id': user_id})
    if not quiz:
        raise HTTPException(status_code=404, detail='Quiz not found for this document')
    return _serialize_quiz(quiz)


@router.delete('/{document_id}')
async def delete_quiz(document_id: str, current_user: dict = Depends(get_current_user)):
    """Delete the quiz for a given document (called when document is deleted)."""
    user_id = str(current_user['_id'])
    col = get_quizzes_collection()
    await col.delete_one({'document_id': document_id, 'user_id': user_id})
    return {'message': 'Quiz deleted'}


from app.schemas.quiz import QuizGenerateRequest, QuizResponse
from app.database.mongodb import get_documents_collection
from app.services.pdf_processor import extract_text_from_pdf
from app.services.text_processor import clean_text, is_meaningful_text
from app.services.quiz_generator import generate_quiz_from_text
from app.models.quiz import create_quiz_document
import asyncio

@router.post('/generate', response_model=QuizResponse)
async def generate_quiz(req: QuizGenerateRequest, current_user: dict = Depends(get_current_user)):
    """Generate a quiz for a document on-demand."""
    user_id = str(current_user['_id'])
    docs_col = get_documents_collection()
    doc = await docs_col.find_one({"_id": ObjectId(req.document_id), "user_id": user_id})
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
        
    file_path = doc.get("file_path")
    if not file_path:
        raise HTTPException(status_code=400, detail="Document file path missing")

    # 1. Extract text from PDF
    try:
        pages = extract_text_from_pdf(file_path)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to read PDF: {e}")
        
    cleaned_pages = []
    for page in pages:
        cleaned = clean_text(page["text"])
        if is_meaningful_text(cleaned):
            cleaned_pages.append(cleaned)
            
    full_text = " ".join(cleaned_pages)
    
    # 2. Generate quiz
    quiz_questions = await asyncio.to_thread(
        generate_quiz_from_text, 
        full_text, 
        doc["filename"], 
        req.num_questions, 
        req.difficulty, 
        req.topic
    )
    if not quiz_questions:
        raise HTTPException(status_code=500, detail="Failed to generate quiz. The AI might be busy, please try again.")
        
    # 3. Save to DB (replace existing if any)
    quizzes_col = get_quizzes_collection()
    await quizzes_col.delete_one({"document_id": req.document_id, "user_id": user_id})
    
    quiz_doc = create_quiz_document(req.document_id, user_id, doc["filename"], quiz_questions)
    await quizzes_col.insert_one(quiz_doc)
    
    return _serialize_quiz(quiz_doc)
