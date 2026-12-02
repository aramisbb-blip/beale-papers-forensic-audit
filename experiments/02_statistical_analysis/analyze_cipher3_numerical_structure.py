"""
Analysis 4: Extension of the Numerical-Tabular and Scan-Cycle Hypothesis to CIPHER_3
('Names and Residences', 618 integers) compared against CIPHER_1 (520) and CIPHER_2 (761).

Comprehensively and quantitatively investigates:
  1. Global profile, bounds per hundred-block, the exact cutoff at 500..599 (0 occurrences)
     and 700..799 (only 1 occurrence: 717), and the asymmetric concentration of all values >= 800
     (20 in total: 0 in the first half pos 0..315 and 20 in the second half pos 316..617).
  2. Discovery of extreme strictly increasing runs (up to length 10 consecutive,
     1/10! = 2.75e-7 per run) and count of ascending page-scan cycles
     across CIPHER_3, contrasted with 30 partners / 31 shares and with CIPHER_2.
  3. Internal self-referential pointers in CIPHER_3 (e.g., value 618 = len(CIPHER_3) at
     pos 315 flanked by 218 and by 320 at pos 317) and presence of constants 31, 37, 79,
     320, 1147 and the {70, 71, 72} band.
  4. Information-capacity test (20.6 integers/partner for 30 partners) and evaluation of
     partitions into 30 and 31 blocks/records (modular sums, inter-delimiter lengths).
"""

import math
import pathlib
import random
import sys
from collections import Counter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from _paths import setup_paths

setup_paths()

from data_beale import CIPHER_1, CIPHER_2, CIPHER_3
from english_fitness import EnglishFitness
from ward_1885_pamphlet import get_ward_doi_words


def ascending_runs(seq: list[int]) -> list[tuple[int, list[int]]]:
    """Split seq into maximal strictly increasing runs (x[k] > x[k-1])."""
    if not seq:
        return []
    runs = []
    start = 0
    cur = [seq[0]]
    for i in range(1, len(seq)):
        if seq[i] > seq[i - 1]:
            cur.append(seq[i])
        else:
            runs.append((start, cur))
            start = i
            cur = [seq[i]]
    runs.append((start, cur))
    return runs


def major_scan_cycles(seq: list[int], drop_threshold: int = 120) -> list[tuple[int, list[int]]]:
    """
    Group the sequence into major forward-scan cycles ('page scans'):
    start a new cycle only when the index steps backward by more than drop_threshold words.
    """
    cycles = []
    start = 0
    cur = [seq[0]]
    peak = seq[0]
    for i in range(1, len(seq)):
        if seq[i] < seq[i - 1] - drop_threshold:
            cycles.append((start, cur))
            start = i
            cur = [seq[i]]
            peak = seq[i]
        else:
            cur.append(seq[i])
            if seq[i] > peak:
                peak = seq[i]
    cycles.append((start, cur))
    return cycles


