# AOT Intelligence Center

> The official AI-driven knowledge gateway for Academy of Technology (AOT).

A closed-domain RAG system that answers questions **strictly about AOT**, using Google Gemini 1.5 Flash (via free API) alongside a stunning 3D React Three Fiber frontend.

---

## 🚀 Quick Start

### Step 1 — Clone the Repository

```bash
git clone https://github.com/Jsher7/AOT-Intelligence-Center.git
cd AOT-Intelligence-Center
```

### Step 2 — Open Terminal

You will need **2 terminal tabs** running simultaneously.

---

## ⚙️ One-Time Setup (Do This First)

### Step 1 — Get Google Gemini API Key

1. Visit [Google AI Studio](https://aistudio.google.com/)
2. Create a free API key (gives you 1 million token context for free).
3. Keep it handy for the next step.

---

### Terminal 1 — Set Up Python Backend

```bash
# Navigate to backend
cd backend

# Create virtual environment
python3 -m venv venv

# Activate (macOS/Linux):
source venv/bin/activate

# Activate (Windows):
.\venv\Scripts\activate

# Install dependencies
pip install --upgrade pip
pip install -r requirements.txt

# Install Playwright browsers (for crawler)
playwright install

# Copy environment file
cp .env.example .env

# ⚠️ IMPORTANT: Open .env and add your GEMINI_API_KEY before continuing!

# Create data directories
mkdir -p data/chromadb data/crawled_pages data/documents data/uploads

# Run initial website crawl (first time only — takes 15-30 min)
python ../scripts/initial_crawl.py
```

---

### Terminal 2 — Set Up Frontend

```bash
# Navigate to frontend
cd frontend

# Install Node.js packages
npm install
```

---

## ▶️ Running the Application

Open **2 terminal tabs**:

### Tab 1 — Backend API
```bash
cd backend
source venv/bin/activate    # macOS/Linux
# OR: .\venv\Scripts\activate  (Windows)

uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

You should see:
```
INFO:     Uvicorn running on http://0.0.0.0:8000
INFO:     Application startup complete.
```

### Tab 2 — Frontend
```bash
cd frontend
npm run dev
```

You should see:
```
  VITE v5.0.0  ready in 500ms
  ➜  Local:   http://localhost:3000/
```

# Re-index data (if needed)
python -c "
from app.core.vector_store import VectorStore
from app.services.crawler import Crawler
vs = VectorStore()
crawler = Crawler()
pages = crawler.load_crawled_pages()
chunks = crawler.chunk_pages(pages)
vs.add_documents(chunks)
print(f'Indexed {len(chunks)} chunks')
```

> **Note:** The project already includes 113 crawled pages with 752 indexed chunks. If you need to re-crawl the website, run `python scripts/initial_crawl.py` from the `backend/` directory.

---

## 🌐 Access the Application

| Service | URL |
|---------|-----|
| **Frontend (App)** | http://localhost:3000 |
| **Backend API** | http://localhost:8000 |
| **API Docs** | http://localhost:8000/docs |
| **Health Check** | http://localhost:8000/health |

Open http://localhost:3000 in your browser to use the AOT Intelligence Center!

---

## 📁 Project Structure

```
aot-intelligence-center/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI entry point
│   │   ├── config.py            # Configuration
│   │   ├── routers/             # API endpoints (chat, upload, voice, crawl)
│   │   ├── services/            # Business logic (RAG, crawler, LLM, STT)
│   │   ├── models/              # Pydantic schemas
│   │   ├── core/                # ChromaDB, prompts, scheduler
│   │   └── utils/               # PDF, DOCX extractors, text processing
│   ├── data/                    # Persistent storage (auto-created)
│   ├── requirements.txt
│   └── .env.example
│
├── frontend/
│   ├── src/
│   │   ├── App.tsx              # Main React app
│   │   ├── components/
│   │   │   ├── Landing/         # 3D landing page (LiquidBackground, HeroSection)
│   │   │   └── Chat/            # Chat UI (ChatWindow, MessageBubble, ChatInput)
│   │   ├── context/             # Global app state
│   │   └── services/            # API client
│   ├── package.json
│   └── index.html
│
└── scripts/
    └── initial_crawl.py         # First-time website crawl
```

---

## 🔧 Troubleshooting

| Problem | Solution |
|---------|----------|
| `Module not found` | Run `pip install -r requirements.txt` with venv activated |
| `Gemini API Error` | Ensure GEMINI_API_KEY is correctly set in `.env` |
| `ChromaDB empty / no results` | Run re-index command above or `python scripts/initial_crawl.py` |
| `ImportError: cannot import 'cached_download'` | Run `pip install sentence-transformers>=3.0.0` |
| `Port 8000 in use` | Run `kill -9 $(lsof -ti:8000)` (macOS/Linux) |
| `npm install fails` | Ensure Node.js 18+ is installed |
| `Quota Exceeded` | Wait for minute/daily Gemini API quota to reset |
| Blank screen in browser | Check backend is running and no CORS errors in console |

---

## ⚡ Development Tips

1. **Auto-reload** — Backend auto-reloads when you save `.py` files (`--reload` flag)
2. **Hot reload** — Frontend hot-reloads when you save `.tsx` files (Vite HMR)
3. **Stop a server** — Press `Ctrl + C` in the terminal
4. **API testing** — Open http://localhost:8000/docs for interactive Swagger UI

---

## 🤖 AI Models Used

| Model | Purpose | Details |
|-------|---------|---------|
| Gemini 1.5 Flash | Main chat, reasoning, and vision | Generous Free Google API tier |
| BGE-large-en-v1.5 | Semantic embeddings | Runs locally (Fast) |
| Whisper base | Voice transcription | Runs locally (Fast) |

**Minimum RAM required:** 4 GB

---

## 🛡️ Domain Restriction

This system **only answers AOT-related questions**. Off-topic queries are politely rejected:

```
User: "What is the weather today?"
Bot: "I am the AOT Intelligence Center. I am bound to answer questions 
     and provide resources strictly related to the Academy of Technology."
```

---

*Built for Academy of Technology (https://aot.edu.in/) • Powered by Google Gemini API*
