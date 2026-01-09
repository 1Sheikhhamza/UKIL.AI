import os
from parse_acts import parse_html_to_chunks

FILE_PATH = "download/acts_data/Act_305_The Muslim Family Laws Ordinance, 1961.html"

def test():
    if not os.path.exists(FILE_PATH):
        print(f"File not found: {FILE_PATH}")
        return

    print(f"Parsing {FILE_PATH}...")
    chunks = parse_html_to_chunks(FILE_PATH)
    
    print(f"Found {len(chunks)} chunks.")
    
    found_sec_7 = False
    for c in chunks:
        if c['section_id'] == '7':
            print("\nFOUND SECTION 7:")
            print(f"Title: {c['section_title']}")
            print(f"Content Preview: {c['content'][:100]}...")
            found_sec_7 = True
            break
            
    if not found_sec_7:
        print("\nSECTION 7 NOT FOUND!")
        # Print all found sections to see what we got
        print("Found Sections: ", [c['section_id'] for c in chunks])

if __name__ == "__main__":
    test()