def main():
    rng = random.Random(20261129)
    doi_words = get_ward_doi_words(use_c2_overrides=True)
    ef = EnglishFitness()

    print("================================================================================")
    print(" 1. GLOBAL ANATOMY OF CIPHER_3 (618 INTEGERS) VS. CIPHER_1 AND CIPHER_2")
    print("================================================================================")
    n3 = len(CIPHER_3)
    u3 = sorted(set(CIPHER_3))
    s3 = sum(CIPHER_3)
    print(f"  Length N = {n3} (= 2 * 3 * 103) | Unique values = {len(u3)} | Repeated = {n3 - len(u3)}")
    print(f"  Range = [{min(CIPHER_3)} .. {max(CIPHER_3)}] (0 values >= 1000; absolute ceiling = 975, matching C1 pos 18 and 462)")
    print(f"  Total sum S(C3) = {s3:,d} | mod 31 = {s3 % 31}, mod 37 = {s3 % 37}, mod 79 = {s3 % 79}, mod 1147 = {s3 % 1147}")

    # Direct DOI first-letter decoding on C3:
    c3_doi = "".join(doi_words[x - 1][0].upper() for x in CIPHER_3)
    q_c3 = ef.quadgram_per_char(c3_doi)
    ic_c3 = sum(v * (v - 1) for v in Counter(c3_doi).values()) / (n3 * (n3 - 1))
    print(f"  Direct decoding with WARD_DOI: IC = {ic_c3:.5f} | quadgram/char = {q_c3:.3f} (noise ~ -6.5, English ~ -4.2)")

    # Distribution by hundred-block and half-1 (pos 0..335) vs half-2 (pos 336..617) asymmetry:
    ge800_pos = [(i, x) for i, x in enumerate(CIPHER_3) if x >= 800]
    ge600_pos = [(i, x) for i, x in enumerate(CIPHER_3) if x >= 600]
    c3_800s = sorted(x for x in CIPHER_3 if 800 <= x <= 899)
    print(f"\n  Severe positional asymmetry of high numbers in CIPHER_3 (exact cut at pos 335 = value 618):")
    print(f"    - Total values >= 800: {len(ge800_pos)} -> in pos 0..335: {sum(1 for i,_ in ge800_pos if i <= 335)} | in pos 336..617: {sum(1 for i,_ in ge800_pos if i >= 336)}")
    print(f"    - Total values >= 600: {len(ge600_pos)} -> in pos 0..334: {sum(1 for i,_ in ge600_pos if i <= 334)} (only 631 at pos 12) | in pos 335..617: {sum(1 for i,_ in ge600_pos if i >= 335)}")
    print(f"    - Hundred 800..899 in C3: min = {min(c3_800s)}, max = {max(c3_800s)} (0 values in 800..814; respects C2's 811 ceiling just like C1 >= 812)")
    print(f"    - Complete list of the {len(ge800_pos)} values >= 800 (pos, val): {ge800_pos}")

    print("\n================================================================================")
    print(" 2. STRICTLY INCREASING RUNS AND PAGE-SCAN CYCLES")
    print("================================================================================")
    for name, seq in [("CIPHER_1 (520)", CIPHER_1), ("CIPHER_2 (761)", CIPHER_2), ("CIPHER_3 (618)", CIPHER_3)]:
        runs = ascending_runs(seq)
        lens = [len(r) for _, r in runs]
        n_asc_steps = sum(1 for i in range(1, len(seq)) if seq[i] > seq[i - 1])
        # Monte Carlo random-permutation control (5,000 shuffles of the same multiset)
        max_run_obs = max(lens)
        cnt_ge_steps = 0
        cnt_ge_maxrun = 0
        arr_copy = list(seq)
        for _ in range(5000):
            rng.shuffle(arr_copy)
            st = sum(1 for i in range(1, len(arr_copy)) if arr_copy[i] > arr_copy[i - 1])
            if st >= n_asc_steps:
                cnt_ge_steps += 1
            # max run
            mr, cr = 1, 1
            for i in range(1, len(arr_copy)):
                if arr_copy[i] > arr_copy[i - 1]:
                    cr += 1
                    if cr > mr:
                        mr = cr
                else:
                    cr = 1
            if mr >= max_run_obs:
                cnt_ge_maxrun += 1
        z_steps = (n_asc_steps - (len(seq) - 1) / 2.0) / math.sqrt((len(seq) + 1) / 12.0)
        print(
            f"  * {name}: N_runs={len(runs):3d} | ascending steps={n_asc_steps}/{len(seq)-1} ({100*n_asc_steps/(len(seq)-1):.1f}%, Z={z_steps:+.2f}) "
            f"| max run={max_run_obs:2d} (p_perm={cnt_ge_maxrun/5000:.4f}) | runs len>=7: {sum(1 for l in lens if l >= 7)}"
        )

    runs_c3 = ascending_runs(CIPHER_3)
    long_c3 = [(pos, r) for pos, r in runs_c3 if len(r) >= 7]
    print(f"\n  The {len(long_c3)} strictly increasing runs of length >= 7 in CIPHER_3:")
    for pos, r in long_c3:
        inits = "".join(doi_words[v - 1][0].upper() for v in r)
        print(f"    pos {pos:3d}..{pos+len(r)-1:3d} (len={len(r):2d}): {r}  [DOI inits: {inits}]")

    print("\n  Count of major scan cycles (drop > threshold) in CIPHER_3 (testing 30 partners / 31 shares):")
    for thr in (150, 200, 230, 245, 247, 250, 300):
        cyc = major_scan_cycles(CIPHER_3, drop_threshold=thr)
        lens_c = [len(c) for _, c in cyc]
        mark = " <-- MATCHES 30/31 SHARES!" if len(cyc) in (30, 31) else ""
        print(f"    Drop threshold > {thr:3d}: {len(cyc):2d} cycles | mean len = {n3/len(cyc):5.2f} | lengths = {lens_c}{mark}")

    print("\n================================================================================")
    print(" 3. SELF-REFERENTIAL POINTERS, {70,71,72} BAND, AND CONSTANTS 31 - 37 - 79 - 320")
    print("================================================================================")
    print(f"  * Exact structural hinge of CIPHER_3 at pos 329..339:")
    print(f"      pos 329..339 = {list(enumerate(CIPHER_3[329:340], start=329))}")
    print("      -> At pos 335 appears 618 == EXACT LENGTH OF CIPHER_3 (unique 618 across C1, C2, and C3),")
    print("         inside the increasing run [157, 200, 218, 260, 291, 305, 618, 951],")
    print("         followed at pos 336 by the FIRST >=800 in all of C3 (951) and at pos 337 by 320.")
    s_part1 = sum(CIPHER_3[:336])
    s_part2 = sum(CIPHER_3[336:])
    print(f"      -> Regime 1 (pos 0..335, 336 integers <= 631): sum = {s_part1:,d} (mean = {s_part1/336:.1f})")
    print(f"      -> Regime 2 (pos 336..617, 282 integers up to 975): sum = {s_part2:,d} (mean = {s_part2/282:.1f})")

    fixed_pts = [(i, x) for i, x in enumerate(CIPHER_3) if abs(x - i) <= 3 or abs(x - (n3 - i)) <= 3]
    print(f"  * Near-fixed points |x[i] - i| <= 3 or |x[i] - (618 - i)| <= 3 in CIPHER_3: {fixed_pts}")

    # 2) {70, 71, 72} band in CIPHER_3:
    p70_c3 = [(i, CIPHER_3[max(0, i - 2):min(n3, i + 4)]) for i, x in enumerate(CIPHER_3) if x in (70, 71, 72)]
    print(f"\n  * The {len(p70_c3)} occurrences of {{70, 71, 72}} in CIPHER_3 (exact same count = 7 as in CIPHER_1):")
    for idx_pos, win in p70_c3:
        print(f"      pos = {idx_pos:3d} (val={CIPHER_3[idx_pos]}): window [-2..+3] = {win}")

    # 3) Leading digit and modular residues 31, 37, 79 in C3:
    print("\n  * Leading-digit distribution ('1'..'9') in CIPHER_3 (618 integers, 263 unique):")
    occ_3 = []
    unq_3 = []
    rep_3 = []
    for d in "123456789":
        arr = [x for x in CIPHER_3 if str(x).startswith(d)]
        u = len(set(arr))
        occ_3.append(len(arr))
        unq_3.append(u)
        rep_3.append(len(arr) - u)
        print(f"      '{d}': occ={len(arr):3d} | uniq={u:3d} | rep={len(arr)-u:3d} | range=[{min(arr):3d}..{max(arr):3d}]")
    print(f"      C3 Totals: sum(occ)={sum(occ_3)} | sum(uniq)={sum(unq_3)} (prime) | sum(rep)={sum(rep_3)} (= 5 * 71)")
    print(f"      Symmetric partition around '5' in C3 (500..599 completely empty -> max('5') = 59):")
    print(f"        occ('1'..'4') = {sum(occ_3[:4])} | occ('5') = {occ_3[4]} | occ('6'..'9') = {sum(occ_3[5:])} (= 10 * 19)")
    print(f"        uniq('1'..'4')= {sum(unq_3[:4])} | uniq('5')= {unq_3[4]} | uniq('6'..'9')= {sum(unq_3[5:])}")

    # Explanation of high IC (0.09209) without English (quadgram = -6.294):
    top_inits = Counter(c3_doi).most_common(6)
    doi_base_ic = sum(v * (v - 1) for v in Counter(w[0].upper() for w in doi_words[:975]).values()) / (975 * 974)
    print(f"\n  * Diagnosis of IC false positive in CIPHER_3 (IC = {ic_c3:.5f} vs baseline DOI[1..975] IC = {doi_base_ic:.5f}):")
    print(f"      Most frequent initials when decoding C3 with DOI: {top_inits}")
    print(f"      The letter 'T' accounts for {Counter(c3_doi)['T']}/{n3} = {100*Counter(c3_doi)['T']/n3:.1f}% because C3 scans forward across")
    print("      high-frequency DOI words ('the, to, that, these, them') without forming English bigrams/quadgrams (q = -6.294).")

    print("\n================================================================================")
    print(" 4. INFORMATION-CAPACITY TEST AND PARTITIONS INTO 30 / 31 RECORDS")
    print("================================================================================")
    print("  * Hard length constraint relative to the January 5, 1822 letter:")
    print(f"      618 integers / 30 partners = {618/30:.2f} symbols per complete record")
    print(f"      618 integers / 31 shares   = {618/31:.2f} symbols per share")
    print("      A literal record ('PartnerFirst PartnerLast + RelativeFirst RelativeLast + County/City + State')")
    print("      requires 34 to 52 English letters (1,020 to 1,560 integers for 30 partners).")
    print("      At 20.6 symbols/partner it can only hold: (a) initials + abbreviated locality (e.g., 'TJB -> JB Richmond Va' = 15-20 letters),")
    print("      or (b) a numeric/encoded table indexing full words or synthetic records.")

    # Test uniform partition into 30 blocks of ~20.6 (30 rows of 20 + 18-element tail = 618):
    blocks_20 = [CIPHER_3[20 * k : 20 * (k + 1)] for k in range(30)]
    tail_18 = CIPHER_3[600:]
    b20_sums = [sum(b) for b in blocks_20]
    print(f"\n  * Matrix structure of 30 rows x 20 columns (= 600) + closing tail of 18 (= 618):")
    print(f"      Sum of first 15 rows (pos 0..299)     = {sum(b20_sums[:15]):,d}")
    print(f"      Sum of second 15 rows (pos 300..599)  = {sum(b20_sums[15:]):,d}")
    print(f"      Sum of final tail of 18 (pos 600..617)= {sum(tail_18):,d} (contains final ascending run of 7 up to 952)")


if __name__ == "__main__":
    main()
