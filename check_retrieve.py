from rag_engine import RAGEngine

# Use the class directly but modify it locally or just inspect with a custom function if possible.
# Actually I can just import RAGEngine, make an instance, and call search but I need to see the scores.
# The current search method filters them! 
# I should add a debug mode to RAGEngine or just copy the logic here.

import chromadb
from chromadb.utils import embedding_functions
from sentence_transformers import CrossEncoder

CHROMA_PATH = "chroma_db"

def check(query):
    print(f"Query: {query}")
    client = chromadb.PersistentClient(path=CHROMA_PATH)
    embedding_func = embedding_functions.SentenceTransformerEmbeddingFunction(model_name="all-MiniLM-L6-v2")
    collection = client.get_collection(name="ukil_laws", embedding_function=embedding_func)
    cross_encoder = CrossEncoder('cross-encoder/ms-marco-MiniLM-L-6-v2')
    
    # 1. Retrieve
    results = collection.query(query_texts=[query], n_results=20)
    
    if not results['documents'][0]:
        print("No results from Chroma.")
        return

    docs = results['documents'][0]
    metas = results['metadatas'][0]
    ids = results['ids'][0]
    
    candidates = []
    for i in range(len(docs)):
        candidates.append({'content': docs[i], 'metadata': metas[i]})
        
    # 2. Re-rank
    pairs = [[query, c['content']] for c in candidates]
    scores = cross_encoder.predict(pairs)
    
    zipped = sorted(zip(scores, candidates), key=lambda x: x[0], reverse=True)
    
    print("\nTop Results (Raw Scores):")
    for score, cand in zipped[:10]:
        print(f"[{score:.4f}] {cand['metadata']['act_title']} - Sec {cand['metadata']['section_id']}")
        # print(f"Content: {cand['content'][:50]}...")

if __name__ == "__main__":
    check("Talaq procedure notice chairman")
    check("section 7 muslim family laws") 
