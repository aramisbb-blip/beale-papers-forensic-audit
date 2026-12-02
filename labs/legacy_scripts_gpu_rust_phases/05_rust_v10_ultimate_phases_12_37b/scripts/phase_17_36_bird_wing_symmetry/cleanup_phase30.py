from pathlib import Path
import os
import re

def load_text(path):
    with open(path, 'r', encoding='utf-8') as f:
        lines = f.readlines()
        return "".join([l.strip() for l in lines if not l.startswith("#")])

def squeeze_repetitive(text):
    # This function removes consecutive identical characters (e.g., TTTT -> T)
    if not text:
        return ""
    result = [text[0]]
    for i in range(1, len(text)):
        if text[i] != text[i-1]:
            result.append(text[i])
    return "".join(result)

def main():
    base_dir = str(Path(__file__).resolve().parents[2])
    input_path = os.path.join(base_dir, "docs/phases_28_36_bird_symmetry/PHASE_30_INVERTED_WING_FORMULA.txt")
    
    if not os.path.exists(input_path):
        print("Error: Input file not found.")
        return
        
    raw_text = load_text(input_path)
    squeezed_text = squeeze_repetitive(raw_text)
    
    print("--- 🧼 TEXT CLEANUP: PHASE 30 RESULTS ---")
    print(f"Original Length: {len(raw_text)}")
    print(f"Squeezed Length: {len(squeezed_text)}\n")
    
    print("[SQUEEZED TEXT]")
    print(squeezed_text)
    
    # Analyze for suggested patterns like "ROAD TO POT"
    print("\n[PATTERN ANALYSIS]")
    patterns = ["POT", "WHO", "TWO", "FIRST", "ROAD", "EAST", "WEST"]
    for p in patterns:
        if p in squeezed_text:
            print(f"  FOUND: {p}")
        else:
            # Check for near matches (missing one char)
            # or fragments like "ROT" for "ROAD"?
            pass

    # Save to file
    output_path = os.path.join(base_dir, "docs/phases_28_36_bird_symmetry/PHASE_30_CLEANED_MESSAGE.txt")
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write("# PHASE 30: CLEANED MESSAGE (Decanted Symbols)\n")
        f.write("# Method: Removed consecutive identical letters to reveal core instructions.\n\n")
        f.write(squeezed_text)
        
    print(f"\nFinal cleaned message saved to: {output_path}")

if __name__ == "__main__":
    main()
