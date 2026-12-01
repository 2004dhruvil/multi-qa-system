from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import os
from dotenv import load_dotenv

from app.database.mongodb import connect_to_mongo, close_mongo_connection
from app.routes import auth, documents, chat, quiz

load_dotenv()

@asynccontextmanager
async def lifespan(app: FastAPI):
    os.makedirs(os.getenv('UPLOAD_DIR', 'uploads'), exist_ok=True)
    os.makedirs(os.getenv('VECTOR_STORE_DIR', 'vector_store'), exist_ok=True)
    await connect_to_mongo()
    yield
    await close_mongo_connection()

app = FastAPI(lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=['http://localhost:5173'],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/auth", tags=["auth"])
app.include_router(documents.router, prefix="/documents", tags=["documents"])
app.include_router(chat.router, prefix="/chat", tags=["chat"])
app.include_router(quiz.router, prefix="/quiz", tags=["quiz"])

@app.get("/")
async def health_check():
    return {"status": "ok"}
