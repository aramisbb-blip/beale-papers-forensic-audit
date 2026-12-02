
from pathlib import Path
import os

def main():
    # 1. Historical Name List (Focus on Common 1820s Names)
    # Roots of common names from the era
    common_names = {
        "JOH": "JOHN", "WIL": "WILLIAM", "JAM": "JAMES", "ROB": "ROBERT", 
        "THO": "THOMAS", "GEO": "GEORGE", "CHA": "CHARLES", "HEN": "HENRY", 
        "RIC": "RICHARD", "SAM": "SAMUEL", "BEN": "BENJAMIN", "JOS": "JOSEPH", 
        "ISA": "ISAAC", "DAV": "DAVID", "DAN": "DANIEL", "AND": "ANDREW",
        "ALE": "ALEXANDER", "EDW": "EDWARD", "FRA": "FRANCIS", "NAT": "NATHANIEL",
        "PET": "PETER", "PHI": "PHILIP", "STE": "STEPHEN", "TIM": "TIMOTHY"
    }

    # 2. Load DOI (With Names for context)
    doi_path = str(Path(__file__).resolve().parents[2] / "data/dictionaries/declaration_of_independence_with_names.txt")
    with open(doi_path, 'r') as f:
        doi_words = [w.strip().lower() for w in f.readlines() if w.strip()]

    # 3. Load Cipher 3
    c3_path = str(Path(__file__).resolve().parents[2] / "data/curated/beale_cipher3.txt")
    with open(c3_path, 'r') as f:
        c3_nums = [int(n.strip()) for n in f.read().split(',') if n.strip()]

    print("--- Phase 15-Sweep-C3: 1820s Name Extraction Analysis ---")
    print(f"Analyzing {len(c3_nums)} indices for personality signatures.\n")

    # 4. Decipher using Variant E (3-Char Prefix)
    fragments = []
    for n in c3_nums:
        if 1 <= n <= len(doi_words):
            word = doi_words[n-1]
            frag = word[:3].lower()
            fragments.append(frag)
        else:
            fragments.append("???")

    full_stream = "".join(fragments)
    
    # 5. Search for Name Clusters
    print("Detected Name Correspondences (Direct Trigram Match):")
    found_count = 0
    for i in range(len(fragments)):
        frag = fragments[i].upper()
        if frag in common_names:
            # We found a potential name. Let's look at the surrounding context (10 fragments)
            context = " ".join(fragments[max(0, i-2):min(len(fragments), i+8)])
            print(f" [!] Index {i:03}: {common_names[frag]:<10} | Context: {context}")
            found_count += 1

    print(f"\nTotal potential name markers found: {found_count}")
    
    # 6. Look for "Surnames" via capitalized words in DOI version
    print("\n--- Structural Analysis: Surname Hypotheses ---")
    # In Document 3, names might be 'Initial + Surname'
    # Let's see if we find Surname roots after a Name marker
    surname_roots = ["BEA", "MOR", "JAC", "WAS", "JEF", "MAD", "MON", "ADA", "HAN"]
    for i in range(len(fragments) - 2):
        frag1 = fragments[i].upper()
        frag2 = fragments[i+1].upper()
        if frag1 in common_names and frag2 in surname_roots:
             print(f" >>> POSSIBLE FULL NAME PAIR at {i}: {common_names[frag1]} {frag2}...")

    # Focus on the 'PEOPLE' / 'MEN' clusters
    print("\n--- Group Descriptor Alignment ---")
    for i, f in enumerate(fragments):
        if f in ["peo", "men", "rig", "all"]:
             win = " ".join(fragments[max(0, i-5):i+5])
             print(f" - Anchor '{f.upper()}' at {i:03} involves: {win}")

if __name__ == "__main__":
    main()
