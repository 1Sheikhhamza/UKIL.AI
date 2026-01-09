from rag_engine import RAGEngine

engine = RAGEngine()

# Test the exact user query
query = "section 7 বাণিজ্যিক আদালত অধ্যাদেশ"

print(f"Testing query: '{query}'")
print(f"Using multilingual model: paraphrase-multilingual-mpnet-base-v2\n")

results = engine.search(query, top_k=30, re_rank_top_k=10)

print(f"Found {len(results)} results:\n")

found_1594 = False
for i, r in enumerate(results):
    meta = r['metadata']
    print(f"Result {i+1} (Score: {r['score']:.4f})")
    print(f"  Act ID: {meta['act_id']}")
    print(f"  Act: {meta['act_title'][:80]}")
    print(f"  Section: {meta['section_id']} - {meta['section_title'][:60]}")
    
    if meta['act_id'] == '1594':
        print("  ✅✅✅ THIS IS ACT 1594 - বাণিজ্যিক আদালত অধ্যাদেশ!")
        found_1594 = True
    print()

if not found_1594:
    print("\n❌ Act 1594 NOT FOUND in results!")
    print("\nLet me try with just 'বাণিজ্যিক আদালত মধ্যস্থতা'...")
    results2 = engine.search("বাণিজ্যিক আদালত মধ্যস্থতা", top_k=30, re_rank_top_k=10)
    
    for i, r in enumerate(results2[:5]):
        meta = r['metadata']
        if meta['act_id'] == '1594':
            print(f"  ✅ Found in alternate search at position {i+1}!")
            break
