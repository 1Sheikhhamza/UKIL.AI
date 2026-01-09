import json

with open('parsed_acts.json', 'r') as f:
    data = json.load(f)

print("Searching for Section 300 of Penal Code...")
found = False

for item in data:
    if 'penal code' in item['act_title'].lower():
        if item['section_id'] == '300':
            print(f"\n✅ FOUND!")
            print(f"Act: {item['act_title']}")
            print(f"Act ID: {item['act_id']}")
            print(f"Section: {item['section_id']}")
            print(f"Title: {item['section_title']}")
            print(f"\nContent preview:")
            print(item['content'][:500])
            found = True
            break

if not found:
    print("\n❌ Section 300 NOT FOUND in parsed_acts.json")
    print("\nLet me check what sections of Penal Code exist:")
    sections = set()
    for item in data:
        if 'penal code' in item['act_title'].lower():
            sections.add(item['section_id'])
    
    print(f"Found {len(sections)} sections of Penal Code")
    sorted_sections = sorted(sections, key=lambda x: (x.isdigit(), int(x) if x.isdigit() else 0, x))
    print(f"Sample sections: {sorted_sections[:20]}")
