import os
import sys
from qdrant_client import QdrantClient
from sentence_transformers import SentenceTransformer
from qdrant_client.models import VectorParams, Distance

QDRANT_URL = os.environ.get("QDRANT_URL", "http://vector_db:6333")
COLLECTION_NAME = "project_files"

model = SentenceTransformer('all-MiniLM-L6-v2')
client = QdrantClient(url=QDRANT_URL)

if not client.collection_exists(COLLECTION_NAME):
    client.create_collection(
        collection_name=COLLECTION_NAME,
        vectors_config=VectorParams(size=384, distance=Distance.COSINE),
    )

# Walk the project directory (mounted at /workspace)
for root, dirs, files in os.walk("/workspace"):
    for file in files:
        if file.endswith(('.py', '.js', '.jsx', '.ts', '.tsx', '.yml', '.json')):
            path = os.path.join(root, file)
            try:
                with open(path, "r", errors="ignore") as f:
                    content = f.read()
                vector = model.encode(content).tolist()
                client.upsert(
                    collection_name=COLLECTION_NAME,
                    points=[{
                        "id": hash(path) % (10**9),
                        "vector": vector,
                        "payload": {"path": path, "content": content[:2000]}
                    }]
                )
            except Exception as e:
                print(f"Error indexing {path}: {e}")
print("Indexing complete.")
