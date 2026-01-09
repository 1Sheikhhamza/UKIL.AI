from rag_engine import RAGEngine

def test():
    print("Initializing RAGEngine (this should load all embeddings)...")
    rag = RAGEngine()
    
    queries = [
        "ground of talaq", 
        "Talaq procedure notice chairman"
    ]
    
    for q in queries:
        print(f"\n--- Testing Query: '{q}' ---")
        results = rag.search(q, top_k=20, re_rank_top_k=5)
        
        found = False
        for r in results:
            print(f"[{r['score']:.4f}] {r['metadata']['act_title']} Sec {r['metadata']['section_id']}")
            if r['metadata']['act_id'] == '305' and r['metadata']['section_id'] == '7':
                found = True
        
        if found:
            print(f"SUCCESS: Section 7 retrieved for '{q}'")
        else:
            print(f"FAILURE: Section 7 NOT retrieved for '{q}'")

if __name__ == "__main__":
    test()
