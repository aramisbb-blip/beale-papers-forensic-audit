
from pathlib import Path
import os
import sqlite3

# PHASE 14-B: DYNAMIC AUTO-KEY VARIANCE SCAN
# TESTS OFFSETS +/- 15 ON MARKER DIGIT SUMS TO MAXIMIZE LINGUISTIC COHERENCE

base_dir = str(Path(__file__).resolve().parents[2])
doi_path = os.path.join(base_dir, "data/dictionaries/declaration_of_independence_without_names.txt")
cipher_path = os.path.join(base_dir, "data/originals/beale_cipher1.txt")
output_report = os.path.join(base_dir, "docs/general_compendiums_and_reports/MARKER_VARIANCE_REPORT.md")

# 1. Load DOI
with open(doi_path, 'r') as f:
    doi_words = [line.strip().lower() for line in f if line.strip()]

# 2. Load Cipher and Segment
with open(cipher_path, 'r') as f:
    raw_nums = [int(n.strip()) for n in f.read().split(',') if f != ""]

def get_digit_sum(n):
    return sum(int(digit) for digit in str(n))

segments = []
current_segment = []
current_markers = []
for n in raw_nums:
    if n > 999:
        if current_segment or current_markers:
            segments.append({"markers": current_markers, "cipher": current_segment})
            current_segment = []
            current_markers = [n]
        else:
            current_markers.append(n)
    else:
        current_segment.append(n)
if current_segment or current_markers:
    segments.append({"markers": current_markers, "cipher": current_segment})

# 3. Micro-Dictionary for FAST scoring
core_dict = set(["the", "and", "for", "with", "that", "this", "been", "from", "their", "have", "would", "which", "will", "iron", "pot", "gold", "silver", "beale"])

def score_plaintext(text):
    score = 0
    t = text.lower()
    for word in core_dict:
        score += t.count(word) * len(word)
    return score

def scan_variance():
    print(f"--- 🔭 STARTING MARKER VARIANCE SCAN (+/- 15) ---")
    results_summary = "# Marker Sum Variance Report\n\n| Segment | Best Offset | Best Key | Score | Sample Text |\n|---|---|---|---|---|\n"
    
    for i, seg in enumerate(segments):
        if not seg["markers"]:
            continue
            
        best_off = 0
        best_score = -1
        best_text = ""
        best_key = ""
        
        # Test range
        for offset in range(-15, 16):
            # Calculate dynamic key with this offset
            sums = [max(1, get_digit_sum(m) + offset) for m in seg["markers"]]
            words = [doi_words[s-1] for s in sums if 0 <= s-1 < len(doi_words)]
            key_word = "".join(words)
            if not key_word: continue
            
            # Decipher Vigenere
            key_seq = [(ord(c.upper()) - ord('A') + 1) for c in key_word if 'A' <= c.upper() <= 'Z']
            decoded = ""
            for j, val in enumerate(seg["cipher"]):
                shift = key_seq[j % len(key_seq)]
                idx = (val - shift) - 1
                decoded += doi_words[idx][0] if 0 <= idx < len(doi_words) else "_"
            
            s = score_plaintext(decoded)
            if s > best_score:
                best_score = s
                best_off = offset
                best_text = decoded
                best_key = key_word
        
        results_summary += f"| {i+1} | {best_off} | {best_key} | {best_score} | {best_text[:40]} |\n"
        print(f"Segment {i+1} Complete. Best Offset: {best_off} (Score {best_score})")

    with open(output_report, 'w') as f:
        f.write(results_summary)
    print(f"Scan complete. Results in {output_report}")

if __name__ == "__main__":
    scan_variance()
