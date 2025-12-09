import sys
import os

# Add parent directory to path to import app modules
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.routes.upload import sanitize_collection_name

def check_validity(name):
    # ChromaDB rules
    if len(name) < 3 or len(name) > 63: return False, f"Length {len(name)} invalid"
    if not name[0].isalnum(): return False, "Start not alnum"
    if not name[-1].isalnum(): return False, "End not alnum"
    if '..' in name: return False, "Consecutive dots"
    # loose ipv4 check skipped for brevity
    return True, "Valid"

test_cases = [
    "research_paper_template_school_of_civil_aerospace_engineering.pdf",
    "short.pdf",
    "___starts_bad.pdf",
    "ends_bad___.pdf",
    "a" * 70 + ".pdf",
    "special@#$chars.pdf",
    "a_very_long_name_that_will_need_truncation_and_should_not_end_with_underscore_when_it_is_done.pdf"
]

print("--- VERIFICATION OF FIX ---")
for tc in test_cases:
    res = sanitize_collection_name(tc)
    valid, msg = check_validity(res)
    print(f"Input: {tc}\nResult: '{res}'\nValid: {valid} ({msg})\n")
