import json

with open('parsed_acts.json', 'r') as f:
    data = json.load(f)

print("Searching for Section 42 of Code of Criminal Procedure...")
found = False

for item in data:
    if 'criminal procedure' in item['act_title'].lower():
        if item['section_id'] == '42':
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
    print("\n❌ Section 42 NOT FOUND in parsed_acts.json")
    print("\nLet me check what sections of CrPC exist:")
    crpc_sections = set()
    crpc_title = ""
    for item in data:
        if 'criminal procedure' in item['act_title'].lower():
            crpc_sections.add(item['section_id'])
            if not crpc_title:
                crpc_title = item['act_title']
    
    if crpc_sections:
        print(f"\nAct: {crpc_title}")
        print(f"Found {len(crpc_sections)} sections")
        sorted_sections = sorted(crpc_sections, key=lambda x: (x.isdigit(), int(x) if x.isdigit() else 0, x))
        print(f"\nFirst 30 sections: {sorted_sections[:30]}")
        print(f"Last 30 sections: {sorted_sections[-30:]}")
        
        # Check if section 42 is in the range
        numeric_sections = [int(s) for s in crpc_sections if s.isdigit()]
        if numeric_sections:
            print(f"\nNumeric sections range: {min(numeric_sections)} to {max(numeric_sections)}")
            if 42 in numeric_sections:
                print("Section 42 IS in the database!")
            else:
                print(f"Section 42 is NOT in the database")
    else:
        print("No Code of Criminal Procedure sections found at all!")
