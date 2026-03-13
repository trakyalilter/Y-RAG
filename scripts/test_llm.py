import sys
import os
from langchain_ollama import OllamaLLM

model_name = "qwen3.5:4b-q4_K_M"
print(f"Testing LLM model '{model_name}'...")
try:
    llm = OllamaLLM(model=model_name)
    response = llm.invoke("Hi")
    print(f"Success! Response: {response}")
except Exception as e:
    print(f"Error: {e}")
    sys.exit(1)
