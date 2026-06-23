import os
import json
from qdrant_client import QdrantClient
from sentence_transformers import SentenceTransformer

MEMORY_FILE = "/app/memory.json"
QDRANT_URL = os.environ.get("QDRANT_URL", "http://vector_db:6333")
COLLECTION_NAME = "project_files"

model = SentenceTransformer('all-MiniLM-L6-v2')
qdrant = QdrantClient(url=QDRANT_URL)

def load_memory():
    if os.path.exists(MEMORY_FILE):
        with open(MEMORY_FILE, "r") as f:
            return json.load(f)
    return {"files": {}, "fixes": [], "schemas": [], "conventions": []}

def save_memory(memory):
    with open(MEMORY_FILE, "w") as f:
        json.dump(memory, f, indent=2)

def store_file(path, content):
    mem = load_memory()
    mem["files"][path] = content
    save_memory(mem)

def store_fix(code_before, error, code_after):
    mem = load_memory()
    mem["fixes"].append({"before": code_before, "error": error, "after": code_after})
    save_memory(mem)

def get_similar_fix(error_msg):
    mem = load_memory()
    for fix in reversed(mem["fixes"]):
        if fix["error"] in error_msg:
            return fix["after"]
    return None

def query_similar_code(query_text: str, top_k=3):
    vec = model.encode(query_text).tolist()
    results = qdrant.search(collection_name=COLLECTION_NAME, query_vector=vec, limit=top_k)
    return [hit.payload["content"] for hit in results]
