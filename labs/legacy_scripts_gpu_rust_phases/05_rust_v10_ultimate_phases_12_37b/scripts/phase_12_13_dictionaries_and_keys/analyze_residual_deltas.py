
# PHASE 14-OFFSET: ANALYZING RESIDUAL DELTAS
# Analyzes the mathematical difference between the discovered fragment and the proposed plaintext.

fragment = "shabtuiehjat"
proposed = "asabouteight"

print(f"--- 📐 RESIDUAL DELTA ANALYSIS ---")
print(f"Fragment: {fragment}")
print(f"Proposed: {proposed}\n")

print(f"{'Frag':<6} | {'Prop':<6} | {'Delta (Prop-Frag)'}")
print("-" * 30)

deltas = []
for f, p in zip(fragment, proposed):
    # Calculate alphabetical distance (A=0, B=1...)
    f_val = ord(f) - ord('a')
    p_val = ord(p) - ord('a')
    
    # Delta (how many steps from fragment to proposed)
    delta = (p_val - f_val) % 26
    deltas.append(delta)
    
    print(f"  {f}    |   {p}    |   {delta:+d}")

print("\n--- PATTERN DETECTION ---")
print(f"Delta Sequence: {deltas}")

# Check for constant shift
if len(set(deltas)) == 1:
    print(f"RESULT: Constant Caesar Shift detected: {deltas[0]}")
else:
    # Check for simple cyclic patterns (Vigenere)
    for period in range(2, 6):
        if len(deltas) >= period * 2:
            is_cyclic = True
            for i in range(len(deltas) - period):
                if deltas[i] != deltas[i + period]:
                    is_cyclic = False
                    break
            if is_cyclic:
                print(f"RESULT: Cyclic Vigenere Pattern detected (Period {period}): {deltas[:period]}")
                break
    else:
        print("RESULT: No simple linear pattern detected. The shift might be algorithmic or bibliographic (DOI shift).")

# Bibliographic hypothesis: Could the Word Index be off?
# If fragment index was I, maybe correct index is I + Offset?
