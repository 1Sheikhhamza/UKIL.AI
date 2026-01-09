import re

def bengali_to_english_number(text):
    bengali_digits = '০১২৩৪৫৬৭৮৯'
    english_digits = '0123456789'
    translation_table = str.maketrans(bengali_digits, english_digits)
    return text.translate(translation_table)

div_content = "১৷ (১) এই আইন জগন্নাথ বিশ্ববিদ্যালয় আইন, ২০০৫ নামে অভিহিত হইবে৷"
normalized = bengali_to_english_number(div_content)
print(f"Original: {div_content}")
print(f"Normalized: {normalized}")

# Current Regex
regex_current = r'^(\d+)[.।:]'
match_current = re.match(regex_current, normalized)
print(f"Current Regex Match: {match_current}")

# Identify the character
char_after_digit = div_content[1]
print(f"Character after digit: '{char_after_digit}' (Unicode: {ord(char_after_digit)})")

# Proposed Regex
regex_new = r'^(\d+)[.।:৷]' # Added the char 
match_new = re.match(regex_new, normalized)
print(f"New Regex Match: {match_new}")
if match_new:
    print(f"Captured ID: {match_new.group(1)}")
