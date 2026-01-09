import re

# Test query preprocessing logic
test_queries = [
    "Explain Section 7 of the Muslim Family Laws Ordinance, 1961",
    "What is section 376 of penal code",
    "Tell me about section 5 family court ordinance"
]

for query in test_queries:
    print(f"\nOriginal: {query}")
    
    search_query = query
    section_match = re.search(r'section\s+(\d+|[IVXLCDM]+)', query, re.IGNORECASE)
    
    if section_match:
        section_num = section_match.group(1)
        print(f"  Section found: {section_num}")
        
        # Find act name
        act_keywords = []
        for keyword in ['Muslim Family', 'Penal Code', 'Family Court', 'Evidence Act']:
            if keyword.lower() in query.lower():
                act_keywords.append(keyword)
                print(f"  Keyword matched: {keyword}")
        
        if act_keywords:
            search_query = f"Section {section_num} {' '.join(act_keywords)}"
            print(f"  Enhanced: {search_query}")
        else:
            print(f"  No act keywords matched!")
    else:
        print("  No section number detected")
