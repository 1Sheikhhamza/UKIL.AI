import os
import chromadb
from chromadb.utils import embedding_functions
from parse_acts import parse_html_to_chunks
import sys

# PATHS
DATA_DIR = "download/acts_data"
CHROMA_PATH = "chroma_db"

def reingest_act(act_id):
    print(f"Initializing ChromaDB at {CHROMA_PATH}...")
    client = chromadb.PersistentClient(path=CHROMA_PATH)
    
    embedding_func = embedding_functions.SentenceTransformerEmbeddingFunction(
        model_name="sentence-transformers/paraphrase-multilingual-mpnet-base-v2"
    )
    
    collection = client.get_collection(
        name="ukil_laws",
        embedding_function=embedding_func
    )
    
    # 1. Find the file
    target_file = None
    files = [f for f in os.listdir(DATA_DIR) if f.endswith('.html')]
    for f in files:
        if f.startswith(f"Act_{act_id}_"):
            target_file = f
            break
            
    if not target_file:
        print(f"❌ File for Act {act_id} not found in {DATA_DIR}")
        return

    print(f"📂 Found File: {target_file}")
    
    # 2. Delete existing chunks for this act
    print(f"🗑️  Deleting existing chunks for Act {act_id}...")
    collection.delete(where={"act_id": str(act_id)})
    
    # 3. Parse and Insert
    filepath = os.path.join(DATA_DIR, target_file)
    print(f"⚙️  Parsing {filepath}...")
    chunks = parse_html_to_chunks(filepath)
    print(f"✅ Parsed {len(chunks)} chunks.")
    
    # Prepare for Ingestion
    ids = []
    docs = []
    metas = []
    
    for idx, chunk in enumerate(chunks):
        distinct_id = f"{chunk['act_id']}_{chunk['section_id']}_{idx}"
        
        meta = {
            "act_id": chunk['act_id'],
            "act_title": chunk['act_title'],
            "section_id": chunk['section_id'],
            "section_title": chunk['section_title']
        }
        
        text_content = f"Act: {chunk['act_title']}\nSection {chunk['section_id']}: {chunk['section_title']}\n\n{chunk['content']}"
        
        docs.append(text_content)
        metas.append(meta)
        ids.append(distinct_id)
        
    if docs:
        print(f"📥 Upserting {len(docs)} chunks into ChromaDB...")
        collection.upsert(
            documents=docs,
            metadatas=metas,
            ids=ids
        )
        print("🎉 Done!")
    else:
        print("⚠️  No chunks to insert.")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python ingest_single_act.py <act_id>")
    else:
        reingest_act(sys.argv[1])
