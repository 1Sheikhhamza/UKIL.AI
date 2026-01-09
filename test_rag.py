from rag_engine import RAGEngine

# Create a fresh instance
engine = RAGEngine()

# Test search
query = "Section 7 Muslim Family Laws Ordinance talaq"
results = engine.search(query, top_k=5, re_rank_top_k=5)

print(f"RAG Engine search results for: '{query}'")
print(f"Found {len(results)} results\n")

for i, r in enumerate(results):
    meta = r['metadata']
    print(f"--- Result {i+1} (Score: {r['score']:.4f}) ---")
    print(f"Act: {meta['act_title']}")
    print(f"Section: {meta['section_id']} - {meta['section_title']}")
    print(f"Preview: {r['content'][:150]}...")
    print()
