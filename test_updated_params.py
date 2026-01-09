from rag_engine import RAGEngine

# Test with updated parameters
engine = RAGEngine()

query = "Explain Section 7 of the Muslim Family Laws Ordinance, 1961"

print(f"Testing query: {query}")
print(f"Parameters: top_k=30, re_rank_top_k=8\n")

results = engine.search(query, top_k=30, re_rank_top_k=8)

print(f"Found {len(results)} results after re-ranking:\n")

for i, r in enumerate(results):
    meta = r['metadata']
    print(f"Result {i+1} (Score: {r['score']:.4f})")
    print(f"  Act: {meta['act_title']}")
    print(f"  Section: {meta['section_id']} - {meta['section_title']}")
    if meta['section_id'] == '7' and 'Muslim Family' in meta['act_title']:
        print("  >>> THIS IS SECTION 7 OF MFLO! <<<")
    print()
