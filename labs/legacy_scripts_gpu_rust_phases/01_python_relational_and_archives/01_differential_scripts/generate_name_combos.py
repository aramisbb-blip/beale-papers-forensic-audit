
import os

# Paths
output_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "05_rust_v10_ultimate_phases_12_37b", "data", "dictionaries")
os.makedirs(output_dir, exist_ok=True)
output_file = os.path.join(output_dir, "combo_anchors_names_v1.txt")

# 1. Define Anchors (High Score Words)
anchors = ["foundation", "sand", "martin"]

# 2. Define Names extracted from semantic_keywords.txt
# Manually extracted based on inspection of the file content
names = [
    "adams", "allen", "anderson", "baker", "beale", "bedford", "brown", "buford", 
    "campbell", "carter", "clark", "clay", "cole", "davis", "flores", "garcia", 
    "gonzalez", "hall", "harris", "hernandez", "jackson", "james", "johnson", 
    "jones", "king", "lee", "lewis", "lopez", "martin", "martinez", "miller", 
    "mitchell", "moore", "morris", "nelson", "nguyen", "perez", "ramirez", 
    "rivera", "roberts", "robinson", "rodriguez", "samuel", "sanchez", "scott", 
    "smith", "taylor", "thomas", "thompson", "torres", "walker", "william", 
    "williams", "wilson", "wright", "young",
    # Specific Historical Figures identified in valid docs
    "jefferson", "hancock", "franklin", "livingston", "sherman",
    "robert", "patrick", "henry"
]

# 3. Generate Combinations
combos = set()

# A: Anchor + Name (Linguistic structure)
for anchor in anchors:
    for name in names:
        combos.add(f"{anchor}{name}")
        combos.add(f"{name}{anchor}")

# B: Name + Name (Full Name reconstruction e.g. thomasbeale)
# We do a permutation. 
for n1 in names:
    for n2 in names:
        if n1 != n2:
            combos.add(f"{n1}{n2}")

# C: Singletons (Just the names and anchors themselves)
for n in names:
    combos.add(n)
for a in anchors:
    combos.add(a)

# Add standard Name+Surname specific overrides if not caught by permutation
specific_pairs = ["thomasbeale", "robertmorriss", "jamesmadison", "patrickhenry"]
for p in specific_pairs:
    combos.add(p)

    
# 4. Write to file
sorted_combos = sorted(list(combos))
with open(output_file, "w") as f:
    for c in sorted_combos:
        f.write(c + "\n")

print(f"Generated {len(sorted_combos)} combinations in {output_file}")
print("Sample:", sorted_combos[:5])
