# Local AI Support System (Factory RAG)

A local RAG (Retrieval-Augmented Generation) system for factory environments.

## Prerequisites

- [Ollama](https://ollama.com/) installed and running.
- Qwen model pulled: `ollama pull qwen2.5:1.5b`
- Python 3.9+
- Node.js & npm

## Setup Instructions

### 1. Backend Setup

1. Open a terminal in the project root.
2. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

3. Place your documentation files (PDF, MD, TXT) in `data/docs/`.
4. Run the initial indexing script:

   ```bash
   python scripts/ingest.py
   ```

5. Start the FastAPI server:

   ```bash
   .\env\Scripts\python.exe backend/main.py
   ```

### 2. Frontend Setup

1. Open a new terminal in the `frontend/` directory.
2. Install dependencies:

   ```bash
   npm install
   ```

3. Start the development server:

   ```bash
   npm run dev
   ```

## Architecture

- **Backend:** FastAPI, LangChain, ChromaDB.
- **Frontend:** React + Vite (Industrial Theme).
- **LLM:** Local Ollama instance (Qwen).
- **Security:** 100% local, no data leaves the factory network.

## API Usage

Other factory apps can query the system programmatically:

```bash
curl -X POST http://localhost:8000/query \
     -H "Content-Type: application/json" \
     -d "{\"prompt\": \"How do I clear a 404 error?\", \"history\": []}"
```
