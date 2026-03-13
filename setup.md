# Y-RAG Project Setup Guide

This guide provides instructions on how to set up the Y-RAG environment for development and production use.

## Prerequisites
- **Python 3.10+** (Recommend using a virtual environment)
- **Node.js 18+** (For the frontend)
- **Ollama**: Required for running the LLM and Embedding models locally.
    - [Download Ollama](https://ollama.com/)
    - Pull required models:
      ```bash
      ollama pull qwen3.5:4b-q4_K_M
      ollama pull nomic-embed-text
      ```

## Backend Setup (Python)
1. Navigate to the root directory.
2. Create and activate a virtual environment:
   ```bash
   python -m venv env
   .\env\Scripts\activate  # Windows
   source env/bin/activate  # Linux/Mac
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Start the backend server:
   ```bash
   python backend/main.py
   ```
   *The server will run on `http://127.0.0.1:8000`.*

## Frontend Setup (Vite / React)
1. Navigate to the `frontend/` directory.
2. Install dependencies:
   ```bash
   npm install
   ```
3. Start the development server:
   ```bash
   npm run dev
   ```
   *The UI will be available at `http://localhost:3000` (or the port specified by Vite).*

## Configuration
- **Model Storage**: If you want to move Ollama models to a different drive (e.g., `F:`), set the `OLLAMA_MODELS` environment variable.
- **Data Docs**: All application knowledge should be placed in `data/docs/` in Markdown format.

## Indexing Documents
To update the vector database after adding new documents:
```bash
# Via terminal
Invoke-RestMethod -Uri "http://127.0.0.1:8000/reindex" -Method Post
```

## Testing
Use the provided scripts in the `scripts/` folder to verify connectivity:
```bash
python scripts/test_api.py
```
