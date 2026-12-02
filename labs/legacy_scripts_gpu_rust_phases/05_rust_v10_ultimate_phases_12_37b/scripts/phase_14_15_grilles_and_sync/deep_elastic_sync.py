
from pathlib import Path
import os

# PHASE 14-DEEP: DEEP ELASTIC SYNCHRONIZATION (+/- 5 JITTER)
# Includes search for historical Virginia/Bedford toponyms.

base_dir = str(Path(__file__).resolve().parents[2])
doi_path = os.path.join(base_dir, "data/dictionaries/declaration_of_independence_without_names.txt")
cipher_path = os.path.join(base_dir, "data/originals/beale_cipher1.txt")
output_path = os.path.join(base_dir, "results/DEEP_ELASTIC_SYNC_RECONSTRUCTION.txt")

# 1. Load DOI
with open(doi_path, 'r') as f:
    doi_words = [line.strip().lower() for line in f if line.strip()]

with open(cipher_path, 'r') as f:
    raw_nums = [int(n.strip()) for n in f.read().split(',') if n.strip()]

def get_digit_sum(n): return sum(int(d) for d in str(n))

# 2. Toponyms & Scoring
TOPONYMS = ["bedford", "lynchburg", "buford", "otter", "goose", "creek", "james", "roanoke", "forest", "ridge", "mountain", "valley", "sharp", "flat", "peak"]
COMMON_WORDS = ["the", "and", "for", "with", "that", "this", "been", "from", "have", "are", "but", "not", "when", "shall", "all", "will"]

def local_linguistic_score(char, prev_chars):
    vowels = "aeiou"
    score = 1.0
    if char in vowels: score += 1.5
    
    if len(prev_chars) >= 1:
        bigram = prev_chars[-1] + char
        if bigram in ["th", "er", "re", "he", "an", "on", "in", "it", "at", "es", "en"]:
            score += 4.0
    if len(prev_chars) >= 2:
        trigram = prev_chars[-2:] + char
        if trigram in ["the", "and", "ing", "ion", "ent", "her", "for", "tha"]:
            score += 10.0
    return score

# 3. Segmenting
segments = []
curr_c, curr_m = [], []
for n in raw_nums:
    if n > 999:
        if curr_c: segments.append({"m": curr_m, "c": curr_c}); curr_c, curr_m = [], [n]
        else: curr_m.append(n)
    else: curr_c.append(n)
if curr_c: segments.append({"m": curr_m, "c": curr_c})

# 4. Deep Elastic Strike
def execute_deep_elastic():
    print("--- 🔬 EXECUTING DEEP ELASTIC SYNCHRONIZATION (+/- 5 JITTER) ---")
    full_stream = ""
    
    for i, seg in enumerate(segments):
        # Build composite key (Split-Marker)
        block_keys = []
        for m in seg["m"]:
            m_str = str(m).zfill(4)
            p1, p2 = int(m_str[:2]), int(m_str[2:])
            w1 = doi_words[p1-1] if 0 < p1 <= len(doi_words) else "a"
            w2 = doi_words[p2-1] if 0 < p2 <= len(doi_words) else "a"
            block_keys.append(w1 + w2)
        key_str = "".join(block_keys) if block_keys else "a"
        key_seq = [(ord(c.upper()) - ord('A') + 1) for c in key_str if 'A' <= c.upper() <= 'Z']
        
        cipher_part = seg["c"]
        if i % 2 != 0: cipher_part = list(reversed(cipher_part)) # Boustrophedon
        
        decoded_block = ""
        key_ptr = 0
        
        for val in cipher_part:
            best_char = "_"
            best_sc = -1
            
            # DEEP JITTER RANGE +/- 5
            for jitter in range(-5, 6):
                idx = (key_ptr + jitter) % len(key_seq)
                shift = key_seq[idx]
                u_idx = (val - shift) - 1
                
                if 0 <= u_idx < len(doi_words):
                    char = doi_words[u_idx][0]
                    sc = local_linguistic_score(char, decoded_block)
                    if sc > best_sc:
                        best_sc = sc
                        best_char = char
            
            decoded_block += best_char
            key_ptr += 1
            
        full_stream += decoded_block
    return full_stream

raw_stream = execute_deep_elastic()

# 5. Transposition 13
def transpose(text, w=13):
    rows = [text[i:i+w] for i in range(0, len(text), w)]
    res = ""
    for col in range(w):
        for row in rows:
            if col < len(row): res += row[col]
    return res

final_text = transpose(raw_stream)

# 6. Mass Search
print("\n--- 🗺️ TOPONYM & ENGLISH VALIDATION SCAN ---")
hits = []
for top in TOPONYMS:
    if top in final_text: hits.append(top.upper())

english_hits = []
for com in COMMON_WORDS:
    if com in final_text: english_hits.append(com.upper())

# 7. Save
report = f"""
============================================================
      📐 PHASE 14-DEEP: DEEP ELASTIC RECONSTRUCTION
============================================================
Jitter Range: +/- 5 characters
Scoring Model: Trigram-Enhanced Linguistic Profile
Mass Search Results:
  TOPONYMS: {hits}
  COMMON ENGLISH: {english_hits}
============================================================

OPTIMIZED PLAIN TEXT:
{final_text}

============================================================
"""

with open(output_path, 'w') as f:
    f.write(report)

print(f"Deep Strike complete. Results: {output_path}")
print(f"Toponym Hits: {hits}")
print(f"Common English Hits: {english_hits}")
print("\nMESSAGE PREVIEW:")
print(final_text[:300])
