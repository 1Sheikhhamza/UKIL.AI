import chromadb
from chromadb.utils import embedding_functions
from sentence_transformers import CrossEncoder
import numpy as np

CHROMA_PATH = "chroma_db"
TARGET_ID = "305_7_6"
QUERY = "ground of talaq"

def debug():
    # Setup
    client = chromadb.PersistentClient(path=CHROMA_PATH)
    emp = embedding_functions.SentenceTransformerEmbeddingFunction(model_name="all-MiniLM-L6-v2")
    collection = client.get_collection(name="ukil_laws", embedding_function=emp)
    
    print(f"Querying for: '{QUERY}'")
    
    # 1. Check raw retrieval with explicit embeddings
    print("Generating query embedding manually...")
    q_emb = emp([QUERY])
    
    results = collection.query(
        query_embeddings=q_emb,
        n_results=20,
        include=["metadatas", "documents", "distances"]
    )
    
    ids = results['ids'][0]
    distances = results['distances'][0]
    
    print("\n--- Raw Chroma Results (Top 20) ---")
    found_target = False
    for i, doc_id in enumerate(ids):
        print(f"{i+1}. {doc_id} (Dist: {distances[i]:.4f}) - {results['metadatas'][0][i]['act_title']} Sec {results['metadatas'][0][i]['section_id']}")
        if doc_id == TARGET_ID:
            found_target = True
            
    if not found_target:
        print(f"\n[!] Target {TARGET_ID} NOT found in top 20.")
        
        # 2. Force fetch the target and calculate manual distance
        target_data = collection.get(ids=[TARGET_ID], include=["embeddings", "documents"])
        if not target_data['ids']:
            print("Target ID not found in DB??")
            return
            
        # We need to manually embed the query to compare
        # The embedding function instance 'emp' is a callable that takes input_texts
        q_embed = emp([QUERY])[0]
        d_embed = target_data['embeddings'][0]
        
        # Calculate Cosine Distance
        # Chroma uses 1 - cosine_similarity for cosine distance
        # Cosine Sim = dot(A, B) / (norm(A) * norm(B))
        
        # sentence-transformers embeddings are usually normalized, but let's be safe
        q_norm = q_embed / np.linalg.norm(q_embed)
        d_norm = d_embed / np.linalg.norm(d_embed)
        
        cosine_sim = np.dot(q_norm, d_norm)
        cosine_dist = 1 - cosine_sim
        
        print(f"\n--- Manual Distance Check ---")
        print(f"Manual Cosine Distance to {TARGET_ID}: {cosine_dist:.4f}")
        print("Comparison: Is this distance larger than the 20th result?")
        if len(distances) > 0:
            print(f"20th Result Distance: {distances[-1]:.4f}")
            
    # 3. Brute Force Search
    print("\n--- Brute Force Search (Linear Scan) ---")
    all_data = collection.get(include=["embeddings", "metadatas", "documents"])
    all_embs = np.array(all_data['embeddings'])
    all_ids = all_data['ids']
    
    # Normalize
    # sentence-transformers already normalized? usually. but let's do it.
    all_embs_norm = all_embs / np.linalg.norm(all_embs, axis=1, keepdims=True)
    q_norm = q_emb[0] / np.linalg.norm(q_emb[0])
    
    # Dot product
    sims = np.dot(all_embs_norm, q_norm)
    dists = 1 - sims
    
    # Get top 5 indices
    top_indices = np.argsort(dists)[:10]
    
    found_in_bf = False
    print("Top 10 Brute Force matches:")
    for idx in top_indices:
        did = all_ids[idx]
        dist = dists[idx]
        meta = all_data['metadatas'][idx]
        print(f"{did} (Dist: {dist:.4f}) - {meta['act_title']} Sec {meta['section_id']}")
        if did == TARGET_ID:
            found_in_bf = True
            
    if found_in_bf:
        print(f"\n[+] Target {TARGET_ID} FOUND in Brute Force top 10.")
    else:
        print(f"\n[!] Target {TARGET_ID} NOT found in Brute Force top 10.")
    
    print("\n--- Cross-Encoder Score Check ---")
    # Fetch content for scoring
    target_data = collection.get(ids=[TARGET_ID], include=["documents"])
    if target_data['documents']:
        doc_content = target_data['documents'][0]
        ce = CrossEncoder('cross-encoder/ms-marco-MiniLM-L-6-v2')
        score = ce.predict([QUERY, doc_content])
        print(f"Cross-Encoder Score for '{QUERY}' vs {TARGET_ID}: {score:.4f}")
    else:
        print(f"Could not find document {TARGET_ID} for scoring.")
    
    # Check what the original check_retrieve found
    # If the score is high here, but low in check_retrieve, then check_retrieve wasn't testing this doc.

if __name__ == "__main__":
    debug()
