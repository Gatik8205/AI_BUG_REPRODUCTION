# AI Bug Reproduction System
> Jaypee University of Engineering and Technology — Major Project CS218

---

## Project Structure

```
ai-bug-system/
├── backend/
│   ├── app.py                  ← Flask entry point
│   ├── database.py             ← SQLite setup
│   ├── requirements.txt
│   ├── routes/
│   │   ├── analyze.py          ← POST /api/analyze
│   │   ├── reproduce.py        ← POST /api/reproduce
│   │   ├── fix.py              ← POST /api/fix
│   │   ├── history.py          ← GET  /api/history
│   │   └── testgen.py          ← POST /api/testgen
│   └── services/
│       ├── analyzer.py         ← AST static analysis logic
│       ├── sandbox.py          ← Docker execution logic
│       ├── ai_fix.py           ← Llama 3 fix generation
│       └── test_generator.py   ← AI test generation
│
└── frontend/
    ├── src/
    │   ├── App.jsx             ← Layout + tab navigation
    │   ├── App.css             ← Global styles
    │   ├── main.jsx            ← React entry point
    │   ├── api/client.js       ← All API calls in one place
    │   └── pages/
    │       ├── AnalyzerPage.jsx  ← Main code analysis UI
    │       └── HistoryPage.jsx   ← Past reports
    ├── index.html
    ├── vite.config.js
    └── package.json
```

---

## Setup — Step by Step

### Prerequisites
Install these first (one-time):
- [Python 3.11+](https://python.org)
- [Node.js 18+](https://nodejs.org)
- [Docker Desktop](https://docs.docker.com/get-docker/) — for the sandbox
- [Ollama](https://ollama.com) — to run Llama 3 locally (Phase 4)

---

### 1. Start the Backend (Flask)

```bash
cd ai-bug-system/backend

# Create a virtual environment
python -m venv venv

# Activate it
# On Windows:
venv\Scripts\activate
# On Mac/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Start Flask
python app.py
```

Flask will run on **http://localhost:5000**

---

### 2. Start the Frontend (React)

Open a **new terminal**:

```bash
cd ai-bug-system/frontend

# Install dependencies (first time only)
npm install

# Start the dev server
npm run dev
```

React will run on **http://localhost:3000**

---

### 3. Setup Ollama + Llama 3 (Phase 4 — do this later)

```bash
# Install Ollama from https://ollama.com, then:
ollama serve          # starts the Ollama server
ollama pull llama3    # downloads Llama 3 (~4GB)
```

The `/api/fix` and `/api/testgen` endpoints will work without this (they return
a helpful message). Once Ollama is running, they automatically use the real model.

---

### 4. Setup Docker (for /api/reproduce)

1. Install Docker Desktop and make sure it's **running**
2. Pull the Python image: `docker pull python:3.11-alpine`
3. The `/api/reproduce` endpoint will automatically detect and use Docker.
   Without Docker it falls back to running Python directly (dev mode only).

---

## Testing the APIs manually

Once Flask is running you can test endpoints with curl:

```bash
# Analyze buggy Python code
curl -X POST http://localhost:5000/api/analyze \
  -H "Content-Type: application/json" \
  -d '{"code": "def f(x=[]): return x", "language": "python"}'

# Run code in sandbox
curl -X POST http://localhost:5000/api/reproduce \
  -H "Content-Type: application/json" \
  -d '{"code": "print(1 + 1)", "language": "python"}'
```

---

## Build Phases

| Phase | Feature | Status |
|-------|---------|--------|
| 1 | Flask backend + React frontend skeleton | ✅ Done |
| 2 | AST static analysis (Python, Java, C++) | ✅ Done |
| 3 | Docker sandbox execution | ✅ Ready (needs Docker) |
| 4 | Llama 3 AI fix suggestions | ✅ Ready (needs Ollama) |
| 5 | CodeBERT ML bug classification | 🔜 Phase 2 upgrade |

---

## Team:-
- Abhinav Gautam — 231B004
- Devansh Singh — 231B096
- Gatik Yadav   — 231B115