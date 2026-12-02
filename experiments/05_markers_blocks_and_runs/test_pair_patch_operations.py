"""
Patch / Modification Test Using Split Pairs from Numbers > 1312.
Base step:
  1. Remove the 11 numbers > 1312 from CIPHER_1 -> clean sequence C1_BASE (509 numbers).
     (Also evaluated by removing the 10 numbers > 1320 -> C1_BASE_510).
  2. Split each removed number into its pair (A, B):
     - 3rd digit != '0' -> (AB, CD): (16,29), (20,18), (13,17), (21,60), (17,80), (14,96), (18,17), (14,31)
     - 3rd digit == '0' -> (ABC, D): (170,1), (170,6), (290,6)

Tests the 6 requested operations:
  - DIRECT (position indicated by 1st number A, operating with 2nd number B):
      1. Substitute: C[pos(A)] = B
      2. Subtract  : C[pos(A)] = (C[pos(A)] - B) mod 1312
      3. Add       : C[pos(A)] = (C[pos(A)] + B) mod 1312
  - INVERSE (position indicated by 2nd number B, operating with 1st number A):
      4. Substitute: C[pos(B)] = A
      5. Subtract  : C[pos(B)] = (C[pos(B)] - A) mod 1312
      6. Add       : C[pos(B)] = (C[pos(B)] + A) mod 1312

Evaluated under both 1-based and 0-based indexing (plus matching A or B by VALUE
throughout the cipher), submitting every resulting sequence to the full decryption sweep
(including cascading ciphers such as Autokey and cumulative sums/differences where changing
early positions alters the entire message).
"""

import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from _paths import DATA_DIR, PROJECT_ROOT, setup_paths
setup_paths()

import string
import time

from data_beale import CIPHER_1, CIPHER_2, CIPHER_3
from english_fitness import EnglishFitness
from test_comma_split_gt1312 import split_4digit_comma
from test_strict_no_markers_1320 import SIGNERS_56
from track2_book_ciphers import load_candidate_corpora
from track5_grille_skip_transposition import rail_fence_decrypt, z_score_length_adjusted
from track6_polyalphabetic_polybius import fast_q_nums, solve_periodic_quadgram
from track8_blindspot_audit import sa_columnar_solve
from ward_1885_pamphlet import get_ward_doi_words, tokenize_words

ALPHA = string.ascii_uppercase


def apply_positional_ops(base: list[int], pairs: list[tuple[int, int]], direction: str, op: str, one_based: bool, mod_n: int) -> list[int]:
    arr = list(base)
    n = len(arr)
    for a, b in pairs:
        pos_raw, val = (a, b) if direction == "DIRECT" else (b, a)
        idx = (pos_raw - 1) if one_based else pos_raw
        if 0 <= idx < n:
            if op == "SUBSTITUTE":
                arr[idx] = ((val - 1) % mod_n) + 1
            elif op == "SUBTRACT":
                arr[idx] = ((arr[idx] - val - 1) % mod_n) + 1
            elif op == "ADD":
                arr[idx] = ((arr[idx] + val - 1) % mod_n) + 1
    return arr


def apply_value_match_ops(base: list[int], pairs: list[tuple[int, int]], direction: str, op: str, mod_n: int) -> list[int]:
    """Global variant: wherever value A (or B) appears, substitute/subtract/add B (or A)."""
    arr = list(base)
    for a, b in pairs:
        target_val, operand = (a, b) if direction == "DIRECT" else (b, a)
        for i in range(len(arr)):
            if arr[i] == target_val:
                if op == "SUBSTITUTE":
                    arr[i] = ((operand - 1) % mod_n) + 1
                elif op == "SUBTRACT":
                    arr[i] = ((arr[i] - operand - 1) % mod_n) + 1
                elif op == "ADD":
                    arr[i] = ((arr[i] + operand - 1) % mod_n) + 1
    return arr


