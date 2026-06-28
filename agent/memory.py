import os
import json

MEMORY_FILE = "/app/memory.json"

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
