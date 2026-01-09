from rag_engine import RAGEngine

# Simulate what app.py does
engine = RAGEngine()

# User query
query = "Explain Section 7 of the Muslim Family Laws Ordinance"

# Simulate the corrected_prompt (in app.py this comes from Gemini spell check)
corrected_prompt = query

print(f"Query: {query}")
print(f"Corrected: {corrected_prompt}\n")

# This is what app.py calls
results = engine.search(corrected_prompt, top_k=15, re_rank_top_k=5)

print(f"Number of results: {len(results)}\n")

if results:
    for i, r in enumerate(results):
        meta = r['metadata']
        print(f"=== Result {i+1} (Score: {r.get('score', 'N/A')}) ===")
        print(f"Act: {meta['act_title']}")
        print(f"Section: {meta['section_id']} - {meta['section_title']}")
        print(f"Content preview: {r['content'][:200]}...")
        print()
else:
    print("NO RESULTS FOUND!")
