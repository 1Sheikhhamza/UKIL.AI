from parse_acts import bengali_to_english_number
import re

# Test cases
test_cases = [
    "১। (১) এই অধ্যাদেশ",  # Section 1
    "৩। (১) উপযুক্ত কর্তৃপক্ষ",  # Section 3
    "১৮। কোনো বিষয়",  # Section 18
    "1. Short title",  # English section 1
    "302. Murder"  # English section 302
]

print("Testing Bengali digit conversion and section extraction:\n")

for test in test_cases:
    print(f"Original: {test}")
    normalized = bengali_to_english_number(test)
    print(f"Normalized: {normalized}")
    
    match = re.match(r'^(\d+)[.।:]', normalized)
    if match:
        section_id = match.group(1)
        print(f"✅ Section ID extracted: {section_id}")
    else:
        print("❌ No section ID found")
    print()
