
# PHASE 14-OFFSET-B: ANALYZING RESIDUAL DELTAS (EIGHT)
# Investigating the mathematical bridge between "iehjat" and "eight".

def analyze_bridge(fragment, target):
    print(f"--- 📐 BRIDGE ANALYSIS: '{fragment}' -> '{target}' ---")
    
    # Try all alignments since lengths differ
    best_matches = []
    for shift_pos in range(len(fragment) - len(target) + 1):
        slice_frag = fragment[shift_pos : shift_pos + len(target)]
        deltas = []
        for f, t in zip(slice_frag, target):
            d = (ord(t) - ord(f)) % 26
            deltas.append(d)
        best_matches.append((shift_pos, deltas, slice_frag))

    for pos, deltas, frag_part in best_matches:
        print(f"Alignment at pos {pos} ('{frag_part}'):")
        print(f"  Deltas: {deltas}")
        
    return best_matches

print("1. PREVIOUS RESULTS (ABOUT):")
# shabtu -> about (Assuming 'sh' are noise)
# Fragment 'abtu' vs 'abou'
# a->a (0), b->b (0), t->o (21), u->u (0)
print("  Deltas for 'abtu' vs 'about': [0, 0, 21, 0]\n")

print("2. CURRENT SEARCH (EIGHT):")
analyze_bridge("iehjat", "eight")

print("\n--- 🧐 CROSS-COMPARISON ---")
# Let's compare [0, 0, 21, 0] with the iehjat deltas
# If we assume 'i' is noise: 'ehjat' vs 'eight'
# e->e (0), h->i (1), j->g (23), a->h (7), t->t (0)
# This looks like [0, 1, 23, 7, 0]

print("Hypothesis: Is there a bibliographic shift?")
print("If DOI word index was I, maybe correct index is I + k?")
