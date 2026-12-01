from fastapi import APIRouter, Depends, HTTPException
from typing import List
from bson import ObjectId

from app.schemas.chat import ChatQuery, ChatResponse, SourceInfo, ConversationResponse, MessageResponse
from app.utils.auth import get_current_user
from app.database.mongodb import get_conversations_collection, get_messages_collection
from app.models.chat import create_conversation_document, create_message_document
from app.services.retriever import retrieve_relevant_chunks
from app.services.qa_engine import generate_answer

router = APIRouter()

@router.post("/query", response_model=ChatResponse)
async def query_chat(query: ChatQuery, current_user: dict = Depends(get_current_user)):
    user_id_str = str(current_user["_id"])
    conv_col = get_conversations_collection()
    msg_col = get_messages_collection()
    
    conv_id_str = query.conversation_id
    if not conv_id_str:
        title = query.question[:50]
        conv_doc = create_conversation_document(user_id_str, title)
        result = await conv_col.insert_one(conv_doc)
        conv_id_str = str(result.inserted_id)
    else:
        conv = await conv_col.find_one({"_id": ObjectId(conv_id_str), "user_id": user_id_str})
        if not conv:
            raise HTTPException(status_code=404, detail="Conversation not found")
    
    chunks = retrieve_relevant_chunks(user_id_str, query.question)
    answer = await generate_answer(query.question, chunks)
    
    sources = []
    seen_sources = set()
    for chunk in chunks:
        key = f"{chunk['filename']}_{chunk['page_number']}"
        if key not in seen_sources:
            sources.append({
                "document_id": chunk["document_id"],
                "filename": chunk["filename"],
                "page_number": chunk["page_number"],
                "chunk_text": chunk["text"]
            })
            seen_sources.add(key)
    
    msg_doc = create_message_document(conv_id_str, user_id_str, query.question, answer, sources)
    msg_result = await msg_col.insert_one(msg_doc)
    msg_id_str = str(msg_result.inserted_id)
    
    return {
        "answer": answer,
        "sources": sources,
        "conversation_id": conv_id_str,
        "message_id": msg_id_str
    }

@router.get("/history", response_model=List[ConversationResponse])
async def get_history(current_user: dict = Depends(get_current_user)):
    user_id_str = str(current_user["_id"])
    conv_col = get_conversations_collection()
    msg_col = get_messages_collection()
    
    cursor = conv_col.find({"user_id": user_id_str}).sort("created_at", -1)
    convs = await cursor.to_list(length=None)
    
    responses = []
    for c in convs:
        count = await msg_col.count_documents({"conversation_id": str(c["_id"])})
        responses.append({
            "id": str(c["_id"]),
            "title": c["title"],
            "created_at": c["created_at"],
            "message_count": count
        })
    return responses

@router.get("/{conversation_id}")
async def get_conversation(conversation_id: str, current_user: dict = Depends(get_current_user)):
    user_id_str = str(current_user["_id"])
    conv_col = get_conversations_collection()
    msg_col = get_messages_collection()
    
    conv = await conv_col.find_one({"_id": ObjectId(conversation_id), "user_id": user_id_str})
    if not conv:
        raise HTTPException(status_code=404, detail="Conversation not found")
        
    cursor = msg_col.find({"conversation_id": conversation_id}).sort("created_at", 1)
    msgs = await cursor.to_list(length=None)
    
    def serialize_doc(doc: dict) -> dict:
        """Convert all non-JSON-serializable MongoDB fields to strings."""
        clean = {}
        for k, v in doc.items():
            if k == "_id":
                continue  # skip raw _id
            elif hasattr(v, '__class__') and v.__class__.__name__ == 'ObjectId':
                clean[k] = str(v)
            elif hasattr(v, 'isoformat'):  # datetime
                clean[k] = v.isoformat()
            elif isinstance(v, list):
                clean[k] = [serialize_doc(i) if isinstance(i, dict) else i for i in v]
            elif isinstance(v, dict):
                clean[k] = serialize_doc(v)
            else:
                clean[k] = v
        return clean

    clean_msgs = []
    for m in msgs:
        cm = serialize_doc(m)
        cm["id"] = str(m["_id"])
        clean_msgs.append(cm)

    clean_conv = serialize_doc(conv)
    clean_conv["id"] = str(conv["_id"])

    return {"conversation": clean_conv, "messages": clean_msgs}

@router.delete("/{conversation_id}")
async def delete_conversation(conversation_id: str, current_user: dict = Depends(get_current_user)):
    user_id_str = str(current_user["_id"])
    conv_col = get_conversations_collection()
    msg_col = get_messages_collection()
    
    conv = await conv_col.find_one({"_id": ObjectId(conversation_id), "user_id": user_id_str})
    if not conv:
        raise HTTPException(status_code=404, detail="Conversation not found")
        
    await msg_col.delete_many({"conversation_id": conversation_id})
    await conv_col.delete_one({"_id": ObjectId(conversation_id)})
    
    return {"message": "Conversation deleted successfully"}
