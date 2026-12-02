
from pathlib import Path
import os

def main():
    # 1. Load Resources
    dict_dir = str(Path(__file__).resolve().parents[2] / "data/dictionaries")
    
    with open(os.path.join(dict_dir, "declaration_of_independence_without_names.txt"), 'r') as f:
        doi_words = [w.strip().lower() for w in f.readlines() if w.strip()]
        
    with open(os.path.join(dict_dir, "topography_1820.txt"), 'r') as f:
        topo_words = sorted(list(set([w.strip().lower() for w in f.readlines() if len(w.strip()) > 2])))

    # 2. Load Block 4
    block4_path = str(Path(__file__).resolve().parents[2] / "data/curated/beale_cipher1_block_4.txt")
    with open(block4_path, 'r') as f:
        content = f.read().strip()
        all_nums = [int(n.strip()) for n in content.split(",") if n.strip()]
    
    # Skip markers 2160, 1780
    cipher = all_nums[2:]
    
    print(f"--- Phase 15-M: Full Block 4 Reconstruction ---")
    print(f"Targeting {len(cipher)} encrypted items.")
    
    final_translation = []
    
    for i, n in enumerate(cipher):
        if 1 <= n <= len(doi_words):
            doi_w = doi_words[n-1]
            
            # Application of the rule: 1-3 full, >3 first 2
            if len(doi_w) <= 3:
                # Guaranteed full word
                final_translation.append({'type': 'fixed', 'val': doi_w.upper()})
            else:
                prefix = doi_w[:2]
                # Look for a topography match starting with this prefix
                candidates = [tw for tw in topo_words if tw.startswith(prefix)]
                
                if candidates:
                    # Heuristic: Pick the shortest topography word or the one that sounds most like a surveyor instruction
                    # For now, let's pick the shortest one as it's common in field notes
                    best_match = min(candidates, key=len)
                    final_translation.append({'type': 'topo', 'val': best_match.upper(), 'orig_doi': doi_w, 'prefix': prefix})
                else:
                    # No topo match, keep the prefix marked
                    final_translation.append({'type': 'raw', 'val': prefix.lower(), 'orig_doi': doi_w})
        else:
            final_translation.append({'type': 'err', 'val': '???'})

    # 3. Output the Cleaning
    print("\n--- Map-Cleaned Block 4 (Heuristic Translation) ---")
    
    output_line = []
    for item in final_translation:
        # We wrap 'raw' prefixes in brackets for manual review
        val = item['val']
        if item['type'] == 'raw':
            output_line.append(f"({val})")
        else:
            output_line.append(val)
            
    full_text = " ".join(output_line)
    
    # Print in chunks
    words_per_line = 8
    text_words = full_text.split()
    for i in range(0, len(text_words), words_per_line):
        print(" ".join(text_words[i:i+words_per_line]))

    # 4. Specific "POT" Mapping Analysis
    print("\n--- Focused Analysis: Finding the 'P-O-T' sequence ---")
    # Finding where 'PO' fragment or 'POT' word exists
    for i, item in enumerate(final_translation):
        if 'POT' in item['val'] or (item['type'] == 'raw' and item['val'] == 'po'):
            # Look at context
            start_ctx = max(0, i-5)
            end_ctx = min(len(final_translation), i+15)
            ctx_items = [it['val'] if it['type'] != 'raw' else f"({it['val']})" for it in final_translation[start_ctx:end_ctx]]
            print(f"Context at index {i:03}:")
            print(" ".join(ctx_items))

if __name__ == "__main__":
    main()
