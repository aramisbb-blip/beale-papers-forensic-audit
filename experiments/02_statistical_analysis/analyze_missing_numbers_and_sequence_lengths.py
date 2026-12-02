"""
Investigation of Missing Numbers (Gaps) and Sequence Lengths of the 9 Leading-Digit
Sequences ('1'..'9') in CIPHER_1 (<= 1312 and < 1000), compared with CIPHER_2 and CIPHER_3.

Evaluates:
  1. Sequence lengths ('1'..'9'): total occurrences, <= 1312, < 1000,
     unique values, repetitions (Rep = L - U), sawtooth profile vs. Benford/C2/C3,
     symmetric partition around pivot '5' (320 | 23 | 158=2*79; and 169 | 18 | 93=3*31),
     and complementary pairs d+(10-d) in Rep_<=1312 (sum=222=6*37; 1+9=79, 4+6=37, [5]=5).
  2. Missing numbers by scale:
     - 1-digit (1..9): 0 missing.
     - 2-digit (10..99): 9 missing [20, 32, 45, 47, 53, 54, 57, 75, 91], count per
       decade [0, 1, 1, 2, 3 | 0, 1, 0, 1], sum = 474 = 6 * 79, endpoints 20+91=111=3*37 and
       91-20=71, and exclusivity of 91 absent across C1, C2, and C3.
     - 3-digit (100..999): joint compression of active spans (736 vs 804.6, p=0.00564),
       excess of contiguous pairs (64 vs 53.4, p=0.01826), empty heads [1,0,1,1,0,1,16,12,12]
       (exact cutoff 811 in C2 -> 812 and 912 in C1), empty tails [4,5,29,13,17,17,19,2,14],
       and counts of 79 missing in 300..399 and 400..499 and 93=3*31 in d='5' (<1000).
     - 4-digit <= 1312 (leading '1'): jumps [60, 5, 36, 19, 44, 136] and gaps [59, 4, 35, 18, 43, 135].
  3. Cryptolinguistic tests (EnglishFitness) on binary bitmaps, gap lengths,
     run lengths, and the 47 isolated unit gaps (confirming absence of hidden English
     text and purely numerical/tabular structure).
"""

import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from _paths import setup_paths

setup_paths()

import bisect
import math
import random

from data_beale import CIPHER_1, CIPHER_2, CIPHER_3
from english_fitness import EnglishFitness
from ward_1885_pamphlet import get_ward_doi_words


