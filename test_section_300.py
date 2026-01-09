from rag_engine import RAGEngine

engine = RAGEngine()

# Test the exact user query
query = "summary of section 300 of penal code"

print(f"Testing query: '{query}'")
print(f"Parameters: top_k=30, re_rank_top_k=8\n")

results = engine.search(query, top_k=30, re_rank_top_k=8)

print(f"Found {len(results)} results:\n")

section_300_found = False
for i, r in enumerate(results):
    meta = r['metadata']
    print(f"Result {i+1} (Score: {r['score']:.4f})")
    print(f"  {meta['act_title']}")
    print(f"  Section {meta['section_id']}: {meta['section_title']}")
    
    if meta['section_id'] == '300' and 'Penal Code' in meta['act_title']:
        print("  ✅ THIS IS SECTION 300!")
        section_300_found = True
    print()

if not section_300_found:
    print("\n❌ Section 300 NOT in top 8 results!")
    print("\nLet me try with enhanced query preprocessing...")
    
    # Simulate what the app should do
    enhanced_query = "Section 300 Penal Code murder homicide"
    print(f"\nTrying enhanced: '{enhanced_query}'")
    results2 = engine.search(enhanced_query, top_k=30, re_rank_top_k=8)
    
    for i, r in enumerate(results2[:3]):
        meta = r['metadata']
        print(f"Result {i+1}: Section {meta['section_id']} - {meta['section_title']}")
        if meta['section_id'] == '300':
            print("  ✅ FOUND with enhanced query!")
