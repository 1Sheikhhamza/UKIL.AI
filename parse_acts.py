import os
import re
import json
from bs4 import BeautifulSoup
from markdownify import markdownify as md

DATA_DIR = "download/acts_data"
OUTPUT_FILE = "parsed_acts.json"

def clean_text(text):
    return re.sub(r'\s+', ' ', text).strip()

def bengali_to_english_number(text):
    """Convert Bengali numerals to English numerals"""
    bengali_digits = '০১২৩৪৫৬৭৮৯'
    english_digits = '0123456789'
    translation_table = str.maketrans(bengali_digits, english_digits)
    return text.translate(translation_table)

def parse_html_to_chunks(filepath):
    with open(filepath, 'r', encoding='utf-8') as f:
        html = f.read()

    soup = BeautifulSoup(html, 'html.parser')
    
    # Extract Title
    title = "Unknown Act"
    # Usually title is in a text-center div or similar.
    # Based on previous inspection, there is often a title header.
    # We can also get it from filename.
    filename = os.path.basename(filepath)
    # Filename format: Act_ID_Title.html
    match = re.match(r"Act_(\d+)_(.*)\.html", filename)
    act_id = "0"
    if match:
        act_id = match.group(1)
        title = match.group(2)

    chunks = []
    
    # We look for sections. In BdLaws, sections are often in:
    # <div class="col-sm-9 txt-details" id="sec-dec" ...>
    # Inside, there might be <p style="text-align:justify">22. All proceedings...</p>
    
    # Strategy: Find all paragraphs that start with a number followed by a dot (e.g., "1.", "302.")
    # This is a heuristic but works for most printed acts.
    
    # Better Strategy: The print view puts content in a main container.
    # Let's iterate through the text details column.
    
    # Updated Strategy: 
    # The structure of the acts is typically a series of rows.
    # Each row representing a section has two columns:
    # 1. <div class="col-sm-3 txt-head"> ... Title ... </div>
    # 2. <div class="col-sm-9 txt-details"> ... Content ... </div>
    
    # We iterate through all 'row' divs and look for this pair.
    
    rows = soup.find_all('div', class_='row')
    
    for row in rows:
        title_div = row.find('div', class_='txt-head')
        content_div = row.find('div', class_='txt-details')
        
        if title_div and content_div:
            # Found a section row
            section_title = title_div.get_text(strip=True)
            # Use separator=' ' to ensure words don't merge when tags are stripped in get_text
            text_preview = content_div.get_text(separator=' ', strip=True)
            
            # Try to extract Section ID from the text (e.g. "1. Short title..." or "১। শিরোনাম...")
            # Default to "0" if not found, but usually it's there.
            sec_id = "0"
            
            # First, convert Bengali digits to English for easier processing
            text_preview_normalized = bengali_to_english_number(text_preview)
            
            # Try to match section number (now works for both English and Bengali digits)
            # Added \u09F7 (৷) which appears in some Bengali acts
            sec_match = re.match(r'^(\d+)[.।:৷]', text_preview_normalized)
            if sec_match:
                sec_id = sec_match.group(1)
            
            # Create Markdown Content
            # We treat the text inside txt-details as the content.
            # We use markdownify to preserve bold, italic, lists, etc.
            full_md = md(str(content_div)).strip()
            
            chunks.append({
                "act_id": act_id,
                "act_title": title,
                "section_id": sec_id,
                "section_title": section_title,
                "content": full_md
            })
    
    return chunks

def main():
    all_chunks = []
    files = [f for f in os.listdir(DATA_DIR) if f.endswith('.html')]
    print(f"Found {len(files)} items to parse.")
    
    
    # limit = 20 # Test with 20 files first
    print(f"Parsing all files...")
    
    for filename in files:
        path = os.path.join(DATA_DIR, filename)
        try:
            file_chunks = parse_html_to_chunks(path)
            all_chunks.extend(file_chunks)
            print(f"Parsed {len(file_chunks)} sections from {filename}")
        except Exception as e:
            print(f"Error parsing {filename}: {e}")
            
    # Save to inspection file
    with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
        json.dump(all_chunks, f, indent=2, ensure_ascii=False)
        
    print(f"Saved {len(all_chunks)} chunks to {OUTPUT_FILE}")

if __name__ == "__main__":
    main()