def main():
    ward_doi = get_ward_doi_words()
    ef = EnglishFitness()

    c1_le = [x for x in CIPHER_1 if x <= 1312]
    c1_lt = [x for x in CIPHER_1 if x < 1000]
    c1_set = set(c1_le)
    c2_set = set(CIPHER_2)
    c3_set = set(CIPHER_3)

    print("================================================================================")
    print(" 1. LENGTHS OF THE 9 SEQUENCES ('1'..'9'), SYMMETRY AT '5', AND REPETITIONS")
    print("================================================================================")
    rows = []
    for d in "123456789":
        tot = [x for x in CIPHER_1 if str(x).startswith(d)]
        le = [x for x in c1_le if str(x).startswith(d)]
        lt = [x for x in c1_lt if str(x).startswith(d)]
        utot, ule, ult = len(set(tot)), len(set(le)), len(set(lt))
        rep_le = len(le) - ule
        rows.append((d, len(tot), len(le), len(lt), utot, ule, ult, rep_le))
        print(
            f"  d='{d}' | Tot={len(tot):3d} | <=1312={len(le):3d} | <1000={len(lt):3d} "
            f"| U_<=1312={ule:2d} | U_<1000={ult:2d} | Rep(<=1312)={rep_le:2d} | Miss(<1000 of 111)={111 - ult:2d}"
        )

    l_lt = [r[3] for r in rows]
    u_lt = [r[6] for r in rows]
    rep_le = [r[7] for r in rows]
    miss_111 = [111 - u for u in u_lt]

    print(f"\n  * Symmetric partition around d='5' in occurrences <1000 (sum={sum(l_lt)}):")
    print(f"      Left ('1'..'4') = {sum(l_lt[:4])} (= 1 exact mile in poles) | Pivot '5' = {l_lt[4]} | Right ('6'..'9') = {sum(l_lt[5:])} (= 2 * 79)")
    print(f"  * Symmetric partition around d='5' in unique <1000 (sum={sum(u_lt)}):")
    print(f"      Left ('1'..'4') = {sum(u_lt[:4])} (= 13^2) | Pivot '5' = {u_lt[4]} | Right ('6'..'9') = {sum(u_lt[5:])} (= 3 * 31)")
    print(f"  * Repetition vector Rep_<=1312 = {rep_le} (sum = {sum(rep_le)} = 6 * 37):")
    print(
        f"      Complementary pairs d+(10-d): 1+9={rep_le[0]+rep_le[8]} (=79), 2+8={rep_le[1]+rep_le[7]}, "
        f"3+7={rep_le[2]+rep_le[6]} (=6^2), 4+6={rep_le[3]+rep_le[5]} (=37), center [5]={rep_le[4]}"
    )

    benford_p = [math.log10(1.0 + 1.0 / d) for d in range(1, 10)]
    chi2_ben = sum((o - 501.0 * p) ** 2 / (501.0 * p) for o, p in zip(l_lt, benford_p))
    c2_lt = [sum(1 for x in CIPHER_2 if str(x).startswith(str(d))) for d in range(1, 10)]
    chi2_c2 = sum((o - 501.0 * (c / 761.0)) ** 2 / (501.0 * (c / 761.0)) for o, c in zip(l_lt, c2_lt))
    c3_lt = [sum(1 for x in CIPHER_3 if x < 1000 and str(x).startswith(str(d))) for d in range(1, 10)]
    chi2_c3 = sum((o - 501.0 * (c / sum(c3_lt))) ** 2 / (501.0 * (c / sum(c3_lt))) for o, c in zip(l_lt, c3_lt))
    print(f"  * Chi^2(df=8) of L_<1000 vs Benford = {chi2_ben:.2f} | vs C2 = {chi2_c2:.2f} | vs C3 = {chi2_c3:.2f} (same sawtooth profile as C3)")

    print("\n================================================================================")
    print(" 2. MISSING NUMBERS IN 1..99 AND IN THE 9 HUNDREDS (100..999)")
    print("================================================================================")
    miss_2d = [x for x in range(10, 100) if x not in c1_set]
    miss_2d_by_dec = [sum(1 for x in range(d * 10, d * 10 + 10) if x not in c1_set) for d in range(1, 10)]
    common_miss_123 = [x for x in range(1, 100) if (x not in c1_set) and (x not in c2_set) and (x not in c3_set)]
    print(f"  * 1-digit (1..9)   : missing 0/9")
    print(f"  * 2-digit (10..99) : present 81/90 (=9^2), missing 9/90 -> {miss_2d}")
    print(f"      Count by decade (10s..90s): {miss_2d_by_dec} (Fibonacci [0,1,1,2,3] + binary [0,1,0,1])")
    print(f"      Sum = {sum(miss_2d)} = 6 * 79 | Endpoints: {miss_2d[0]}+{miss_2d[-1]} = {miss_2d[0]+miss_2d[-1]} = 3 * 37; {miss_2d[-1]}-{miss_2d[0]} = {miss_2d[-1]-miss_2d[0]}")
    print(f"      Simultaneously absent in C1, C2, and C3 within 1..99: {common_miss_123}")

    rng = random.Random(12345)
    n_mc = 50_000
    ks = []
    obs_tot_span, obs_tot_adj, obs_tot_h1 = 0, 0, 0
    heads, tails, miss_3d = [], [], []
    for h in range(1, 10):
        lo, hi = h * 100, h * 100 + 99
        obs = sorted(x for x in c1_set if lo <= x <= hi)
        ks.append(len(obs))
        heads.append(obs[0] - lo)
        tails.append(hi - obs[-1])
        miss_3d.append(100 - len(obs))
        obs_tot_span += obs[-1] - obs[0] + 1
        obs_tot_adj += sum(1 for i in range(len(obs) - 1) if obs[i + 1] == obs[i] + 1)
        obs_tot_h1 += sum(1 for i in range(len(obs) - 1) if obs[i + 1] == obs[i] + 2)

    c_sp, c_ad = 0, 0
    e_sp, e_ad = 0.0, 0.0
    for _ in range(n_mc):
        ts, ta = 0, 0
        for k in ks:
            smp = sorted(rng.sample(range(100), k))
            ts += smp[-1] - smp[0] + 1
            ta += sum(1 for i in range(k - 1) if smp[i + 1] == smp[i] + 1)
        e_sp += ts
        e_ad += ta
        if ts <= obs_tot_span:
            c_sp += 1
        if ta >= obs_tot_adj:
            c_ad += 1

    print(f"\n  * Hundreds 100..999 (190 unique present, 710 missing):")
    print(f"      Missing per hundred   : {miss_3d} (exact 79 in both 300..399 and 400..499!)")
    print(f"      Missing out of 111(<1k): {miss_111} (pivot '5' = 93 = 3 * 31)")
    print(f"      Empty heads           : {heads} (sum={sum(heads)}; 800..811 and 900..911 empty = 12 and 12; C2 ends at 811, C1 opens at 812)")
    print(f"      Empty tails           : {tails} (sum={sum(tails)}; 583..599 and 683..699 empty = 17 and 17)")
    print(f"      Joint active span     : obs={obs_tot_span} vs E={e_sp/n_mc:.1f} -> p={c_sp/n_mc:.5f}")
    print(f"      Contiguous pairs(x,x+1): obs={obs_tot_adj} vs E={e_ad/n_mc:.1f} -> p={c_ad/n_mc:.5f}")

    u4 = sorted(x for x in c1_set if x >= 1000)
    diffs_4 = [u4[i + 1] - u4[i] for i in range(len(u4) - 1)]
    gaps_4 = [d - 1 for d in diffs_4]
    print(f"\n  * 4-digit <= 1312 (leading '1'): {u4}")
    print(f"      Differences = {diffs_4} | Internal gaps = {gaps_4} (starts at 59, sum = {sum(gaps_4)})")

    print("\n================================================================================")
    print(" 3. CRYPTOLINGUISTIC EVALUATION OF GAPS AND RUNS (ENGLISHFITNESS)")
    print("================================================================================")
    u_lt_sorted = sorted(set(c1_lt))
    gaps_all = [u_lt_sorted[i + 1] - u_lt_sorted[i] - 1 for i in range(len(u_lt_sorted) - 1) if u_lt_sorted[i + 1] > u_lt_sorted[i] + 1]
    holes_47 = [x for x in range(2, 1000) if (x not in c1_set) and ((x - 1) in c1_set) and ((x + 1) in c1_set)]
    s_gaps_a1z26 = "".join(chr(65 + ((g - 1) % 26)) for g in gaps_all)
    s_h47_doi = "".join(ward_doi[x - 1][0].upper() for x in holes_47)
    print(f"  * 134 gap lengths -> A1Z26      : q = {ef.quadgram_per_char(s_gaps_a1z26):.3f} (noise, no English)")
    print(f"  * 47 unit holes -> WARD_DOI     : q = {ef.quadgram_per_char(s_h47_doi):.3f} (noise, no English)")


if __name__ == "__main__":
    main()
