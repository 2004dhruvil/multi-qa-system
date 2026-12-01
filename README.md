# 📚 Multi-Document QA System

An NLP-powered, document-grounded Question Answering chatbot where users upload multiple PDFs and ask natural-language questions — answered *strictly* from their documents.

---

## 🏗️ Architecture

```
User → React Frontend (Vite + Tailwind)
         ↓ HTTP (Axios)
       FastAPI Backend
         ├── Auth (JWT + bcrypt)
         ├── Document Processing
         │     ├── PyMuPDF (text extraction)
         │     ├── Text Cleaning & Chunking
         │     ├── SentenceTransformer (embeddings)
         │     └── FAISS (per-user vector index)
         └── RAG Query Pipeline
               ├── FAISS Semantic Search
               ├── Context Construction
               └── Gemini 1.5 Flash (grounded QA)
         ↓
       MongoDB (users, documents, conversations, messages)
```

---

## 🚀 Quick Start

### Prerequisites

| Requirement | Version |
|---|---|
| Python | 3.10+ |
| Node.js | 18+ |
| MongoDB | Running on localhost:27017 |
| Gemini API Key | [Get free key](https://aistudio.google.com/app/apikey) |

---

### Step 1 — Add Your Gemini API Key

Open `backend/.env` and replace the placeholder:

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

Backend runs at: **http://localhost:8000**
API Docs: **http://localhost:8000/docs**

---

### Step 3 — Start the Frontend

**Option A: Double-click** `start_frontend.bat`

**Option B: Manual**
```powershell
cd frontend
npm install
npm run dev
```

Frontend runs at: **http://localhost:5173**

---

## 📁 Project Structure

```
Multi QA System/
├── start_backend.bat       <- Launch backend
├── start_frontend.bat      <- Launch frontend
├── README.md
│
├── backend/
│   ├── app/
│   │   ├── main.py                    # FastAPI app entry point
│   │   ├── routes/
│   │   │   ├── auth.py                # /auth endpoints
│   │   │   ├── documents.py           # /documents endpoints
│   │   │   └── chat.py                # /chat endpoints
│   │   ├── services/
│   │   │   ├── pdf_processor.py       # PyMuPDF text extraction
│   │   │   ├── text_processor.py      # Text cleaning
│   │   │   ├── chunking.py            # Sliding-window chunking
│   │   │   ├── embeddings.py          # SentenceTransformer
│   │   │   ├── vector_store.py        # FAISS per-user index
│   │   │   ├── retriever.py           # Semantic search
│   │   │   └── qa_engine.py           # Gemini grounded QA
│   │   ├── schemas/                   # Pydantic models
│   │   ├── models/                    # MongoDB doc factories
│   │   ├── database/mongodb.py        # Motor async client
│   │   └── utils/                     # JWT + bcrypt
│   ├── uploads/                       # Uploaded PDFs
│   ├── vector_store/                  # FAISS indexes
│   ├── .env                           # Config + API keys
│   └── requirements.txt
│
└── frontend/
    └── src/
        ├── pages/                     # Login, Register, Dashboard, Documents, Chat, History
        ├── components/                # Navbar, FileUpload, ChatWindow, etc.
        ├── context/AuthContext.jsx
        └── services/api.js
```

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

---

## 🧠 NLP Pipeline

### Document Processing (on upload)
1. **Validate** — file type, size, corruption check
2. **Extract** — PyMuPDF extracts text from each page individually
3. **Clean** — remove artifacts, normalize whitespace
4. **Chunk** — sliding window (500 words, 50-word overlap) with page metadata
5. **Embed** — all-MiniLM-L6-v2 → 384-dim normalized vectors
6. **Index** — FAISS IndexFlatIP per user

### Query Pipeline (on question)
1. **Embed** — question → 384-dim vector
2. **Search** — FAISS cosine similarity across ALL user documents
3. **Retrieve** — top-5 chunks with score > 0.3
4. **Ground** — strict system prompt: "answer ONLY from context"
5. **Generate** — Gemini 1.5 Flash produces grounded answer
6. **Cite** — return filename + page number for each source
7. **Persist** — store Q&A + sources in MongoDB

---

## ⚙️ Configuration (backend/.env)

| Variable | Default | Description |
|---|---|---|
| MONGO_URI | mongodb://localhost:27017 | MongoDB connection |
| DB_NAME | multi_qa_db | Database name |
| JWT_SECRET | (change this!) | JWT signing key |
| JWT_EXPIRE_MINUTES | 1440 | Token lifetime (24h) |
| GEMINI_API_KEY | (required) | Google Gemini key |
| MAX_FILE_SIZE_MB | 50 | Max PDF upload size |
| CHUNK_SIZE | 500 | Words per chunk |
| CHUNK_OVERLAP | 50 | Overlapping words |
| TOP_K_RESULTS | 5 | Chunks retrieved per query |
| EMBEDDING_MODEL | all-MiniLM-L6-v2 | Sentence transformer model |

---

## 🛠️ Troubleshooting

### "Could not connect to MongoDB"
Make sure MongoDB is running: `mongod --dbpath C:\data\db`

### "Gemini API key not configured"
Get a free key at https://aistudio.google.com/app/apikey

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
The all-MiniLM-L6-v2 model (~90MB) is downloaded automatically once on first backend startup.
