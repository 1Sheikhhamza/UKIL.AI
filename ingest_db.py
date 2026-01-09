import os
import chromadb
from chromadb.utils import embedding_functions
from parse_acts import parse_html_to_chunks
from tqdm import tqdm

DATA_DIR = "download/acts_data"
CHROMA_PATH = "chroma_db"

def main():
    # 1. Initialize ChromaDB
    print(f"Initializing ChromaDB at {CHROMA_PATH}...")
    client = chromadb.PersistentClient(path=CHROMA_PATH)
    
    # Use sentence-transformers (default for Chroma is usually ONNX MiniLM, but let's be explicit if needed or use default)
    # The user plan mentioned sentence-transformers. Chroma's DefaultEmbeddingFunction uses it under the hood (or ONNX version).
    # We will use the default for simplicity and speed unless specific model requested.
    # Use multilingual model for Bengali/English support
    embedding_func = embedding_functions.SentenceTransformerEmbeddingFunction(
        model_name="sentence-transformers/paraphrase-multilingual-mpnet-base-v2"
    )
    
    try:
        client.delete_collection("ukil_laws")
        print("Deleted existing 'ukil_laws' collection.")
    except Exception:
        pass
        
    collection = client.get_or_create_collection(
        name="ukil_laws",
        embedding_function=embedding_func,
        metadata={"hnsw:space": "cosine"}
    )
    
    print("Collection 'ukil_laws' ready.")

    # 2. Get list of files
    files = [f for f in os.listdir(DATA_DIR) if f.endswith('.html')]
    print(f"Found {len(files)} acts to ingest.")
    
    batch_documents = []
    batch_metadatas = []
    batch_ids = []
    
    BATCH_SIZE = 50 # Chroma handles larger batches well, but let's be safe
    total_chunks = 0
    
    for filename in tqdm(files, desc="Processing files"):
        filepath = os.path.join(DATA_DIR, filename)
        try:
            chunks = parse_html_to_chunks(filepath)
            
            for idx, chunk in enumerate(chunks):
                # Prepare data for Chroma
                # ID format: act_id_section_id_index
                # Adding index ensures uniqueness even if section_id is duplicated (e.g. "0")
                distinct_id = f"{chunk['act_id']}_{chunk['section_id']}_{idx}"
                
                # Metadata
                # We flatten the dict for metadata
                meta = {
                    "act_id": chunk['act_id'],
                    "act_title": chunk['act_title'],
                    "section_id": chunk['section_id'],
                    "section_title": chunk['section_title']
                }
                
                # Content
                # effective content for embedding is the section title + text
                text_content = f"Act: {chunk['act_title']}\nSection {chunk['section_id']}: {chunk['section_title']}\n\n{chunk['content']}"
                
                batch_documents.append(text_content)
                batch_metadatas.append(meta)
                batch_ids.append(distinct_id)
                
                if len(batch_documents) >= BATCH_SIZE:
                    collection.upsert(
                        documents=batch_documents,
                        metadatas=batch_metadatas,
                        ids=batch_ids
                    )
                    total_chunks += len(batch_ids)
                    batch_documents = []
                    batch_metadatas = []
                    batch_ids = []
                    
        except Exception as e:
            print(f"Error processing {filename}: {e}")
            
    # Insert remaining
    if batch_documents:
        collection.upsert(
            documents=batch_documents,
            metadatas=batch_metadatas,
            ids=batch_ids
        )
        total_chunks += len(batch_ids)
        
    print(f"Ingestion complete. Total chunks stored: {total_chunks}")

if __name__ == "__main__":
    main()
