"""
Main script to execute the transposition hypothesis test:
1. Analysis of original Cipher 1 (unreordered).
2. Detection of large numbers / markers (> 1000).
3. Segmentation into blocks.
4. Variant 1: Sort by ascending number count.
5. Variant 2: Sort by descending number count.
6. Variant 3: Sort by marker value.
7. Variant 4: Exhaustive / Simulated Annealing search for optimal permutations.
"""

import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from _paths import DATA_DIR, PROJECT_ROOT, setup_paths
setup_paths()

from data_beale import CIPHER_1, get_declaration_words
from nlp_scorer import evaluate_plaintext
from beale_transposition_solver import segment_by_threshold, decode_numbers, simulated_annealing_permutation

def print_separator(title=""):
    print("\n" + "=" * 75)
    if title:
        print(f" {title.upper()} ".center(75, "="))
    print("=" * 75)

def analyze_variant(name: str, number_sequence: list[int], words: list[str]):
    print(f"\n--- {name} ---")
    decoded = decode_numbers(number_sequence, words)
    eval_res = evaluate_plaintext(decoded)
    
    print(f"Decoded text (first 120 characters):")
    print(f"  '{decoded[:120]}...'")
    print(f"Metrics:")
    print(f"  NLP score: {eval_res['score']}")
    print(f"  English word coverage: {eval_res['coverage_pct']}%")
    print(f"  Vowel ratio: {eval_res['vowel_ratio_pct']}% (Ideal ~38-42%)")
    print(f"  Recognized words: {eval_res['words_found']}")
    return eval_res

def main():
    words = get_declaration_words()
    print_separator("Beale Papers Cryptanalysis: Transposition Hypothesis")
    print(f"Cipher 1 length: {len(CIPHER_1)} numbers")
    print(f"Words in key text (Declaration of Independence): {len(words)} words")
    
    # Identify large numbers
    threshold = 1000
    large_numbers = [n for n in CIPHER_1 if n >= threshold]
    print(f"\nLarge numbers (>= {threshold}) detected as potential markers:")
    print(f"  Total: {len(large_numbers)} markers -> {large_numbers}")
    
    # 0. Baseline (Original unreordered)
    print_separator("0. Baseline (Original linear reading)")
    analyze_variant("Original (Unmodified)", CIPHER_1, words)
    
    # Segmentation
    chunks = segment_by_threshold(CIPHER_1, threshold=threshold)
    print_separator("Block Segmentation (Delimited by large numbers)")
    print(f"Created {len(chunks)} blocks:")
    for idx, c in enumerate(chunks):
        delim_str = f"Marker: {c['delimiter']}" if c['delimiter'] else "Start"
        print(f"  Block {idx+1:02d} | Length: {c['length']:3d} numbers | {delim_str}")
        
    # Variant 1: Sort from fewest to most numbers (ascending length)
    print_separator("Variant A: Sort blocks from Shortest to Longest")
    chunks_asc = sorted(chunks, key=lambda x: x['length'])
    seq_asc = []
    for c in chunks_asc:
        seq_asc.extend(c['data'])
    analyze_variant("Blocks sorted by ASCENDING length", seq_asc, words)
    
    # Variant 2: Sort from most to fewest numbers (descending length)
    print_separator("Variant B: Sort blocks from Longest to Shortest")
    chunks_desc = sorted(chunks, key=lambda x: x['length'], reverse=True)
    seq_desc = []
    for c in chunks_desc:
        seq_desc.extend(c['data'])
    analyze_variant("Blocks sorted by DESCENDING length", seq_desc, words)
    
    # Variant 3: Sort by marker value (if present)
    print_separator("Variant C: Sort blocks by Marker Value")
    chunks_by_marker = sorted(chunks, key=lambda x: (x['delimiter'] if x['delimiter'] else 0))
    seq_marker = []
    for c in chunks_by_marker:
        seq_marker.extend(c['data'])
    analyze_variant("Blocks sorted by Marker", seq_marker, words)
    
    # Variant 4: Heuristic optimization via Simulated Annealing (Global search)
    print_separator("Variant D: Heuristic Search with AI / Simulated Annealing")
    print(f"Exploring the space of {len(chunks)}! permutations ({len(chunks)}! = {len(chunks)**2} approx)...")
    best_order, best_score, best_text = simulated_annealing_permutation(chunks, words, iterations=10000)
    
    best_seq = []
    for c in best_order:
        best_seq.extend(c['data'])
    analyze_variant("Best Permutation found by Optimization Algorithm", best_seq, words)
    
    print_separator("Experiment Conclusions")
    print("Results generated successfully.")

if __name__ == "__main__":
    main()
