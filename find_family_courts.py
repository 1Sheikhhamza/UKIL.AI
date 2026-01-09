import json

try:
    with open('parsed_acts.json', 'r') as f:
        data = json.load(f)
        
    print(f"Total records: {len(data)}")
    
    found = False
    for item in data:
        title = item.get('act_title', '').lower()
        if 'family courts' in title or 'family court' in title:
            if item['section_id'] == '7':
                print(f"Found Act: {item['act_title']} (ID: {item['act_id']})")
                print("--- SECTION 7 CONTENT ---")
                print(item['content'])
                found = True
                
    if not found:
        print("Section 7 of Family Courts Ordinance not found.")
        print("\nLet me list all Family Courts sections:")
        for item in data:
            title = item.get('act_title', '').lower()
            if 'family courts' in title or 'family court' in title:
                print(f"Section {item['section_id']}: {item['section_title']}")

except Exception as e:
    print(f"Error: {e}")
