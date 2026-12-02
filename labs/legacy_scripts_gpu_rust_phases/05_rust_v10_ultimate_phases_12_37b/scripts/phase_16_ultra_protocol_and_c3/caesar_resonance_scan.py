from pathlib import Path
import os
import string

def load_file_content(path):
    with open(path, 'r', encoding='utf-8') as f:
        # Skip comments and join the rest
        lines = f.readlines()
        content = "".join([l.strip() for l in lines if not l.startswith("#")])
        return content

def caesar_shift(text, shift):
    alphabet = string.ascii_uppercase
    shifted_alphabet = alphabet[shift:] + alphabet[:shift]
    table = str.maketrans(alphabet, shifted_alphabet)
    return text.translate(table)

def main():
    base_dir = str(Path(__file__).resolve().parents[2])
    input_path = os.path.join(base_dir, "docs/phases_28_36_bird_symmetry/PHASE_28_BIRD_FORMULA_RESULT.txt")
    
    if not os.path.exists(input_path):
        print("Error: Phase 28 file not found.")
        return

    raw_text = load_file_content(input_path)
    print(f"Analyzing string of length {len(raw_text)} for English resonance...\n")

    # Benchmark keywords (Beale context)
    benchmarks = ["THE", "AND", "FOR", "WITH", "GOLD", "SILVER", "PLAT", "IRON", "POT", "BED", "ROCK", "EAST", "WEST", "SOUTH", "NORTH", "BEALE"]
    
    # Store results
    shift_results = []

    for s in range(26):
        shifted_text = caesar_shift(raw_text, s)
        matches = []
        for word in benchmarks:
            if word in shifted_text:
                matches.append(word)
        
        score = len(matches)
        if score > 0:
            shift_results.append({
                "shift": s,
                "matches": matches,
                "score": score,
                "preview": shifted_text[:60]
            })

    # Sort by score (descending)
    shift_results.sort(key=lambda x: x['score'], reverse=True)

    print("--- 🔬 CAESAR RESONANCE SCAN RESULTS (Top 5 Shifts) ---")
    print("These are mathematical matches found in the shifted bird-formula string.\n")

    for res in shift_results[:5]:
        print(f"Shift +{res['shift']}:")
        print(f"  Score: {res['score']} words found")
        print(f"  Words: {', '.join(res['matches'])}")
        print(f"  Preview: {res['preview']}...")
        print("-" * 30)

    # Save to file
    output_path = os.path.join(base_dir, "docs/phases_13_16_ultra_and_c3_manifest/CAESAR_RESONANCE_SCAN_C1.md")
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write("# Caesar Resonance Scan on Phase 28 String\n\n")
        for res in shift_results[:10]:
            f.write(f"### Shift +{res['shift']} (Score: {res['score']})\n")
            f.write(f"- Matches: {', '.join(res['matches'])}\n")
            f.write(f"- Preview: `{res['preview']}...` \n\n")

if __name__ == "__main__":
    main()
