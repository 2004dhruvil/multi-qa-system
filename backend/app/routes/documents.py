from fastapi import APIRouter, UploadFile, File, Depends, HTTPException, BackgroundTasks
from typing import List
import os
import asyncio
import hashlib
from bson import ObjectId
import aiofiles

from app.schemas.document import DocumentResponse, DocumentListResponse
from app.utils.auth import get_current_user
from app.database.mongodb import get_documents_collection, get_quizzes_collection
from app.models.document import create_document_record
from app.services.pdf_processor import extract_text_from_pdf
from app.services.text_processor import clean_text, is_meaningful_text
from app.services.chunking import chunk_document_pages
from app.services.embeddings import generate_embeddings_batch
from app.services.vector_store import add_chunks_to_index, remove_document_chunks
from app.services.quiz_generator import generate_quiz_from_text
from app.models.quiz import create_quiz_document

router = APIRouter()

MAX_FILE_SIZE = int(os.getenv("MAX_FILE_SIZE_MB", 50)) * 1024 * 1024
UPLOAD_DIR = os.getenv("UPLOAD_DIR", "uploads")


async def _generate_and_save_quiz(doc_id_str: str, user_id_str: str, filename: str, cleaned_pages: list):
    """Background task: generate quiz questions in a thread pool and save to MongoDB."""
    try:
        full_text = " ".join(p["text"] for p in cleaned_pages)
        # Run blocking quiz generation in a thread so it never freezes the event loop
        quiz_questions = await asyncio.to_thread(generate_quiz_from_text, full_text, filename)
        if quiz_questions:
            quizzes_col = get_quizzes_collection()
            await quizzes_col.delete_one({"document_id": doc_id_str, "user_id": user_id_str})
            quiz_doc = create_quiz_document(doc_id_str, user_id_str, filename, quiz_questions)
            await quizzes_col.insert_one(quiz_doc)
            print(f'[Quiz] SAVED {len(quiz_questions)} questions for "{filename}"')
        else:
            print(f'[Quiz] WARNING: No questions generated for "{filename}"')
    except Exception as qe:
        print(f'[Quiz] ERROR in background quiz generation for "{filename}": {qe}')


@router.post("/upload", response_model=List[DocumentResponse])
async def upload_documents(
    background_tasks: BackgroundTasks,
    files: List[UploadFile] = File(...),
    current_user: dict = Depends(get_current_user)
):
    docs_col = get_documents_collection()
    user_id_str = str(current_user["_id"])
    responses = []
    
    user_upload_dir = os.path.join(UPLOAD_DIR, user_id_str)
    os.makedirs(user_upload_dir, exist_ok=True)

    seen_filenames = set()
    seen_hashes = set()
    prepared_files = []

    # Step 1: Validate all files, check sizes and prevent duplicates for this user
    for file in files:
        if not file.filename.lower().endswith(".pdf"):
            raise HTTPException(status_code=400, detail=f"File '{file.filename}' is not a PDF")

        content = await file.read()
        file_size = len(content)

        if file_size > MAX_FILE_SIZE:
            raise HTTPException(
                status_code=400,
                detail=f"File '{file.filename}' exceeds maximum allowed size ({MAX_FILE_SIZE // (1024 * 1024)}MB)"
            )

        file_hash = hashlib.sha256(content).hexdigest()

        # Check for duplicates within the current upload batch
        if file.filename.lower() in seen_filenames:
            raise HTTPException(
                status_code=400,
                detail=f"Duplicate file '{file.filename}' selected multiple times in this upload."
            )
        if file_hash in seen_hashes:
            raise HTTPException(
                status_code=400,
                detail=f"File '{file.filename}' has duplicate content to another file in this upload."
            )

        seen_filenames.add(file.filename.lower())
        seen_hashes.add(file_hash)

        # Check MongoDB to verify if this user already uploaded this file or exact content
        existing_doc = await docs_col.find_one({
            "user_id": user_id_str,
            "status": {"$ne": "failed"},
            "$or": [
                {"filename": file.filename},
                {"file_hash": file_hash}
            ]
        })

        if existing_doc:
            if existing_doc.get("filename") == file.filename:
                raise HTTPException(
                    status_code=400,
                    detail=f"The file '{file.filename}' has already been uploaded by you."
                )
            else:
                raise HTTPException(
                    status_code=400,
                    detail=f"This PDF has already been uploaded by you under the name '{existing_doc.get('filename')}'."
                )

        prepared_files.append((file, content, file_size, file_hash))

    # Step 2: Process validated files
    for file, content, file_size, file_hash in prepared_files:
        # Clean up any previously failed attempts for this file by this user
        await docs_col.delete_many({
            "user_id": user_id_str,
            "status": "failed",
            "$or": [
                {"filename": file.filename},
                {"file_hash": file_hash}
            ]
        })

        file_path = os.path.join(user_upload_dir, file.filename)
        
        doc_record = create_document_record(user_id_str, file.filename, file_path, file_size, file_hash)
        result = await docs_col.insert_one(doc_record)
        doc_id_str = str(result.inserted_id)
        
        async with aiofiles.open(file_path, 'wb') as out_file:
            await out_file.write(content)
        
        try:
            pages = extract_text_from_pdf(file_path)
            
            cleaned_pages = []
            for page in pages:
                cleaned = clean_text(page["text"])
                if is_meaningful_text(cleaned):
                    cleaned_pages.append({
                        "page_number": page["page_number"],
                        "text": cleaned
                    })
                    
            chunks = chunk_document_pages(cleaned_pages, doc_id_str, file.filename)
            if chunks:
                texts = [c["text"] for c in chunks]
                embeddings = generate_embeddings_batch(texts)
                add_chunks_to_index(user_id_str, chunks, embeddings)
                
            await docs_col.update_one(
                {"_id": result.inserted_id},
                {"$set": {
                    "status": "processed",
                    "page_count": len(pages),
                    "chunk_count": len(chunks)
                }}
            )
            
            responses.append({
                "id": doc_id_str,
                "user_id": user_id_str,
                "filename": file.filename,
                "file_size": file_size,
                "file_hash": file_hash,
                "page_count": len(pages),
                "chunk_count": len(chunks),
                "status": "processed",
                "uploaded_at": doc_record["uploaded_at"],
            })

            # Schedule quiz generation as a background task (non-blocking)
            background_tasks.add_task(
                _generate_and_save_quiz,
                doc_id_str, user_id_str, file.filename, cleaned_pages
            )
            print(f'[Quiz] Quiz generation queued for "{file.filename}"')
            
        except Exception as e:
            await docs_col.update_one(
                {"_id": result.inserted_id},
                {"$set": {"status": "failed"}}
            )
            responses.append({
                "id": doc_id_str,
                "user_id": user_id_str,
                "filename": file.filename,
                "file_size": file_size,
                "file_hash": file_hash,
                "page_count": 0,
                "chunk_count": 0,
                "status": "failed",
                "uploaded_at": doc_record["uploaded_at"],
            })
    
    return responses

