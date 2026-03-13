import os
from langchain_ollama import OllamaEmbeddings
from langchain_community.vectorstores import Chroma

DB_PATH = "c:/IT/Y-RAG/data/chroma_db"
EMBED_MODEL = "nomic-embed-text"

embeddings = OllamaEmbeddings(model=EMBED_MODEL)
vectorstore = Chroma(persist_directory=DB_PATH, embedding_function=embeddings)

query = "What are the app names we use"
docs = vectorstore.similarity_search(query, k=5)

print(f"Query: {query}")
print(f"Results found: {len(docs)}")
for i, doc in enumerate(docs):
    print(f"\n[{i+1}] Source: {doc.metadata.get('source')}")
    print(f"Content snippet: {doc.page_content[:200]}...")
