# 📚 Multi-Document QA System

An NLP-powered, document-grounded Question Answering chatbot and quiz generator where users upload multiple PDFs, ask natural-language questions answered *strictly* from their documents, and generate interactive multiple-choice quizzes.

---

## 🏗️ Architecture

```
User → React Frontend (Vite + Tailwind)
         ↓ HTTP (Axios)
       FastAPI Backend
         ├── Auth (JWT + bcrypt)
         ├── Document Processing
         │     ├── pypdf (text extraction)
         │     ├── Text Cleaning & Chunking
         │     ├── SentenceTransformer (embeddings)
         │     └── FAISS (per-user vector index)
         ├── RAG Query Pipeline
         │     ├── FAISS Semantic Search
         │     ├── Context Construction
         │     └── Gemini 3.5 Flash Lite (grounded QA)
         └── Quiz Generator
               └── Gemini 3.5 Flash Lite (MCQ generation)
         ↓
       MongoDB (users, documents, conversations, messages, quizzes)
```

---

## 🚀 Quick Start

### Prerequisites

| Requirement | Version |
|---|---|
| Python | 3.10+ |
| Node.js | 18+ |
| MongoDB | Running on `localhost:27017` |
| Gemini API Key | [Get free key](https://aistudio.google.com/app/apikey) |

---

### Step 1 — Configure Environment Variables

Copy the example environment files and fill in your credentials:

```powershell
# Backend config
Copy-Item backend\.env.example backend\.env

# Frontend config
Copy-Item frontend\.env.example frontend\.env
```

Open `backend/.env` and set your `GEMINI_API_KEY` (and change `JWT_SECRET` for production):

```env
GEMINI_API_KEY=your-gemini-api-key-here
```

---

### Step 2 — Start the Backend

**Option A: Double-click** `start_backend.bat`

**Option B: Manual**
```powershell
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
python run.py
```

- Backend runs at: **http://localhost:8000**
- API Docs: **http://localhost:8000/docs**

---

### Step 3 — Start the Frontend

**Option A: Double-click** `start_frontend.bat`

**Option B: Manual**
```powershell
cd frontend
npm install
npm run dev
```

- Frontend runs at: **http://localhost:5173**

---

## 📁 Project Structure

```
Multi QA System/
├── .gitignore
├── README.md
├── start_backend.bat                  # Launch backend (Windows)
├── start_frontend.bat                 # Launch frontend (Windows)
│
├── backend/
│   ├── app/
│   │   ├── main.py                    # FastAPI app entry point & CORS
│   │   ├── routes/
│   │   │   ├── auth.py                # /auth endpoints
│   │   │   ├── documents.py           # /documents endpoints
│   │   │   ├── chat.py                # /chat endpoints
│   │   │   └── quiz.py                # /quiz endpoints
│   │   ├── services/
│   │   │   ├── pdf_processor.py       # pypdf text extraction
│   │   │   ├── text_processor.py      # Text cleaning
│   │   │   ├── chunking.py            # Sliding-window chunking
│   │   │   ├── embeddings.py          # SentenceTransformer
│   │   │   ├── vector_store.py        # FAISS per-user index
│   │   │   ├── retriever.py           # Semantic search
│   │   │   ├── qa_engine.py           # Gemini grounded QA
│   │   │   └── quiz_generator.py      # Gemini MCQ quiz generator
│   │   ├── schemas/                   # Pydantic request/response models
│   │   ├── models/                    # MongoDB document factories
│   │   ├── database/mongodb.py        # Motor async client
│   │   └── utils/                     # JWT + bcrypt security helpers
│   ├── .env.example                   # Backend env template
│   ├── requirements.txt
│   └── run.py                         # Uvicorn dev server runner
│
└── frontend/
    ├── .env.example                   # Frontend env template
    ├── index.html
    ├── package.json
    ├── tailwind.config.js
    ├── vite.config.js
    └── src/
        ├── App.jsx                    # Routes & layout
        ├── pages/                     # Login, Register, Dashboard, Documents, Chat, History, Quiz
        ├── components/                # Navbar, FileUpload, ChatWindow, SourceReference, etc.
        ├── context/AuthContext.jsx
        └── services/api.js
```

> **Note:** `backend/uploads/` and `backend/vector_store/` are created automatically at runtime and excluded from version control.

---

## 🔌 API Reference

### Authentication
| Method | Endpoint | Description |
|---|---|---|
| POST | `/auth/register` | Create account |
| POST | `/auth/login` | Get JWT token |
| GET | `/auth/me` | Current user info |

### Documents
| Method | Endpoint | Description |
|---|---|---|
| POST | `/documents/upload` | Upload + process PDFs |
| GET | `/documents` | List user's documents |
| GET | `/documents/{id}` | Single document |
| DELETE | `/documents/{id}` | Delete document |

### Chat
| Method | Endpoint | Description |
|---|---|---|
| POST | `/chat/query` | Ask a question |
| GET | `/chat/history` | All conversations |
| GET | `/chat/{id}` | Single conversation |
| DELETE | `/chat/{id}` | Delete conversation |

### Quiz
| Method | Endpoint | Description |
|---|---|---|
| GET | `/quiz` | List user's quizzes |
| GET | `/quiz/{document_id}` | Get quiz for a document |
| POST | `/quiz/generate` | Generate a custom MCQ quiz for a document |
| DELETE | `/quiz/{document_id}` | Delete quiz for a document |

---

## 🧠 NLP Pipeline

### Document Processing (on upload)
1. **Validate** — file type, size, and corruption check
2. **Extract** — `pypdf` extracts text from each page individually
3. **Clean** — remove artifacts and normalize whitespace
4. **Chunk** — sliding window (500 words, 50-word overlap) with page metadata
5. **Embed** — `all-MiniLM-L6-v2` → 384-dim normalized vectors
6. **Index** — FAISS `IndexFlatIP` per user

### Query Pipeline (on question)
1. **Embed** — question → 384-dim vector
2. **Search** — FAISS cosine similarity across all user documents
3. **Retrieve** — top-5 chunks with similarity score ≥ 0.1
4. **Ground** — strict system prompt: "answer ONLY from context"
5. **Generate** — `gemini-3.5-flash-lite` produces a grounded answer
6. **Cite** — return filename and page number for each source
7. **Persist** — store Q&A and sources in MongoDB

---

## ⚙️ Configuration

### Backend (`backend/.env`)

| Variable | Default | Description |
|---|---|---|
| `MONGO_URI` | `mongodb://localhost:27017` | MongoDB connection string |
| `DB_NAME` | `multi_qa_db` | Database name |
| `JWT_SECRET` | *(change this)* | JWT signing key |
| `JWT_EXPIRE_MINUTES` | `1440` | Token lifetime (24h) |
| `GEMINI_API_KEY` | *(required)* | Google Gemini API key |
| `UPLOAD_DIR` | `uploads` | Uploaded PDF directory |
| `VECTOR_STORE_DIR` | `vector_store` | FAISS index directory |
| `MAX_FILE_SIZE_MB` | `50` | Max PDF upload size |
| `CHUNK_SIZE` | `500` | Words per chunk |
| `CHUNK_OVERLAP` | `50` | Overlapping words |
| `TOP_K_RESULTS` | `5` | Chunks retrieved per query |
| `EMBEDDING_MODEL` | `all-MiniLM-L6-v2` | Sentence transformer model |

### Frontend (`frontend/.env`)

| Variable | Default | Description |
|---|---|---|
| `VITE_API_URL` | `http://localhost:8000` | Backend API base URL |

---

## 🛠️ Troubleshooting

### "Could not connect to MongoDB"
Make sure MongoDB is running: `mongod --dbpath C:\data\db`

### "Gemini API key not configured"
Get a free key at https://aistudio.google.com/app/apikey and set `GEMINI_API_KEY` in `backend/.env`.

### Backend import errors on startup
```powershell
cd backend
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt --upgrade
```

### Frontend shows blank page
```powershell
cd frontend
npm install
npm run dev
```

### Embedding model slow on first start
The `all-MiniLM-L6-v2` model (~90MB) is downloaded automatically once on first backend startup.
