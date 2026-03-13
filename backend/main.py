import os
import sys
import json
import asyncio
import subprocess
from fastapi import FastAPI, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from typing import List, Optional
from langchain_ollama import OllamaLLM, OllamaEmbeddings
from langchain_community.vectorstores import Chroma
from langchain_classic.chains import RetrievalQA
from langchain_core.prompts import PromptTemplate
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="Local AI Support API")

# Absolute Path Stabilization
BASE_DIR = "c:/IT/Y-RAG"
DB_PATH = os.path.join(BASE_DIR, "data", "chroma_db")
DOCS_DIR = os.path.join(BASE_DIR, "data", "docs")
INGEST_SCRIPT = os.path.join(BASE_DIR, "scripts", "ingest.py")

# Options
LLM_MODEL = "qwen3.5:4b-q4_K_M"
EMBED_MODEL = "nomic-embed-text"

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global RAG state
vectorstore = None
qa_chain = None

def init_rag():
    global vectorstore, qa_chain
    print(f"Initializing RAG from: {DB_PATH}")
    if not os.path.exists(DB_PATH):
        print("Waiting for index creation...")
        return False
    
    try:
        embeddings = OllamaEmbeddings(model=EMBED_MODEL)
        vectorstore = Chroma(persist_directory=DB_PATH, embedding_function=embeddings)
        print(f"Loading LLM model: {LLM_MODEL}")
        llm = OllamaLLM(model=LLM_MODEL, streaming=True) # Enabled streaming
        
        prompt_template = """You are a Senior Factory Support AI. Use the following context to answer the question.

### CRITICAL RULES:
1. If the context contains "RECENT FACTORY KNOWLEDGE" or "OFFICIAL FACTORY UPDATE", prioritize it as the primary source of truth.
2. Use professional Markdown formatting. 
3. If providing a list of items or steps, always use a numbered or bulleted list.
4. SMART UPDATES: If the user provides new info for an existing topic (e.g. adding an app name), confirm the info and remind them to click "Add Knowledge" with the same title to update the record.

Context: 
{context}

Question: {question}

Helpful Answer:"""
        
        QA_CHAIN_PROMPT = PromptTemplate(
            template=prompt_template, input_variables=["context", "question"]
        )

        qa_chain = RetrievalQA.from_chain_type(
            llm=llm,
            chain_type="stuff",
            retriever=vectorstore.as_retriever(search_kwargs={"k": 6}), # Increased k for more context
            return_source_documents=True,
            chain_type_kwargs={"prompt": QA_CHAIN_PROMPT}
        )
        print("RAG System Ready.")
        return True
    except Exception as e:
        print(f"Init Error: {e}")
        return False

# Initial boot
init_rag()

class QueryRequest(BaseModel):
    prompt: str
    category: Optional[str] = "General"
    history: List[dict] = []

class QueryResponse(BaseModel):
    answer: str
    sources: List[str]

class CaptureRequest(BaseModel):
    title: str
    content: str
    category: Optional[str] = "General"

@app.get("/")
async def root():
    return {"status": "online", "rag_initialized": qa_chain is not None}

@app.post("/query", response_model=QueryResponse)
async def query_rag(request: QueryRequest):
    if not qa_chain: 
        if not init_rag():
            raise HTTPException(status_code=503, detail="RAG not ready")

    context_prompt = f"[Focus Area: {request.category}] Question: {request.prompt}"
    
    async def event_generator():
        # Get relevant documents first for context and sources
        docs = vectorstore.similarity_search(context_prompt, k=6)
        
        # LOGGING GAPS: If similarity is too low, log as a knowledge gap
        # Chroma docs don't always have score in similarity_search, 
        # but we can check if we got enough relevant chunks.
        if not docs or len(docs) < 2:
            gap_data = {"prompt": request.prompt, "category": request.category, "timestamp": str(asyncio.get_event_loop().time())}
            os.makedirs(os.path.join(BASE_DIR, "data", "analytics"), exist_ok=True)
            with open(os.path.join(BASE_DIR, "data", "analytics", "gaps.json"), "a") as f:
                f.write(json.dumps(gap_data) + "\n")

        sources = list(set([d.metadata.get("source") for d in docs]))
        
        # Format context for the prompt
        context_text = "\n\n".join([d.page_content for d in docs])
        
        # We manually construct the prompt to have full control over streaming tokens
        full_prompt = qa_chain.combine_documents_chain.llm_chain.prompt.format(
            context=context_text,
            question=context_prompt
        )

        # Stream the chunks
        first_token = True
        async for chunk in qa_chain.combine_documents_chain.llm_chain.llm.astream(full_prompt):
            if first_token:
                # Send sources in the first event
                yield f"data: {json.dumps({'sources': sources})}\n\n"
                first_token = False
            yield f"data: {json.dumps({'answer': chunk})}\n\n"

    return StreamingResponse(event_generator(), media_type="text/event-stream")

@app.get("/gaps")
async def get_gaps():
    gap_file = os.path.join(BASE_DIR, "data", "analytics", "gaps.json")
    if not os.path.exists(gap_file):
        return {"gaps": []}
    
    gaps = []
    with open(gap_file, "r") as f:
        for line in f:
            if line.strip():
                gaps.append(json.loads(line))
    return {"gaps": gaps[::-1]} # Return most recent first

@app.post("/capture")
async def capture_knowledge(request: CaptureRequest):
    # Ensure category-specific directory exists
    category_dir = os.path.join(DOCS_DIR, request.category)
    os.makedirs(category_dir, exist_ok=True)
    
    safe_title = "".join([c if c.isalnum() else "-" for c in request.title]).strip("-")
    filename = f"Captured-{safe_title}.md"
    
    # CONFLICT DETECTION: Search before saving
    conflict_docs = vectorstore.similarity_search(request.content, k=2)
    has_conflict = False
    if conflict_docs:
        # Simple heuristic: if the top doc is very different but about the same topic
        # For now, we'll just flag if there's any existing info that might overlap
        has_conflict = True # In a real app, we'd use LLM to compare
    
    # Check if the file exists in ANY subdirectory (Smart Management)
    existing_path = None
    for root, dirs, files in os.walk(DOCS_DIR):
        if filename in files:
            existing_path = os.path.join(root, filename)
            break
            
    file_path = os.path.join(category_dir, filename)
    is_update = existing_path is not None
    
    if is_update:
        # Smart Merge: Append new info to existing record
        with open(existing_path, "r", encoding="utf-8") as f:
            existing_content = f.read()
            
        clean_content = existing_content.split("---")[0].strip()
        final_content = f"""{clean_content}

### UPDATE: {request.title} (Added recently)
{request.content}

---
*RECENT FACTORY KNOWLEDGE. This record was updated via Smart Merge.*
"""
        # If the category changed, delete the old file location
        if existing_path != file_path:
            os.remove(existing_path)
    else:
        # Create new record
        final_content = f"""# OFFICIAL FACTORY UPDATE: {request.title}
*Category: {request.category}*

{request.content}

---
*RECENT FACTORY KNOWLEDGE. This record overrides previous instructions.*
"""
    
    with open(file_path, "w", encoding="utf-8") as f:
        f.write(final_content)
    
    await trigger_reindex()
    return {
        "status": "success", 
        "file": filename, 
        "type": "update" if is_update else "new", 
        "path": file_path,
        "conflict_warning": has_conflict
    }

@app.post("/reindex")
async def trigger_reindex():
    try:
        subprocess.run([sys.executable, INGEST_SCRIPT], check=True)
        init_rag()
        return {"status": "success"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
