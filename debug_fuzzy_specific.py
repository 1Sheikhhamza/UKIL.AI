from rag_engine import RAGEngine
import difflib
import re

print("Initializing Engine...")
engine = RAGEngine()

# Simulate app.py logic
original_prompt = "what is in section 10 of specific releif act"
corrected_prompt = original_prompt # Check what happens if correction fails/is same

print(f"\nQuery: {corrected_prompt}")

# 1. Preprocessing Checks
search_query = corrected_prompt
section_match = re.search(r'section\s+(\d+|[IVXLCDM]+)', corrected_prompt, re.IGNORECASE)

if section_match:
    section_num = section_match.group(1)
    print(f"Detected Section: {section_num}")
    
    all_acts = engine.get_all_acts()
    detected_acts = []
    query_lower = corrected_prompt.lower()
    
    print(f"Total Acts in DB: {len(all_acts)}")
    
    for act_title in all_acts.keys():
        clean_title = act_title.lower()
        clean_title = clean_title.replace("the ", "").split(",")[0].strip()
        clean_title = clean_title.replace("act", "").replace("ordinance", "").replace("code", "").strip()
        
        if "specific relief" in act_title.lower():
            print(f"DEBUG: Processing '{act_title}' -> Clean: '{clean_title}'")
        
        if len(clean_title) > 3:
            act_tokens = clean_title.split()
            query_tokens = query_lower.split()
            
            matches = 0
            for at in act_tokens:
                close_matches = difflib.get_close_matches(at, query_tokens, n=1, cutoff=0.8)
                if close_matches:
                    matches += 1
                elif at in query_lower:
                    matches += 1
            
            if len(act_tokens) >= 2 and matches >= len(act_tokens):
                detected_acts.append(act_title)
                print(f"   => MATCH FOUND: {act_title}")
            elif len(act_tokens) == 1 and matches == 1:
                detected_acts.append(act_title)
                print(f"   => MATCH FOUND: {act_title}")

    if detected_acts:
        act_name = detected_acts[0]
        search_query = f"Section {section_num} {act_name}"
        print(f"\nConstructed Optimized Query: '{search_query}'")
    else:
        print("\n❌ NO ACT DETECTED via Fuzzy Match")
        search_query = f"Section {section_num}"

print(f"\nFinal Search Query: '{search_query}'")

print("\n--- Executing Search ---")
results = engine.search(search_query, top_k=20, re_rank_top_k=10)

found_sec_10 = False
for i, r in enumerate(results):
    meta = r['metadata']
    print(f"Result {i+1}: {meta['act_title']} (Section {meta['section_id']}) - Score: {r['score']:.4f}")
    if meta['section_id'] == '10' and "Specific Relief" in meta['act_title']:
        found_sec_10 = True
        print("✅✅✅ FOUND SECTION 10!")

if not found_sec_10:
    print("❌ Section 10 NOT FOUND in top results")
