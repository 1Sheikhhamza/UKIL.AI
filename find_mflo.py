import json

try:
    with open('parsed_acts.json', 'r') as f:
        data = json.load(f)
        
    print(f"Total records: {len(data)}")
    
    found = False
    for item in data:
        title = item.get('act_title', '').lower()
        if 'muslim family' in title:
            print(f"Found Act: {item['act_title']} (ID: {item['act_id']})")
            if item['section_id'] == '7':
                print("--- SECTION 7 CONTENT ---")
                print(item['content'])
                found = True
                
    if not found:
        print("Section 7 of Muslim Family Laws Ordinance not found.")

except Exception as e:
    print(f"Error: {e}")
