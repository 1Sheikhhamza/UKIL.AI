# Test direct retrieval by adding relevant keywords
from rag_engine import RAGEngine

engine = RAGEngine()

# The section content includes "মধ্যস্থতা" (mediation/arbitration)
# Let's try with those keywords
query = "section 7 mediation arbitration commercial"

print(f"Query: {query}\n")
results = engine.search(query, top_k=30, re_rank_top_k=10)

for i, r in enumerate(results):
    meta = r['metadata']
    print(f"Result {i+1} (Score: {r['score']:.4f})")
    print(f"  Act ID: {meta['act_id']}")
    print(f"  Act: {meta['act_title'][:60]}")
    print(f"  Section: {meta['section_id']} - {meta['section_title']}")
    if meta['act_id'] == '1594':
        print("  ✅✅✅ THIS IS ACT 1594!")
    print()
