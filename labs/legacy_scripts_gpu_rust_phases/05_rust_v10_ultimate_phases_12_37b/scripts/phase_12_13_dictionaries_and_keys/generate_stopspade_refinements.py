
from pathlib import Path
import os
import itertools

# Paths
base_dir = str(Path(__file__).resolve().parents[2])
output_path = os.path.join(base_dir, "data/keys/semantic/keys_stopspade_refinement.txt")

# Core components
seeds = ["stop", "spade", "the", "iron", "gold", "vault", "stone", "here", "beale"]

variations = set()

# 1. Permutations of seeds (couples and triples)
for r in [2, 3]:
    for p in itertools.permutations(seeds, r):
        variations.add("".join(p))

# 2. Add 's' suffix to components
seeds_s = seeds + [s + "s" for s in seeds]
for r in [2]:
    for p in itertools.permutations(seeds_s, r):
        variations.add("".join(p))

# 3. Simple reversal of the winner
variations.add("stopspade"[::-1])
variations.add("stopspade")

# Combine and save
sorted_variations = sorted(list(variations))
with open(output_path, 'w') as f:
    f.write("\n".join(sorted_variations) + "\n")

print(f"Generated {len(sorted_variations)} variations of stopspade to {output_path}")