def main():
    t0 = time.time()
    ef = EnglishFitness()
    qt = ef.q_table

    ward_1312 = get_ward_doi_words(use_c2_overrides=True)
    ward_ext = ward_1312 + SIGNERS_56

    c1_509 = [x for x in CIPHER_1 if x <= 1312]
    pairs_11 = [split_4digit_comma(x) for x in CIPHER_1 if x > 1312]

    c1_510 = [x for x in CIPHER_1 if x <= 1320]
    pairs_10 = [split_4digit_comma(x) for x in CIPHER_1 if x > 1320]

    print("=== 1. SPLIT PAIRS (A, B) EXTRACTED FROM THE 11 NUMBERS > 1312 ===")
    print("  Pairs:", pairs_11)
    print("  Note: In A, 170 (x2) and 14 (x2) repeat; in B, 17 (x2) and 6 (x2) repeat.")
    print("        In Substitute, the last write prevails; in Add/Subtract, both accumulate.")

    # Build all modified sequences (6 main operations x 1-based/0-based/by-value, across 509 and 510)
    modified_sequences: list[tuple[str, list[int], list[str]]] = []

    for direction in ("DIRECT", "INVERSE"):
        for op in ("SUBSTITUTE", "SUBTRACT", "ADD"):
            # Positional 1-based and 0-based over 509 (<=1312)
            for ob in (True, False):
                idx_lbl = "1b" if ob else "0b"
                seq509 = apply_positional_ops(c1_509, pairs_11, direction, op, one_based=ob, mod_n=1312)
                modified_sequences.append((f"POS509_{idx_lbl}|{direction}|{op}", seq509, ward_1312))

                seq510 = apply_positional_ops(c1_510, pairs_10, direction, op, one_based=ob, mod_n=1320)
                modified_sequences.append((f"POS510_{idx_lbl}|{direction}|{op}", seq510, ward_ext))

            # Also test applying pairs in REVERSE ORDER (for collision cases in Substitute: 170, 14, 17, 6)
            seq509_revp = apply_positional_ops(c1_509, list(reversed(pairs_11)), direction, op, one_based=True, mod_n=1312)
            modified_sequences.append((f"POS509_1b_revPairs|{direction}|{op}", seq509_revp, ward_1312))

            # Global VALUE-matching variant across the entire cipher
            seq_val = apply_value_match_ops(c1_509, pairs_11, direction, op, mod_n=1312)
            modified_sequences.append((f"VAL509|{direction}|{op}", seq_val, ward_1312))

    print("\n=== 2. DIRECT READING ON WARD_DOI OF THE 6 MAIN OPERATIONS (POSITIONAL 1-BASED) ===")
    for tag, seq, dw in modified_sequences:
        if tag.startswith("POS509_1b|"):
            l_str = "".join(dw[x - 1][0].upper() for x in seq)
            q = ef.quadgram_per_char(l_str)
            z = z_score_length_adjusted(q, len(l_str))
            cov4, w4 = ef.dp_word_segmentation(l_str)
            diffs_cnt = sum(1 for a, b in zip(c1_509, seq) if a != b)
            print(f"  {tag:30s} | changes={diffs_cnt:2d}/509 | z_adj={z:+5.2f} | q={q:.4f} | cov4={cov4:5.2f}% | words4={w4}")
            print(f"    sample[0..95]: {l_str[:95]}")

    print("\n=== 2B. DIRECT READING OF GLOBAL VALUE-MATCH VARIANT (CHANGES ALL OCCURRENCES OF A OR B) ===")
    for tag, seq, dw in modified_sequences:
        if tag.startswith("VAL509|"):
            l_str = "".join(dw[x - 1][0].upper() for x in seq)
            q = ef.quadgram_per_char(l_str)
            z = z_score_length_adjusted(q, len(l_str))
            cov4, w4 = ef.dp_word_segmentation(l_str)
            diffs_cnt = sum(1 for a, b in zip(c1_509, seq) if a != b)
            print(f"  {tag:30s} | changes={diffs_cnt:2d}/509 | z_adj={z:+5.2f} | q={q:.4f} | cov4={cov4:5.2f}% | words4={w4}")
            print(f"    sample[0..95]: {l_str[:95]}")

    # =========================================================================
    # 3. DEEP CRYPTOGRAPHIC SWEEP OVER ALL MODIFIED SEQUENCES
    #    Special focus on CASCADING ciphers (numerical and alphabetic Autokey,
    #    cumulative sums/differences) where changing early positions changes everything!
    # =========================================================================
    top_all = []
    total_evals = 0

    def record(s: str, tag: str):
        nonlocal total_evals
        clean = "".join(c for c in s.upper() if "A" <= c <= "Z")
        if len(clean) < 18:
            return
        total_evals += 1
        q = ef.quadgram_per_char(clean)
        z = z_score_length_adjusted(q, len(clean))
        if len(top_all) < 25 or z > top_all[-1][0]:
            top_all.append((z, q, tag, clean))
            top_all.sort(key=lambda r: r[0], reverse=True)
            if len(top_all) > 25:
                top_all.pop()

    primers_1_2 = [[a] for a in range(26)] + [[a, b] for a in range(26) for b in range(26)]
    primers_3 = [[a, b, c] for a in range(26) for b in range(26) for c in range(26)]
    corpora = load_candidate_corpora()

    for mtag, seq, dw in modified_sequences:
        ns = len(seq)
        nw = 1312 if ns == 509 else 1320
        l_1st = "".join(dw[x - 1][0].upper() for x in seq)
        l_last = "".join(dw[x - 1][-1].upper() for x in seq)
        record(l_1st, f"DIRECT|{mtag}|1st")
        record(l_last, f"DIRECT|{mtag}|last")

        # Numerical cascades (addition/subtraction numerical autokey + cumulative sum + differences)
        p_autokey_sub = []
        prev = 0
        for x in seq:
            cur = ((x - prev - 1) % nw) + 1
            p_autokey_sub.append(cur)
            prev = cur
        record("".join(dw[x - 1][0] for x in p_autokey_sub), f"CASCADE_NUM_AUTOKEY|{mtag}")

        cum_sum = []
        acc = 0
        for x in seq:
            acc = (acc + x) % nw
            cum_sum.append(acc if acc > 0 else nw)
        record("".join(dw[x - 1][0] for x in cum_sum), f"CASCADE_CUMSUM|{mtag}")
        record("".join(dw[(seq[i] - seq[i - 1] - 1) % nw][0] for i in range(1, ns)), f"DIFF|{mtag}")

        # Exclusive extraction of modified positions (in case the 11 edited positions hold a keyword!)
        # (Also visually inspected below; we test skips, Rail Fence, and columnar SA on 1b and VAL509)
        if "POS509_1b|" in mtag or "VAL509|" in mtag or "POS510_1b|" in mtag:
            for w in [6, 10, 13, 17, 20]:
                _, _, s_sa = sa_columnar_solve(l_1st, w, ef, steps=700, seed=77)
                record(s_sa, f"COL_SA|{mtag}|W={w}")
            for rails in [3, 4, 5, 7, 10, 13]:
                record(rail_fence_decrypt(l_1st, rails), f"RAIL|{mtag}|r={rails}")
            for k in range(2, 21):
                for off in range(k):
                    sub = l_1st[off::k]
                    if len(sub) >= 20:
                        record(sub, f"SKIP|{mtag}|k={k},o={off}")

            # Cascading alphabetic ciphers (PT and CT Autokey on the 6 main 1b variants + VAL509)
            c_nums = [ord(c) - 65 for c in l_1st]
            c80 = c_nums[:80]
            all_prs = primers_1_2 + (primers_3 if ("POS509_1b|" in mtag or "VAL509|" in mtag) else [])
            for pr in all_prs:
                plen = len(pr)
                # Plaintext-Autokey Vig (full cascade from any early change!)
                p80 = [0] * 80
                for i in range(80):
                    kv = pr[i] if i < plen else p80[i - plen]
                    p80[i] = (c80[i] - kv) % 26
                total_evals += 1
                if fast_q_nums(p80, qt) > -5.55:
                    pf = [0] * ns
                    for i, cv in enumerate(c_nums):
                        kv = pr[i] if i < plen else pf[i - plen]
                        pf[i] = (cv - kv) % 26
                    record("".join(ALPHA[x] for x in pf), f"AUTOKEY_PT_VIG|{mtag}|pr={''.join(ALPHA[x] for x in pr)}")

                # Plaintext-Autokey Beau
                for i in range(80):
                    kv = pr[i] if i < plen else p80[i - plen]
                    p80[i] = (kv - c80[i]) % 26
                total_evals += 1
                if fast_q_nums(p80, qt) > -5.55:
                    pf = [0] * ns
                    for i, cv in enumerate(c_nums):
                        kv = pr[i] if i < plen else pf[i - plen]
                        pf[i] = (kv - cv) % 26
                    record("".join(ALPHA[x] for x in pf), f"AUTOKEY_PT_BEAU|{mtag}|pr={''.join(ALPHA[x] for x in pr)}")

            # Quadgram Vigenère p=3..12 and main key books
            for p in [4, 6, 8, 10, 13]:
                _, k1, s1 = solve_periodic_quadgram(c_nums, p, qt, beaufort=False, restarts=2)
                record(s1, f"VIG_QUAD|{mtag}|p={p}|k={k1}")

            for bname in [
                "02_WARD_DOI_plus_BealeJan4",
                "07_Pamphlet_1885_Full",
                "10_US_Constitution_plus_BillOfRights",
                "H_washington_farewell_avalon",
                "H_kjv_genesis",
                "H_kjv_psalms",
                "H_kjv_john",
            ]:
                if bname in corpora:
                    bw = tokenize_words(corpora[bname])
                    if len(bw) >= 1320:
                        record("".join(bw[x - 1][0].upper() for x in seq), f"BOOK|{mtag}|{bname}|1st")

    # Also directly inspect the 11-letter word/string at the touched positions!
    print("\n=== 2C. INSPECTION OF THE 11 LETTERS AT THE MODIFIED POSITIONS (IN CASE THEY FORM AN ACROSTIC) ===")
    for direction in ("DIRECT", "INVERSE"):
        for op in ("SUBSTITUTE", "SUBTRACT", "ADD"):
            seq = apply_positional_ops(c1_509, pairs_11, direction, op, one_based=True, mod_n=1312)
            touched_indices = [(a - 1) if direction == "DIRECT" else (b - 1) for a, b in pairs_11]
            letters_11 = "".join(ward_1312[seq[idx] - 1][0].upper() for idx in touched_indices)
            letters_sorted = "".join(ward_1312[seq[idx] - 1][0].upper() for idx in sorted(set(touched_indices)))
            print(f"  {direction:7s} | {op:10s} -> pair_order='{letters_11}' | position_order='{letters_sorted}'")

    dt = time.time() - t0
    print(f"\n=== 3. SWEEP SUMMARY ({total_evals:,} TESTS IN {dt:.2f}s) ===")
    print("Real English reference (C2): z = +30.0, q = -4.3268, cov4 = 75.30% | Real discovery threshold: z_adj > +10.0\n")
    print("TOP 12 GLOBAL CANDIDATES:")
    for rank, (z, q, tag, txt) in enumerate(top_all[:12], 1):
        cov4, w4 = ef.dp_word_segmentation(txt)
        print(f"  #{rank:02d} | len={len(txt):3d} | z_adj={z:+5.2f} | q={q:.4f} | cov4={cov4:5.2f}% | {tag}")
        print(f"       words4={w4[:8]} | sample={txt[:78]}")


if __name__ == "__main__":
    main()
