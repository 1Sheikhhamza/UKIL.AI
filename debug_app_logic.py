from rag_engine import RAGEngine
import re

# Simulate app.py logic
print("Initializing Engine...")
engine = RAGEngine()

prompt = "what is in section 10 of specific releif act"
print(f"\nQuery: {prompt}")

# 0. Correction Logic check
corrected_prompt = prompt
has_bengali = bool(re.search(r'[\u0980-\u09FF]', prompt))
print(f"Has Bengali: {has_bengali}")

if not has_bengali:
    print("Would run correction...")
else:
    print("Skipping correction (Bengali detected)")

# 1. Preprocessing Logic check
search_query = corrected_prompt
if not has_bengali:
    print("Would run English preprocessing...")
else:
    print("Skipping preprocessing (Bengali detected)")
    print("Toast: 🔍 Searching in Bengali...")

print(f"Final Search Query: '{search_query}'")

# Execute Search
print("\nExecuting Search...")
results = engine.search(search_query, top_k=30, re_rank_top_k=8)

print(f"Results Found: {len(results)}")

if not results:
    print("❌ NO RESULTS FOUND!")
else:
    # 2. Build Context String
    context_str = ""
    for i, r in enumerate(results):
        meta = r['metadata']
        print(f"\nResult {i+1}:")
        print(f"  Title: {meta.get('act_title')}")
        print(f"  Section: {meta.get('section_id')}")
        print(f"  Score: {r.get('score')}")
        
        source_url = f"http://bdlaws.minlaw.gov.bd/act-{meta['act_id']}.html"
        context_str += f"Source {i+1}: {meta['act_title']} (Section {meta['section_id']})\n"
        context_str += f"URL: {source_url}\n"
        context_str += f"Content: {r['content'][:50]}...\n\n"

    print("\n--- CONTEXT STRING START ---")
    print(context_str)
    print("--- CONTEXT STRING END ---")

act_stats = engine.get_act_info(corrected_prompt)
print(f"\nAct Stats: {act_stats}")
