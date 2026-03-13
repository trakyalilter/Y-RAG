import os
import shutil
from langchain_community.document_loaders import PyPDFLoader, TextLoader, DirectoryLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_ollama import OllamaEmbeddings
from langchain_community.vectorstores import Chroma

# Absolute paths
BASE_DIR = "c:/IT/Y-RAG"
DOCS_PATH = os.path.join(BASE_DIR, "data", "docs")
DB_PATH = os.path.join(BASE_DIR, "data", "chroma_db")
EMBED_MODEL = "nomic-embed-text"

def ingest_docs():
    print(f"Loading documents from {DOCS_PATH}...")
    
    if not os.path.exists(DOCS_PATH):
        print(f"Error: {DOCS_PATH} does not exist.")
        return

    # Loaders
    pdf_loader = DirectoryLoader(DOCS_PATH, glob="**/*.pdf", loader_cls=PyPDFLoader)
    txt_loader = DirectoryLoader(DOCS_PATH, glob="**/*.txt", loader_cls=TextLoader, loader_kwargs={"encoding": "utf-8"})
    md_loader = DirectoryLoader(DOCS_PATH, glob="**/*.md", loader_cls=TextLoader, loader_kwargs={"encoding": "utf-8"})
    
    docs = []
    docs.extend(pdf_loader.load())
    docs.extend(txt_loader.load())
    docs.extend(md_loader.load())
    
    if not docs:
        print("No documents found to index.")
        return

    # PRIORITY ENHANCEMENT:
    # We enrich captured documents with more repetitive keywords to ensure 
    # semantic search captures them for common questions.
    for doc in docs:
        filename = os.path.basename(doc.metadata.get("source", "Unknown"))
        doc.metadata["source"] = filename
        
        if filename.startswith("Captured-"):
            # Repeat the title and add a "Master Record" flag to boost similarity
            title = filename.replace("Captured-", "").replace(".md", "").replace("-", " ")
            boost_text = f"OFFICIAL FACTORY UPDATE: {title}. {title}. {title}.\n"
            doc.page_content = boost_text + doc.page_content
            print(f"Applied boost to: {filename}")

    print(f"Loaded {len(docs)} documents. Splitting into chunks...")
    
    # Using smaller chunks for captured notes to keep them dense
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
    splits = text_splitter.split_documents(docs)
    
    print(f"Created {len(splits)} chunks. Initializing embeddings and vector store...")
    
    embeddings = OllamaEmbeddings(model=EMBED_MODEL)
    
    # Force a clean create
    vectorstore = Chroma.from_documents(
        documents=splits,
        embedding=embeddings,
        persist_directory=DB_PATH
    )
    
    print(f"Successfully indexed documents into {DB_PATH}")

if __name__ == "__main__":
    ingest_docs()
