import json

with open('parsed_acts.json', 'r') as f:
    data = json.load(f)

print("Searching for বাণিজ্যিক আদালত অধ্যাদেশ...")

found_acts = []
for item in data:
    if 'বাণিজ্যিক' in item['act_title'] or 'commercial court' in item['act_title'].lower():
        if item['act_title'] not in [a['title'] for a in found_acts]:
            found_acts.append({
                'title': item['act_title'],
                'id': item['act_id']
            })

if found_acts:
    print(f"\nFound {len(found_acts)} matching acts:")
    for act in found_acts:
        print(f"  - ID: {act['id']}, Title: {act['title']}")
        
        # Get sections for this act
        sections = [item for item in data if item['act_id'] == act['id']]
        section_ids = sorted(set(s['section_id'] for s in sections), key=lambda x: (x.isdigit(), int(x) if x.isdigit() else 0, x))
        print(f"    Sections: {section_ids[:20]}")
        
        # Check section 7
        sec_7 = [s for s in sections if s['section_id'] == '7']
        if sec_7:
            print(f"    ✅ Section 7 exists: {sec_7[0]['section_title']}")
            print(f"       Content preview: {sec_7[0]['content'][:150]}...")
        else:
            print(f"    ❌ Section 7 not found")
else:
    print("No matching acts found!")
