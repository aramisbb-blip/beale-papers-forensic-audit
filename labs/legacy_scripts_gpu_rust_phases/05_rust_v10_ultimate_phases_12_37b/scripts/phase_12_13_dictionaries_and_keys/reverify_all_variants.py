from pathlib import Path
import os

def load_file_lines(path):
    with open(path, 'r', encoding='utf-8') as f:
        return [line.strip() for line in f if line.strip()]

def load_cipher_numbers(path):
    with open(path, 'r', encoding='utf-8') as f:
        content = f.read().replace(',', ' ').replace('\n', ' ')
        return [int(x) for x in content.split() if x.strip().isdigit()]

def get_word(dictionary, index):
    if 1 <= index <= len(dictionary):
        return dictionary[index-1]
    return ""

def variant_a_prefix_2(numbers, dictionary):
    """Rule: Take first 2 letters of the word."""
    decoded = []
    for n in numbers:
        w = get_word(dictionary, n)
        if w:
            decoded.append(w[:2].lower())
        else:
            decoded.append("??")
    return " ".join(decoded)

def variant_b_conditional(numbers, dictionary):
    """Rule: Full word if len <=3, else first 2 chars."""
    decoded = []
    for n in numbers:
        w = get_word(dictionary, n)
        if w:
            if len(w) <= 3:
                decoded.append(w.lower())
            else:
                decoded.append(w[:2].lower())
        else:
            decoded.append("??")
    return " ".join(decoded)

def variant_c_priority(numbers, dictionary):
    """Rule: Keep specific surveyor words full, else Rule B."""
    priority_words = {"station", "degree", "minute", "degrees", "minutes", "north", "south", "east", "west", "feet", "rods", "poles", "chains", "mile", "miles", "rock", "tree", "creek"}
    decoded = []
    for n in numbers:
        w = get_word(dictionary, n)
        if w:
            lw = w.lower()
            if lw in priority_words:
                decoded.append(lw.upper())
            elif len(w) <= 3:
                decoded.append(lw)
            else:
                decoded.append(lw[:2])
        else:
            decoded.append("??")
    return " ".join(decoded)

def variant_d1_explode(numbers, dictionary):
    """Rule: Explode markers > 1320 into pairs of digits."""
    decoded = []
    for n in numbers:
        if n > 1322: # Explode
            s_n = str(n)
            # Pair logic: 1701 -> 17, 01
            parts = [int(s_n[i:i+2]) for i in range(0, len(s_n), 2)]
            for p in parts:
                w = get_word(dictionary, p)
                decoded.append(f"[{w.upper()}]")
        else:
            w = get_word(dictionary, n)
            decoded.append(w)
    return " ".join(decoded)

def variant_f_ultra_hybrid(numbers, dictionary):
    """
    Hybrid ULTRA Protocol:
    1. If Marker > 1320 has '0': Rule F (Remove 0).
    2. If Marker > 1320 has NO '0': Modulo 1320 Rule.
    3. Else: Normal Index.
    """
    decoded = []
    markers = [1701, 1629, 2018, 2160, 1780, 1496, 1817, 1431, 1706, 2906]
    
    for n in numbers:
        if n in markers or n > 1322:
            s_n = str(n)
            if '0' in s_n:
                # Rule F: Zero Operator (Standard ULTRA)
                new_idx = int(s_n.replace('0', ''))
                w = get_word(dictionary, new_idx)
                decoded.append(f"**{w.upper()}**")
            else:
                # Modulo 1320 Rule (New Patch)
                mod_idx = n % 1320
                if mod_idx == 0: mod_idx = 1320
                w = get_word(dictionary, mod_idx)
                decoded.append(f"**{w.upper()}(M)**")
        else:
            w = get_word(dictionary, n)
            decoded.append(w)
    return " ".join(decoded)

def main():
    base_dir = str(Path(__file__).resolve().parents[2])
    cipher_path = os.path.join(base_dir, "data/curated/beale_cipher1.txt")
    doi_path = os.path.join(base_dir, "data/dictionaries/doi_no_apostrophe_with_names.txt")
    
    c1_nums = load_cipher_numbers(cipher_path)
    doi_words = load_file_lines(doi_path)
    
    print("--- RE-EVALUATION OF VARIANTS (REAL DATA CHECK) ---\n")
    
    # ... (A, B, C, D1 logic kept same for reference, calling new function at end)
    
    print(">>> VARIANT HYBRID (ULTRA + MOD 1320):")
    res_h = variant_f_ultra_hybrid(c1_nums, doi_words) # Process FULL cipher
    print(f"Result Preview (First 50 words): {res_h[:400]}...")
    print("\n--- FULL TEXT OUTPUT ---")
    print(res_h)

if __name__ == "__main__":
    main()
