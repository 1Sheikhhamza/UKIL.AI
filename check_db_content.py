import chromadb
from chromadb.config import Settings
import os

DB_DIR = "chroma_db"

def check_db():
    if not os.path.exists(DB_DIR):
        print("ChromaDB directory not found.")
        return

    client = chromadb.PersistentClient(path=DB_DIR)
    collection = client.get_collection(name="ukil_laws")
    
    # query for metadata where act_id is 305 and section_id is 7
    # Note: metadata is stored as strings usually.
    
    print("Querying for Act 305...")
    
    # Get all items for Act 305 to be sure.
    # chromadb 'get' can filter by where clause on metadata
    results = collection.get(
        where={"act_id": "305"}
    )
    
    if not results['ids']:
        print("No chunks found for Act 305.")
        return

    print(f"Found {len(results['ids'])} chunks for Act 305.")
    
    found_sec_7 = False
    for i, meta in enumerate(results['metadatas']):
        if meta['section_id'] == '7':
            print("\nFOUND SECTION 7 IN DB:")
            print(f"ID: {results['ids'][i]}")
            print(f"Metadata: {meta}")
            print(f"Document Preview: {results['documents'][i][:100]}...")
            found_sec_7 = True
            
    if not found_sec_7:
        print("\nSECTION 7 NOT FOUND IN DB!")
        print("Sections present:", sorted(list(set(m['section_id'] for m in results['metadatas']))))

if __name__ == "__main__":
    check_db()
