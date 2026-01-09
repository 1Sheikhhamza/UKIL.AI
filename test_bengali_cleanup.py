from rag_engine import RAGEngine
import re

print("Initializing Engine...")
engine = RAGEngine()

# The noisy user query
original_prompt = "what is in section 7 of বাণিজ্যিক আদালত অধ্যাদেশ, ২০২৬"
print(f"\nOriginal Query: {original_prompt}")

# Proposed cleanup logic
# 1. Extract Bengali text
bengali_part = re.findall(r'[\u0980-\u09FF\s]+', original_prompt)
bengali_text = " ".join(bengali_part).strip()

# 2. Extract Section Number (English or Bengali digits)
# Bengali digits: ০-৯ (09E6-09EF)
section_match = re.search(r'section\s+(\d+|[\u09E6-\u09EF]+)', original_prompt, re.IGNORECASE)
section_num = section_match.group(1) if section_match else ""

clean_query = f"{bengali_text} Section {section_num}"
print(f"Cleaned Query: '{clean_query}'")

print("\n--- Testing Clean Query ---")
results = engine.search(clean_query, top_k=20, re_rank_top_k=5)

for i, r in enumerate(results):
    meta = r['metadata']
    print(f"Result {i+1}: {meta['act_title']} (Section {meta['section_id']}) - Score: {r['score']:.4f}")
    if meta['act_id'] == '1594':
        print("  ✅ MATCH FOUND!")
