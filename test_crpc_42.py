from rag_engine import RAGEngine

engine = RAGEngine()

# Test user's query
query = "give me the summery of setion 42 of code of criminal procedure"

print(f"Testing query: '{query}'")
results = engine.search(query, top_k=30, re_rank_top_k=8)

print(f"\nFound {len(results)} results:\n")

found_42 = False
for i, r in enumerate(results):
    meta = r['metadata']
    print(f"Result {i+1} (Score: {r['score']:.4f})")
    print(f"  Section {meta['section_id']}: {meta['section_title']}")
    print(f"  {meta['act_title']}")
    
    if meta['section_id'] == '42' and 'Criminal Procedure' in meta['act_title']:
        print("  ✅ THIS IS SECTION 42 OF CrPC!")
        found_42 = True
    print()

if not found_42:
    print("\n❌ Section 42 NOT in results!")
    print("\nTrying with enhanced query...")
    enhanced = "Section 42 Criminal Procedure public assist police"
    print(f"Enhanced: '{enhanced}'")
    results2 = engine.search(enhanced, top_k=30, re_rank_top_k=8)
    
    for i, r in enumerate(results2[:3]):
        meta = r['metadata']
        print(f"\nResult {i+1}: Section {meta['section_id']} - {meta['section_title']}")
        if meta['section_id'] == '42':
            print("  ✅ FOUND with enhanced query!")
