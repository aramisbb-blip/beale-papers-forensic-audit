"""
Exhaustive Audit of Leading Digits {'1'..'9'} (<= 1312, 100% of DOI Domain) and Ceilings
per Hundred-Block in CIPHER_1 (Compared with CIPHER_2 and CIPHER_3).

Reproducibly documents:
  1. Global leading-digit distribution ('1'..'9') across the 520 integers of CIPHER_1.
  2. Complete catalog with exact 0-based position and digit length of the 509
     occurrences (287 distinct values) <= 1312 starting with '1'..'9' in CIPHER_1
     (explicitly excluding the 11 values > 1312: 8 starting with '1' and 3 starting with '2').
  3. Truncated-ceiling anomaly before hundred-block transitions in CIPHER_1 (370, 486,
     582, 682, 780) and exact ceiling match with CIPHER_2 in hundreds
     400..499 (max = 486 in both) and 500..599 (max = 582 in both).
"""

import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from _paths import setup_paths

setup_paths()

from data_beale import CIPHER_1, CIPHER_2, CIPHER_3


def main():
    print("================================================================================")
    print(" 1. GLOBAL LEADING-DIGIT DISTRIBUTION ('1'..'9') IN CIPHER_1 (520 INTEGERS)")
    print("================================================================================")
    for d in "123456789":
        arr = [x for x in CIPHER_1 if str(x).startswith(d)]
        uniq = sorted(set(arr))
        ge1000 = [x for x in arr if x >= 1000]
        print(
            f"  Digit '{d}': {len(arr):3d} occurrences ({100*len(arr)/len(CIPHER_1):5.2f}%) "
            f"| {len(uniq):2d} unique | >=1000: {len(ge1000):2d} | range=[{min(arr):4d}..{max(arr):4d}]"
        )

    print("\n================================================================================")
    print(" 2. COMPLETE CATALOG (<= 1312) OF LEADING DIGITS '1'..'9' IN CIPHER_1 (509 OCC.)")
    print("================================================================================")
    tot_occ_le = 0
    tot_uniq_le = 0
    for d in ("1", "2", "3", "4", "5", "6", "7", "8", "9"):
        items_all = [(i, x) for i, x in enumerate(CIPHER_1) if str(x).startswith(d)]
        discarded = [(i, x) for i, x in items_all if x > 1312]
        items = [(i, x) for i, x in items_all if x <= 1312]
        uniq = sorted(set(x for _, x in items))
        tot_occ_le += len(items)
        tot_uniq_le += len(uniq)
        by_len: dict[int, list[tuple[int, int]]] = {}
        for i, x in items:
            by_len.setdefault(len(str(x)), []).append((i, x))
        print(
            f"\n  --- Starting with '{d}' (<= 1312): {len(items)} occurrences ({len(uniq)} unique values) "
            f"[discarded > 1312: {len(discarded)}] ---"
        )
        if discarded:
            print(f"    Discarded (> 1312): {discarded}")
        print(f"    Unique values (<= 1312): {uniq}")
        for ln in (1, 2, 3, 4):
            sub = by_len.get(ln, [])
            if sub or ln <= 3:
                print(f"    Length {ln} digit(s) ({len(sub):2d}): {sub}")
    print(f"\n  TOTAL CATALOG <= 1312 ('1'..'9'): {tot_occ_le} occurrences | {tot_uniq_le} unique values (+ 11 discarded > 1312 = 520)")

    print("\n================================================================================")
    print(" 3. AUDIT OF TRUNCATED CEILINGS BY HUNDRED-BLOCK (100..999) ACROSS C1, C2, AND C3")
    print("================================================================================")
    for h in range(1, 10):
        lo, hi = h * 100, h * 100 + 99
        c1_v = [x for x in CIPHER_1 if lo <= x <= hi]
        c2_v = [x for x in CIPHER_2 if lo <= x <= hi]
        c3_v = [x for x in CIPHER_3 if lo <= x <= hi]
        m1 = max(c1_v) if c1_v else None
        m2 = max(c2_v) if c2_v else None
        m3 = max(c3_v) if c3_v else None
        gap1 = (hi - m1) if m1 is not None else 100
        same_12 = " <-- EXACT SAME CEILING C1==C2!" if (m1 is not None and m1 == m2) else ""
        print(
            f"  {lo}..{hi} | C1: n={len(c1_v):2d}, max={str(m1):4s} (gap={gap1:2d}) "
            f"| C2: n={len(c2_v):3d}, max={str(m2):4s} "
            f"| C3: n={len(c3_v):3d}, max={str(m3):4s}{same_12}"
        )


if __name__ == "__main__":
    main()
