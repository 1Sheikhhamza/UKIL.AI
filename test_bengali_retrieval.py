from rag_engine import RAGEngine

engine = RAGEngine()

# Test different queries
queries = [
    "section 7 বাণিজ্যিক আদালত",
    "section 7 commercial court ordinance 2026",
    "section 7 act 1594",
    "বাণিজ্যিক আদালত মধ্যস্থতা arbitration"
]

for query in queries:
    print(f"\n{'='*80}")
    print(f"Query: {query}")
    print('='*80)
    
    results = engine.search(query, top_k=30, re_rank_top_k=5)
    
    if results:
        print(f"Found {len(results)} results:\n")
        for i, r in enumerate(results[:3]):
            meta = r['metadata']
            print(f"Result {i+1} (Score: {r['score']:.4f})")
            print(f"  Act: {meta['act_title']}")
            print (f"  Section: {meta['section_id']} - {meta['section_title']}")
            if meta['act_id'] == '1594' and meta['section_id'] == '7':
                print("  ✅ THIS IS THE TARGET SECTION!")
            print()
    else:
        print("No results found!")
