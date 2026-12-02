
from pathlib import Path
import os

def main():
    # 1. Load DOI with names and CASE preservation
    doi_path = str(Path(__file__).resolve().parents[2] / "data/dictionaries/declaration_of_independence_with_names.txt")
    with open(doi_path, 'r') as f:
        doi_words = [w.strip() for w in f.readlines() if w.strip()]

    # 2. Load Cipher 3
    c3_path = str(Path(__file__).resolve().parents[2] / "data/curated/beale_cipher3.txt")
    with open(c3_path, 'r') as f:
        c3_nums = [int(n.strip()) for n in f.read().split(',') if n.strip()]

    # 3. Identify anchors (Capitalized DOI words mapped by C3)
    anchors = []
    mapped_stream = []
    for i, n in enumerate(c3_nums):
        if 1 <= n <= len(doi_words):
            word = doi_words[n-1]
            mapped_stream.append(word)
            if word[0].isupper():
                anchors.append(i)
        else:
            mapped_stream.append("???")

    print(f"--- Phase 15-AI: 'Between the Lines' Name Extraction (Cipher 3) ---")
    print(f"Identified {len(anchors)} Capitalized Anchors in the stream.\n")

    # 4. Extract Segments between Anchors
    for k in range(len(anchors) - 1):
        start = anchors[k]
        end = anchors[k+1]
        
        # Only process segments of reasonable size for names (e.g., > 5 words)
        if (end - start) > 2:
            anchor_start_word = mapped_stream[start]
            anchor_end_word = mapped_stream[end]
            
            segment = mapped_stream[start+1 : end]
            
            # Rehydrate segment using Variant B (<=3 Full, >3 Prefix-2)
            rehydrated = []
            for w in segment:
                if len(w) <= 3:
                    rehydrated.append(w.upper())
                else:
                    rehydrated.append(w[:2].lower())
            
            print(f"Segment {k:02} [{anchor_start_word} ... {anchor_end_word}] (Size: {len(segment)})")
            print("Rehydrated: " + " ".join(rehydrated))
            
            # Search for name patterns in this segment
            # Looking for 3-letter roots in the raw segment words
            name_roots = ["wil", "tho", "rob", "jam", "hen", "cha", "ric", "geo", "dav", "sam"]
            found_in_seg = []
            for w in segment:
                for root in name_roots:
                    if w.lower().startswith(root):
                        found_in_seg.append(w.upper())
            
            if found_in_seg:
                print(f" >>> Potential Names in this segment: {list(set(found_in_seg))}")
            print("-" * 60)

    # 5. Targeted Scan for the largest gap (Segment 0)
    print("\n[Deep Scan of Large Segment 0 (Index 3 to 154)]")
    # This gap is 151 words long. Names might be clustered here.
    large_seg_words = mapped_stream[4:150]
    # Filter for words that could be initials + surnames
    # Hyp: 'w' 'jackson' etc.
    # In rehydrated form:
    re_large = []
    for w in large_seg_words:
         if len(w) <= 3: re_large.append(w.upper())
         else: re_large.append(w[:3].lower()) # Using 3-char for better identification
    
    print("Logic (3-Char): " + " ".join(re_large[:100]) + "...")

if __name__ == "__main__":
    main()
