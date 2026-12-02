
from pathlib import Path
import os
import itertools

# Paths
base_dir = str(Path(__file__).resolve().parents[2])
geo_path = os.path.join(base_dir, "data/dictionaries/geographic_keywords.txt")
sem_path = os.path.join(base_dir, "data/dictionaries/semantic_keywords.txt")
output_dir = os.path.join(base_dir, "data/keys/geographic")

if not os.path.exists(output_dir):
    os.makedirs(output_dir)

def load_dict(path):
    with open(path, 'r') as f:
        return sorted(list(set([line.strip().lower() for line in f if len(line.strip()) >= 3])))

geo_words = load_dict(geo_path)
sem_words = load_dict(sem_path)

print(f"Loaded {len(geo_words)} geographic words and {len(sem_words)} semantic words.")

def save_keys(keys, filename):
    path = os.path.join(output_dir, filename)
    with open(path, 'w') as f:
        f.write("\n".join(keys) + "\n")
    print(f"  Saved {len(keys)} keys to {filename}")

# 1. Geographic x Geographic
geo_geo = []
for w1, w2 in itertools.product(geo_words, geo_words):
    geo_geo.append(w1 + w2)

# 2. Geographic x Semantic
geo_sem = []
for w1, w2 in itertools.product(geo_words, sem_words):
    geo_sem.append(w1 + w2)
    geo_sem.append(w2 + w1)

# 3. Reversed Geographic
geo_rev = [w[::-1] for w in geo_words]

# 4. Mixes
geo_mix = []
for w in geo_words:
    geo_mix.append(w + w[::-1])
    geo_mix.append(w[::-1] + w)

# Combine and unique
all_geo_keys = sorted(list(set(geo_geo + geo_sem + geo_rev + geo_mix)))

# Chunking for 200k limit
CHUNK_SIZE = 200000
for i in range(0, len(all_geo_keys), CHUNK_SIZE):
    chunk = all_geo_keys[i:i + CHUNK_SIZE]
    part_num = (i // CHUNK_SIZE) + 1
    save_keys(chunk, f"keys_geographic_targeted_part{part_num:02d}.txt")

print("Key generation complete.")
