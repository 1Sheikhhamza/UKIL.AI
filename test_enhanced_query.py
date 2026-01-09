from rag_engine import RAGEngine

engine = RAGEngine()

# Test the ENHANCED query (what our preprocessing produces)
enhanced_query = "Section 7 Muslim Family"

print(f"Testing enhanced query: '{enhanced_query}'")
print(f"Parameters: top_k=30, re_rank_top_k=8\n")

results = engine.search(enhanced_query, top_k=30, re_rank_top_k=8)

print(f"Found {len(results)} results:\n")

for i, r in enumerate(results):
    meta = r['metadata']
    print(f"Result {i+1} (Score: {r['score']:.4f})")
    print(f"  {meta['act_title']}")
    print(f"  Section {meta['section_id']}: {meta['section_title']}")
    
    if meta['section_id'] == '7' and 'Muslim Family' in meta['act_title']:
        print("  ✅ THIS IS SECTION 7 OF MFLO!")
    print()
