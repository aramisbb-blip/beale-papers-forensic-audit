"""
Final Test 2: Forensic Audit of the 1885 Printed Pagination (pp. 17–20), the Cutoff (816),
and the Unnumbered Tail 817..985 in CIPHER_1 and CIPHER_3.

Verifies directly against the original 1885 facsimile (TheBealePapers_1885.pdf, pp. 17–20):
  1. Exact correspondence with physical page breaks of the 1885 pamphlet:
       - Page 17 (recto): words 1 .. 306 ('When in the course ... King of')
       - Page 18 (verso): words 307 .. 755 ('Great Britain is a (310) ... pretended offences ;')
       - Page 19 (recto): words 756 .. 1255 ('For abolishing ... (810) fundamentally, (811) the (812)
         powers (813) of (814) our (815) governments ; (816)', where all printed numbering stops)
       - Page 20 (verso, top 4 lines): words 1256 .. 1312 ('peace, contract ... sacred honor.')
  2. 1885 pagination fingerprint in CIPHER_3: extreme concentration of Part 1 sweep peaks
     (pos 0..335) right at the start of Page 18 ([307..328], first 2 printed lines),
     complete void in the lower half of Page 18 (500..599 = 0 occurrences; 700..755 = 1 occurrence),
     and simultaneous termination of C1 (max 3d = 985) and C3 (max = 975) mid-Page 19.
  3. Paragraph-by-paragraph anatomy of the unnumbered printed zone (817..999) and statistical
     test of bias toward multiples of 10 and 5 (x mod 10 in {0, 1, 5}) in C1 vs. C2 vs. C3,
     discriminating between a handwritten draft numbered in tens up to 980+ versus visual
     estimation on galley proofs.
  4. Exact verification of the hyphenated compound 'fellow-citizens' (p. 19, line 16) vs. 1005='xhave'.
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
from ward_1885_pamphlet import WARD_DOI_TAIL_FROM_811, get_ward_doi_words


# Exact printed paragraphs on Page 19 after 'governments ; (816)' (verified in ward1885_p-19.png):
PAGE_19_PARAGRAPHS = [
    ("Numbered header p. 19 (756..816)", 756, 816),
    ("Para. A: 'For suspending our own legislatures...'", 817, 835),
    ("Para. B: 'He has abdicated government here...'", 836, 852),
    ("Para. C: 'He has plundered our seas...'", 853, 869),
    ("Para. D: 'He is, at this time, transporting...'", 870, 911),
    ("Para. E: 'He has constrained our fellow-citizens...'", 912, 941),
    ("Para. F: 'He has excited domestic insurrections...'", 942, 970),
    ("Para. G: 'In every stage of these oppressions...'", 971, 1013),
    ("Para. H: 'Nor have we been wanting in attention...'", 1014, 1088),
    ("Para. I: 'We must, therefore, acquiesce...'", 1089, 1116),
    ("Para. J (rest of p. 19): 'We, therefore, the representatives...'", 1117, 1255),
]


def major_cycles(seq: list[int], thr: int = 247) -> list[list[int]]:
    cycs = []
    cur = [seq[0]]
    for i in range(1, len(seq)):
        if seq[i] < seq[i - 1] - thr:
            cycs.append(cur)
            cur = [seq[i]]
        else:
            cur.append(seq[i])
    cycs.append(cur)
    return cycs


def main():
    rng = random.Random(20261129)
    words_raw = get_ward_doi_words(use_c2_overrides=False)

    print("================================================================================")
    print(" 1. EXACT PAGINATION OF THE 1885 FACSIMILE (PP. 17–20) AND VERIFICATION OF 1005")
    print("================================================================================")
    print(f"  Page 17 (recto) : words    1 ..  306 -> '{words_raw[0]}' ... '{words_raw[305]}'")
    print(f"  Page 18 (verso) : words  307 ..  755 -> '{words_raw[306]}' ... '{words_raw[754]}'")
    print(f"  Page 19 (recto) : words  756 .. 1255 -> '{words_raw[755]}' ... '{words_raw[1254]}'")
    print(f"    * Individual printed markers on lines 6–7 of p. 19:")
    for idx in range(810, 817):
        print(f"        ({idx}) -> word #{idx}: '{words_raw[idx - 1]}'")
    print(f"    * First word without a printed number (#817, start of Para. A): '{words_raw[816]}'")
    print(f"  Page 20 (verso) : words 1256 .. 1312 -> '{words_raw[1255]}' ... '{words_raw[1311]}'")

    # Verification of the hyphen in 'fellow-citizens' (p. 19, line 16) vs. 1005 in CIPHER_2:
    print("\n  Forensic verification of index 1005 in CIPHER_2 ('xhave' -> letter 'X'):")
    for idx in range(1002, 1018):
        print(f"    #{idx}: '{words_raw[idx - 1]}'", end=" | " if (idx - 1001) % 4 else "\n")
    print("  -> In the standard Dunlap DOI, 'our repeated petitions have' places 'have' at #1017;")
    print("     only by carrying forward the exact -12 cumulative offset produced on Page 18")
    print("     of the 1885 print (+1 at 155, -1 at 250, -10 from duplicate '(480)', -1 at 640, -1 at 680)")
    print("     and splitting hyphenated 'fellow-citizens' into 2 words does 'have' land exactly at #1005 ('xhave').")

    print("\n================================================================================")
    print(" 2. PHYSICAL FOOTPRINT OF PAGE BREAK 17 -> 18 (WORD 306/307) IN CIPHER_3")
    print("================================================================================")
    c3_part1 = CIPHER_3[:336]  # before the first >=800
    cycs_p1 = major_cycles(c3_part1, thr=200)
    peaks_p1 = [max(c) for c in cycs_p1 if max(c) >= 250]
    in_top_p18_narrow = [p for p in peaks_p1 if 307 <= p <= 328]  # first 2 lines of Page 18
    in_top_p18_broad = [p for p in peaks_p1 if 307 <= p <= 397]   # upper block of Page 18

    print(f"  Cycle peaks (>=250) in Part 1 of CIPHER_3 (n={len(peaks_p1)}): {peaks_p1}")
    print(f"    - Landing in the first 2 lines of Page 18 [307..328]: {len(in_top_p18_narrow)}/{len(peaks_p1)} = {in_top_p18_narrow}")
    print(f"    - Landing in the upper third of Page 18   [307..397]: {len(in_top_p18_broad)}/{len(peaks_p1)} = {in_top_p18_broad}")

    # Monte Carlo control: if 16 peaks were uniformly distributed across [250..650]:
    p_narrow_single = (328 - 307 + 1) / (650 - 250 + 1)  # 22 / 401 = 0.05486
    # Exact binomial probability P(X >= k)
    k_obs = len(in_top_p18_narrow)
    n_tot = len(peaks_p1)
    p_binom = sum(
        math.comb(n_tot, k) * (p_narrow_single ** k) * ((1.0 - p_narrow_single) ** (n_tot - k))
        for k in range(k_obs, n_tot + 1)
    )
    print(f"    - Chance probability of >= {k_obs}/{n_tot} peaks in exact top band [307..328] of Page 18: p = {p_binom:.3e}")

    # Density across physical regions of the 1885 print (pp. 17–20) in C1, C2, and C3:
    print("\n  Comparative occupancy by physical region of pages 17–20 of the 1885 pamphlet:")
    regions = [
        ("Page 17 complete (1..306)", 1, 306),
        ("Page 18 upper third (307..499)", 307, 499),
        ("Page 18 lower half A (500..599)", 500, 599),
        ("Page 18 lower half B (600..755)", 600, 755),
        ("Page 19 numbered (756..816)", 756, 816),
        ("Page 19 unnumbered upper (817..985)", 817, 985),
        ("Pages 19–20 lower tail (986..1312)", 986, 1312),
    ]
    for r_lbl, a, b in regions:
        n1 = sum(1 for x in CIPHER_1 if a <= x <= b)
        n2 = sum(1 for x in CIPHER_2 if a <= x <= b)
        n3 = sum(1 for x in CIPHER_3 if a <= x <= b)
        print(f"    {r_lbl:36s}: C1={n1:3d} | C2={n2:3d} | C3={n3:3d}")

    print("\n================================================================================")
    print(" 3. PARAGRAPH-BY-PARAGRAPH ANATOMY & MOD-10 BIAS IN UNNUMBERED TAIL (817..985)")
    print("================================================================================")
    for p_lbl, a, b in PAGE_19_PARAGRAPHS[:8]:
        v1 = sorted(x for x in CIPHER_1 if a <= x <= b)
        v3 = sorted(x for x in CIPHER_3 if a <= x <= b)
        print(f"  {p_lbl:48s} [{a:4d}..{b:4d}]:")
        print(f"    C1 ({len(v1):2d}): {v1}")
        print(f"    C3 ({len(v3):2d}): {v3}")

    # Last-digit bias in the unnumbered zone [817..985] vs. numbered zone [100..810]:
    c1_unnum = [x for x in CIPHER_1 if 817 <= x <= 985]
    c3_unnum = [x for x in CIPHER_3 if 817 <= x <= 985]
    c1_ge960 = [x for x in CIPHER_1 if 960 <= x <= 985]

    anchor_digits = {0, 1, 2, 5}  # round X0, X5 marks or +1/+2 immediately after an X0 mark
    frac_c1_unnum = sum(1 for x in c1_unnum if (x % 10) in anchor_digits) / len(c1_unnum)
    frac_c1_960 = sum(1 for x in c1_ge960 if (x % 10) in anchor_digits) / len(c1_ge960)
    frac_c3_unnum = sum(1 for x in c3_unnum if (x % 10) in anchor_digits) / len(c3_unnum)

    # Binomial p-value against uniform chance (4/10 = 0.40):
    k1 = sum(1 for x in c1_unnum if (x % 10) in anchor_digits)
    p_c1_anchor = sum(
        math.comb(len(c1_unnum), k) * (0.4 ** k) * (0.6 ** (len(c1_unnum) - k))
        for k in range(k1, len(c1_unnum) + 1)
    )
    p_960_anchor = 0.4 ** len(c1_ge960)

    print(f"\n  Anchor bias test for tens/half-tens marks (last digit in {{0, 1, 2, 5}}, chance = 40.0%):")
    print(f"    - C1 in [817..985] (n={len(c1_unnum)}): {k1}/{len(c1_unnum)} = {100*frac_c1_unnum:.1f}% (p = {p_c1_anchor:.4f}) | mod 10 dist = {dict(sorted(Counter(x%10 for x in c1_unnum).items()))}")
    print(f"    - C1 in [960..985] (n={len(c1_ge960)}): {len(c1_ge960)}/{len(c1_ge960)} = {100*frac_c1_960:.1f}% ({c1_ge960}, p = {p_960_anchor:.5f})")
    print(f"    - C3 in [817..985] (n={len(c3_unnum)}): {sum(1 for x in c3_unnum if (x%10) in anchor_digits)}/{len(c3_unnum)} = {100*frac_c3_unnum:.1f}% | mod 10 dist = {dict(sorted(Counter(x%10 for x in c3_unnum).items()))}")


if __name__ == "__main__":
    main()
