
from pathlib import Path
import os

# CONFIG FOR FINAL STRIKE
TARGET_KEY = "stopspade"
RESET_THRESHOLD = 999

base_dir = str(Path(__file__).resolve().parents[2])
doi_path = os.path.join(base_dir, "data/dictionaries/declaration_of_independence_without_names.txt")
cipher_path = os.path.join(base_dir, "data/curated/beale_cipher1_marker_last_two_digits.txt")

# 1. Load Resources
with open(doi_path, 'r') as f:
    doi_words = [line.strip().lower() for line in f if line.strip()]

with open(cipher_path, 'r') as f:
    cipher_nums = [int(n.strip()) for n in f.read().split(',') if n.strip()]

# 2. Decipher with Segment Reset (999)
def get_decrypted_stream(key, reset_thr):
    key_seq = [(ord(c.upper()) - ord('A') + 1) for c in key if 'A' <= c.upper() <= 'Z']
    decoded = ""
    key_ptr = 0
    for c_val in cipher_nums:
        if reset_thr > 0 and c_val > reset_thr:
            key_ptr = 0
        
        shift = key_seq[key_ptr % len(key_seq)]
        target_idx = (c_val - shift) - 1
        
        if 0 <= target_idx < len(doi_words):
            decoded += doi_words[target_idx][0]
        else:
            decoded += "_"
        key_ptr += 1
    return decoded

decrypted_text = get_decrypted_stream(TARGET_KEY, RESET_THRESHOLD)

# 3. Exhaustive Transposition Attack
def columnar_transpose(text, width):
    rows = [text[i:i+width] for i in range(0, len(text), width)]
    # Pad last row
    if rows and len(rows[-1]) < width:
        rows[-1] = rows[-1].ljust(width, '_')
    
    transposed = ""
    for col in range(width):
        for row in rows:
            if col < len(row): transposed += row[col]
    return transposed

print(f"--- 🚀 FINAL TRANSPOSITION STRIKE: {TARGET_KEY} @ {RESET_THRESHOLD} ---")
print(f"Text Length: {len(decrypted_text)}")

# Scoring set
valid_words = set()
with open(doi_path, 'r') as f:
    valid_words.update([line.strip().lower() for line in f if len(line.strip()) >= 4])
valid_words.update(["gold", "silver", "iron", "treasure", "beale", "finding", "about", "miles", "excavate", "near", "vault"])

results = []
for w in range(2, 60): # Wide scan
    t_text = columnar_transpose(decrypted_text, w)
    
    # Score
    score = 0
    matches = []
    for word in valid_words:
        if word in t_text:
            score += len(word) * 10
            matches.append(word)
    
    # Bigram/Trigram Bonus
    common = ["the", "and", "for", "with", "ing", "ent", "hat", "his"]
    for c in common:
        score += t_text.count(c) * 5
        
    results.append((w, score, matches, t_text))

# Show Top results
results.sort(key=lambda x: x[1], reverse=True)
print("\n🏆 TOP 10 DECODING POSSIBILITIES:")
for w, score, matches, text in results[:10]:
    print(f"\nWIDTH {w} | SCORE {score}")
    print(f"MATCHES: {matches[:10]}")
    print(f"TEXT: {text[:250]}...")
