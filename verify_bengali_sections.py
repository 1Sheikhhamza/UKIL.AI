import json

with open('parsed_acts.json', 'r') as f:
    data = json.load(f)

print("Checking বাণিজ্যিক আদালত অধ্যাদেশ, ২০২৬...\n")

act_1594_sections = []
for item in data:
    if item['act_id'] == '1594':  # Act 1594
        act_1594_sections.append({
            'section_id': item['section_id'],
            'title': item['section_title'],
            'preview': item['content'][:100]
        })

if act_1594_sections:
    # Sort by section ID
    act_1594_sections.sort(key=lambda x: (x['section_id'].isdigit(), int(x['section_id']) if x['section_id'].isdigit() else 0, x['section_id']))
    
    print(f"Found {len(act_1594_sections)} sections:")
    for sec in act_1594_sections[:5]:  # Show first 5
        print(f"\nSection {sec['section_id']}: {sec['title']}")
        print(f"Content: {sec['preview']}...")
    
    # Check if section IDs are correct
    section_ids = [s['section_id'] for s in act_1594_sections]
    if '0' in section_ids:
        print(f"\n⚠️ WARNING: Found 'section 0'. Count: {section_ids.count('0')}")
    else:
        print(f"\n✅ No 'section 0' found! All sections correctly parsed.")
        
    print(f"\nAll section IDs: {section_ids}")
else:
    print("Act 1594 not found in database!")
