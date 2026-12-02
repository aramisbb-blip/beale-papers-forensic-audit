
import os

# PHASE 14-PATTERN: SUBSET SCAN (METADATA ELIMINATION)
# Strategy: Test if the clear words are hidden by skipping characters in the stream.

def analyze_patterns(text):
    print(f"--- 🧬 PATTERNED SUBSET SCAN ---")
    print(f"Base Fragment: '{text}'\n")
    
    # Try different skipping/sampling intervals
    for skip in range(1, 5):
        for offset in range(skip):
            sampled = text[offset::skip]
            print(f"Skip {skip} (Off {offset}): {sampled}")

# Using the full detect window from Phase 14-U that contains 'shabtuiehjat FEET'
raw_fragment = "shabtuiehjatfeet"

analyze_patterns(raw_fragment)

# Also test the 'Shifted' version
def test_shifts(text):
    print(f"\n--- 📏 ALPHA-SHIFT SCAN ---")
    for s in range(-3, 4):
        shifted = "".join([chr((ord(c) - ord('a') + s) % 26 + ord('a')) if 'a' <= c <= 'z' else c for c in text])
        print(f"Shift {s:+d}: {shifted}")

test_shifts(raw_fragment)
