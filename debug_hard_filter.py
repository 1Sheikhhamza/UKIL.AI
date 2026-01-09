from rag_engine import RAGEngine
import difflib
import re
import numpy as np

print("Initializing Engine...")
engine = RAGEngine()

# 1. Test Hard Filter Directly
print("\n--- TEST 1: Direct Filter Check ---")
print("Searching with act_id='36' and section_id='10'...")
results = engine.search("irrelevant query content", act_id="36", section_id="10")
print(f"Direct Filter Results: {len(results)}")
for r in results:
    print(f"  Found: {r['metadata']['act_title']} Sec {r['metadata']['section_id']}")
    print(f"  Content: {r['content']}")

if not results:
    print("❌ Direct Filter Failed!")
else:
    print("✅ Direct Filter Works on Engine level")

# 2. Test App.py Fuzzy Logic Flow
print("\n--- TEST 2: App.py Logic Simulation ---")
prompt = "what is in section 10 of specific releif act"
# prompt = "what is in section 10 of specific relief act" # Check correct spelling too
corrected_prompt = prompt 

all_acts = engine.get_all_acts()
detected_acts = []
query_lower = corrected_prompt.lower()

print(f"Query: '{query_lower}'")

# Fuzzy Logic from App.py
for act_title in all_acts.keys():
    clean_title = act_title.lower()
    clean_title = clean_title.replace("the ", "").split(",")[0].strip()
    clean_title = clean_title.replace("act", "").replace("ordinance", "").replace("code", "").strip()
    
    # Debug print for specific relief
    if "specific relief" in act_title.lower():
        print(f"Checking Act: '{act_title}' -> Clean: '{clean_title}'")
        
    if len(clean_title) > 3:
        act_tokens = clean_title.split()
        query_tokens = query_lower.split()
        
        matches = 0
        for at in act_tokens:
            close_matches = difflib.get_close_matches(at, query_tokens, n=1, cutoff=0.8)
            if close_matches:
                matches += 1
                if "specific relief" in act_title.lower():
                     print(f"  Mathed token '{at}' with '{close_matches[0]}'")
            elif at in query_lower: 
                matches += 1
                if "specific relief" in act_title.lower():
                     print(f"  Matched token '{at}' (substring)")
        
        if len(act_tokens) >= 2 and matches >= len(act_tokens):
            detected_acts.append(act_title)
        elif len(act_tokens) == 1 and matches == 1:
            detected_acts.append(act_title)

print(f"\nDetected Acts: {detected_acts}")

target_act_id = None
target_section_id = None

if detected_acts:
    act_name = detected_acts[0]
    target_act_id = all_acts.get(act_name)
    print(f"Resolved Act ID: {target_act_id}")
    
    section_match = re.search(r'section\s+(\d+|[IVXLCDM]+)', corrected_prompt, re.IGNORECASE)
    if section_match:
        target_section_id = section_match.group(1)
        print(f"Resolved Section ID: {target_section_id}")

print(f"\nExec Search with: ActID={target_act_id}, SecID={target_section_id}")
results_sim = engine.search(prompt, act_id=target_act_id, section_id=target_section_id)

if results_sim:
    print(f"✅ Simulation Found {len(results_sim)} results")
    print(f"Top Result: {results_sim[0]['metadata']['act_title']} Sec {results_sim[0]['metadata']['section_id']}")
else:
    print("❌ Simulation Failed to Retrieve")
