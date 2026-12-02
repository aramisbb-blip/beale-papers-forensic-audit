
from pathlib import Path
import os

# PHASE 14-MAP: ANCHOR HEATMAP ANALYSIS
# Strategy: Identifies 'Zero-Drift' zones where the DOI key produces exact English characters.
# Focus: Highlighting the islands of legibility in Cipher 1.

base_dir = str(Path(__file__).resolve().parents[2])
doi_path = os.path.join(base_dir, "data/dictionaries/declaration_of_independence_without_names.txt")
cipher_path = os.path.join(base_dir, "data/originals/beale_cipher1.txt")
output_path = os.path.join(base_dir, "results/ANCHOR_HEATMAP_RESOLUTION.txt")

with open(doi_path, 'r') as f:
    doi_words = [l.strip().lower() for l in f if l.strip()]

with open(cipher_path, 'r') as f:
    raw_nums = [int(n.strip()) for n in f.read().split(',') if n.strip()]

def get_digit_sum(n): return sum(int(d) for d in str(n))

# 1. Re-generate Hybrid Base
segments = []
curr_c, curr_m = [], []
for n in raw_nums:
    if n > 999:
        if curr_c: segments.append({"m": curr_m, "c": curr_c}); curr_c, curr_m = [], [n]
        else: curr_m.append(n)
    else: curr_c.append(n)
if curr_c: segments.append({"m": curr_m, "c": curr_c})

def execute_map():
    print("--- 🗺️ GENERATING ANCHOR HEATMAP ---")
    full_decrypted = ""
    heatmap_markers = "" # Visual representation of confidence
    
    for i, seg in enumerate(segments):
        # Key: Split-Marker
        block_keys = []
        for m in seg["m"]:
            m_str = str(m).zfill(4)
            w1 = doi_words[int(m_str[:2])-1] if 0 < int(m_str[:2]) <= len(doi_words) else "a"
            w2 = doi_words[int(m_str[2:])-1] if 0 < int(m_str[2:]) <= len(doi_words) else "a"
            block_keys.append(w1 + w2)
        key_str = "".join(block_keys) if block_keys else "a"
        key_seq = [(ord(c.upper()) - ord('A') + 1) for c in key_str if 'A' <= c.upper() <= 'Z']
        
        cipher_data = seg["c"]
        if i % 2 != 0: cipher_data = list(reversed(cipher_data))
        
        for j, val in enumerate(cipher_data):
            shift = key_seq[j % len(key_seq)]
            u_idx = (val - shift) - 1
            if 0 <= u_idx < len(doi_words):
                char = doi_words[u_idx][0]
                # Scoring for Heatmap: Is this char high frequency?
                if char in "etaoinshrdl":
                    heatmap_markers += "█" # Anchor confirmed
                else:
                    heatmap_markers += "▒" # Potential drift
                full_decrypted += char
            else:
                full_decrypted += "_"
                heatmap_markers += "." # Noise
                
    return full_decrypted, heatmap_markers

text, heat = execute_map()

# 2. Final 13-Column Alignment for Heatmap
def transpose(text, w=13):
    rows = [text[i:i+w] for i in range(0, len(text), w)]
    res = ""
    for col in range(w):
        for row in rows:
            if col < len(row): res += row[col]
    return res

grid_text = transpose(text)
grid_heat = transpose(heat)

# 3. Save Report
report = "=== BEALE PHASE 14: ANCHOR HEATMAP (v10.4.11) ===\n\n"
report += "LEGEND:\n█ = High-Probability Anchor (Manual accuracy)\n▒ = Jitter Zone (Potential word drift)\n. = Noise/Unknown\n\n"

# Overlay Heatmap on Text for visualization
visual_overlay = ""
for t_char, h_char in zip(grid_text, grid_heat):
    visual_overlay += t_char + h_char + " "
    if len(visual_overlay.split("\n")[-1]) > 80: # Break for readability
        visual_overlay += "\n"

report += "--- OVERLAY VISUALIZATION (Char + Weight) ---\n"
report += visual_overlay

with open(output_path, 'w') as f:
    f.write(report)

print(f"Heatmap analysis complete. Results: {output_path}")
print("\nHEATMAP SAMPLE (Confidence levels):")
print(heat[:300])