@router.get("", response_model=DocumentListResponse)
async def list_documents(current_user: dict = Depends(get_current_user)):
    docs_col = get_documents_collection()
    user_id_str = str(current_user["_id"])
    
    cursor = docs_col.find({"user_id": user_id_str})
    docs = await cursor.to_list(length=None)
    
    responses = []
    for d in docs:
        responses.append({
            "id": str(d["_id"]),
            "user_id": d["user_id"],
            "filename": d["filename"],
            "file_size": d["file_size"],
            "file_hash": d.get("file_hash"),
            "page_count": d.get("page_count", 0),
            "chunk_count": d.get("chunk_count", 0),
            "status": d["status"],
            "uploaded_at": d["uploaded_at"],
        })
        
    return {"documents": responses, "total": len(responses)}

@router.get("/{id}", response_model=DocumentResponse)
async def get_document(id: str, current_user: dict = Depends(get_current_user)):
    docs_col = get_documents_collection()
    doc = await docs_col.find_one({"_id": ObjectId(id), "user_id": str(current_user["_id"])})
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    return {
        "id": str(doc["_id"]),
        "user_id": doc["user_id"],
        "filename": doc["filename"],
        "file_size": doc["file_size"],
        "file_hash": doc.get("file_hash"),
        "page_count": doc.get("page_count", 0),
        "chunk_count": doc.get("chunk_count", 0),
        "status": doc["status"],
        "uploaded_at": doc["uploaded_at"],
    }

@router.delete("/{id}")
async def delete_document(id: str, current_user: dict = Depends(get_current_user)):
    docs_col = get_documents_collection()
    user_id_str = str(current_user["_id"])
    doc = await docs_col.find_one({"_id": ObjectId(id), "user_id": user_id_str})
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
        
    remove_document_chunks(user_id_str, id)
    
    if os.path.exists(doc["file_path"]):
        os.remove(doc["file_path"])
        
    await docs_col.delete_one({"_id": ObjectId(id)})
    
    # Also remove associated quiz
    quizzes_col = get_quizzes_collection()
    await quizzes_col.delete_one({"document_id": id, "user_id": user_id_str})
    
    return {"message": "Document deleted successfully"}
