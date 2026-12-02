"""
Exhaustive Multi-Perspective Analysis of the Three Contiguous 4-Digit Groups
(and Consecutive Pairs > 1312) in Beale Cipher 1 and Their Group Sums.

Exact objects of study in CIPHER_1 (520 integers):
  - Group 1 (pos 170..171, line 10 p. 21): [2160, 1780]       -> Sum = 3,940
  - Group 2 (pos 389..391, line 22 p. 21): [1164, 1496, 1817] -> Sum = 4,477
      * Strict > 1312 sub-pair (pos 390..391): [1496, 1817]   -> Sum = 3,313
  - Group 3 (pos 453..454, line 26 p. 21): [1300, 1706]       -> Sum = 3,006

Analyzed sum vectors:
  - V_A (3 groups >= 1000)       : [3940, 4477, 3006]  (Total = 11,423)
  - V_B (pairs > 1312 + G3)      : [3940, 3313, 3006]  (Total = 10,259)
  - V_C (2 strict pairs > 1312)  : [3940, 3313]        (Total =  7,253)

Evaluated perspectives:
  1. Number theory, primality (Monte Carlo), internal progressions, and digits.
  2. Direct indexing (letters and words) over all 54 historical corpus documents
     and the complete 1885 pamphlet (6,524 words / 6,479 letters of WARD_DOI).
  3. Super-encipherment / key derived from the sums over CIPHER_1 and the 4 macro-segments
     delimited by the 3 groups themselves, evaluated with EnglishFitness.
  4. Cartography, surveying (linear units and acres), comparison with the 3 Peaks of
     Otter, and exact triple-trilateration test (3 circles over 36 USGS summits).
  5. Treasure accounting from CIPHER_2 (gold/silver weights, 31 shares), astronomy/time,
     and internal chronology (1817).
  6. Forensic audit of human generation and physical symmetry on page 21 of 1885.
"""

import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from _paths import DATA_DIR, setup_paths

setup_paths()

import glob
import itertools
import json
import math
import os
import random
import re
import statistics

from data_beale import CIPHER_1, CIPHER_2, CIPHER_3, DECLARATION_OF_INDEPENDENCE_RAW
from english_fitness import EnglishFitness
from ward_1885_pamphlet import (
    BEALE_LETTER_JAN_4_1822,
    BEALE_LETTER_JAN_5_1822,
    BEALE_LETTER_MAY_9_1822,
    CIPHER_1_LINES_1885,
    MORRISS_STATEMENT_1885,
    WARD_NARRATIVE_1885,
    get_ward_doi_words,
    tokenize_words,
)

G1 = [2160, 1780]
G2_ALL = [1164, 1496, 1817]
G2_GT1312 = [1496, 1817]
G3 = [1300, 1706]

ALL_7 = [2160, 1780, 1164, 1496, 1817, 1300, 1706]
GT1312_5 = [2160, 1780, 1496, 1817, 1706]

SUMS_VA = [3940, 4477, 3006]   # Total 11423
SUMS_VB = [3940, 3313, 3006]   # Total 10259
SUMS_VC = [3940, 3313]         # Total 7253


def is_prime(n: int) -> bool:
    if n < 2:
        return False
    if n % 2 == 0:
        return n == 2
    d = 3
    while d * d <= n:
        if n % d == 0:
            return False
        d += 2
    return True


def factorize(n: int) -> list[int]:
    res = []
    d = 2
    temp = abs(n)
    while d * d <= temp:
        while temp % d == 0:
            res.append(d)
            temp //= d
        d += 1
    if temp > 1:
        res.append(temp)
    return res


def digital_root(n: int) -> int:
    while n >= 10:
        n = sum(int(d) for d in str(n))
    return n


def perspective_1_number_theory():
    print("================================================================================")
    print(" PERSPECTIVE 1: INTERNAL ARITHMETIC, PRIMALITY, AND DIGIT STRUCTURE")
    print("================================================================================")
    entries = [
        ("G1 [2160, 1780]", G1),
        ("G2_all [1164, 1496, 1817]", G2_ALL),
        ("G2_>1312 [1496, 1817]", G2_GT1312),
        ("G3 [1300, 1706]", G3),
    ]
    for label, grp in entries:
        s = sum(grp)
        p_prod = math.prod(grp)
        g_gcd = math.gcd(*grp)
        diffs = [grp[i + 1] - grp[i] for i in range(len(grp) - 1)]
        print(f"  * {label:26s} -> SUM = {s:5d} | factors={factorize(s)} | prime={is_prime(s)}")
        print(f"      GCD={g_gcd:2d} | diffs={diffs} | mean={s/len(grp):.2f} | digit_sum={sum(int(c) for c in str(s))} (root={digital_root(s)})")

    print("\n  * Global and cross sums:")
    combos = [
        ("S1 + S2_all + S3 (V_A)", sum(SUMS_VA)),
        ("S1 + S2_gt + S3  (V_B)", sum(SUMS_VB)),
        ("S1 + S2_gt       (V_C)", sum(SUMS_VC)),
        ("S1 + S3 (3940 + 3006) ", 3940 + 3006),
        ("S2_all + S3 (4477+3006)", 4477 + 3006),
        ("Sum 5 elems > 1312    ", sum(GT1312_5)),
    ]
    for cname, val in combos:
        print(f"      {cname:24s} = {val:5d} | factors={factorize(val)} | prime={is_prime(val)} | mod 31={val%31:2d} | mod 26={val%26:2d}")

    # Monte Carlo control: how rare is it for S2_gt (3313), V_C (7253), V_B (10259), and V_A (11423) to all be prime?
    rng = random.Random(1885)
    hits_4primes = 0
    trials = 100_000
    for _ in range(trials):
        a1, a2 = rng.randint(1000, 2906), rng.randint(1000, 2906)
        b1, b2, b3 = rng.randint(1000, 2906), rng.randint(1000, 2906), rng.randint(1000, 2906)
        c1, c2 = rng.randint(1000, 2906), rng.randint(1000, 2906)
        s1 = a1 + a2
        s2_gt = b2 + b3
        s2_all = b1 + b2 + b3
        s3 = c1 + c2
        if is_prime(s2_gt) and is_prime(s1 + s2_gt) and is_prime(s1 + s2_gt + s3) and is_prime(s1 + s2_all + s3):
            hits_4primes += 1
    print(f"\n  * Monte Carlo control for simultaneous 4-way primality (3313, 7253, 10259, 11423):")
    print(f"      Chance probability in [1000..2906]^7: {hits_4primes}/{trials:,} (p = {hits_4primes/trials:.5f})")

    # Near-arithmetic progression in G2 [1164, 1496, 1817]
    print("\n  * Internal anatomy of triple G2 = [1164, 1496, 1817]:")
    print(f"      1496 - 1164 = +332 | 1817 - 1496 = +321 | Second difference = {321 - 332} (-11)")
    print(f"      1164 + 1817 = 2981 = 2 * 1490.5 (nearly exact double of center 1496, deviation = 5.5)")
    print(f"      4477 = 11^2 * 37 = 121 * 37 (and 1496 = 11 * 136)")


def perspective_2_corpus_indexing():
    print("\n================================================================================")
    print(" PERSPECTIVE 2: INDEXING IN HISTORICAL CORPORA (EXACT WORDS AND LETTERS)")
    print("================================================================================")
    ward_raw = get_ward_doi_words(use_c2_overrides=False)
    ward_c2 = get_ward_doi_words(use_c2_overrides=True)

    # 2A. Exact letters in WARD_DOI (6,479 letters) for the 7 elements and the sums
    letter_map = []
    for wi, w in enumerate(ward_raw, 1):
        for ci, ch in enumerate(w, 1):
            if ch.isalpha():
                letter_map.append((ch.upper(), wi, w))

    print(f"  * As direct LETTER indices in WARD_DOI ({len(letter_map)} A-Z letters):")
    print("    - The 7 individual numbers [2160, 1780, 1164, 1496, 1817, 1300, 1706]:")
    letters_7 = []
    words_7 = []
    for x in ALL_7:
        ch, wi, w = letter_map[x - 1]
        letters_7.append(ch)
        words_7.append(f"#{wi}:{w}")
    print(f"        Letters = '{''.join(letters_7)}' | Landing words = {words_7}")

    for vname, vec in [("Sums V_A [3940, 4477, 3006]", SUMS_VA), ("Sums V_B [3940, 3313, 3006]", SUMS_VB)]:
        lets = [letter_map[x - 1][0] for x in vec]
        wrds = [f"#{letter_map[x-1][1]}:{letter_map[x-1][2]}" for x in vec]
        w_inits = [letter_map[x - 1][2][0].upper() for x in vec]
        print(f"    - {vname:30s}: letters='{''.join(lets)}', word_init='{''.join(w_inits)}', words={wrds}")

    # 2B. As WORD indices in the full 1885 pamphlet and across all corpora >= 4500 words
    corpora = {}
    pamphlet_sections = [
        ("PAMPHLET_1885_PRINTED_ORDER", [WARD_NARRATIVE_1885, MORRISS_STATEMENT_1885, BEALE_LETTER_JAN_4_1822, BEALE_LETTER_JAN_5_1822, " ".join(ward_raw), BEALE_LETTER_MAY_9_1822]),
        ("WARD_MORRISS_LETTERS_ONLY", [WARD_NARRATIVE_1885, MORRISS_STATEMENT_1885, BEALE_LETTER_JAN_4_1822, BEALE_LETTER_JAN_5_1822, BEALE_LETTER_MAY_9_1822]),
    ]
    for cname, parts in pamphlet_sections:
        corpora[cname] = tokenize_words(" ".join(parts))

    for sub in ["historical_texts", "masonic_bcp_texts"]:
        folder = DATA_DIR / "corpora" / sub
        if folder.exists():
            for path in sorted(glob.glob(str(folder / "*.txt"))):
                wlist = tokenize_words(open(path, "r", encoding="utf-8", errors="ignore").read())
                if len(wlist) >= 4500:
                    corpora[os.path.basename(path)] = wlist

    print(f"\n  * Search as direct WORD indices across {len(corpora)} long works (>= 4,500 words):")
    interesting_hits = []
    for cname, wlist in corpora.items():
        w_va = [wlist[x - 1] for x in SUMS_VA]
        w_vb = [wlist[x - 1] for x in SUMS_VB]
        w_7 = [wlist[x - 1] for x in ALL_7]
        init_7 = "".join(w[0].upper() for w in w_7)
        init_va = "".join(w[0].upper() for w in w_va)
        init_vb = "".join(w[0].upper() for w in w_vb)
        if cname in ("PAMPHLET_1885_PRINTED_ORDER", "WARD_MORRISS_LETTERS_ONLY") or any(
            kw in [w.lower() for w in w_va + w_vb]
            for kw in ("gold", "silver", "vault", "cave", "bedford", "buford", "north", "south", "east", "west", "miles", "feet", "chains", "stone", "rock", "oak", "mountain", "creek")
        ):
            print(f"    - {cname:34s} ({len(wlist):6d}w):")
            print(f"        V_A [3940,4477,3006] -> {w_va} (init='{init_va}')")
            print(f"        V_B [3940,3313,3006] -> {w_vb} (init='{init_vb}')")
            print(f"        7 elems              -> {w_7} (init='{init_7}')")


def perspective_3_cipher1_architecture_and_keys():
    print("\n================================================================================")
    print(" PERSPECTIVE 3: PAGE 21 ARCHITECTURE AND KEYS OVER THE 4 MACRO-SEGMENTS")
    print("================================================================================")
    ef = EnglishFitness()
    ward_w = get_ward_doi_words(use_c2_overrides=True)
    nw = len(ward_w)

    # Exact positions in CIPHER_1 and in CIPHER_1_LINES_1885
    idx = 0
    for r, line in enumerate(CIPHER_1_LINES_1885, 1):
        for c, val in enumerate(line):
            if idx in (170, 389, 453):
                print(f"  Group start at pos={idx:3d} -> Line {r:2d}/29, Column {c+1:2d}/{len(line)} (value={val})")
            idx += 1

    # The 3 groups partition CIPHER_1 into 4 macro-zones:
    z0 = CIPHER_1[0:170]     # len 170
    z1 = CIPHER_1[172:389]   # len 217
    z2 = CIPHER_1[392:453]   # len 61
    z3 = CIPHER_1[455:520]   # len 65
    print(f"\n  * Partition of CIPHER_1 by the 3 contiguous groups:")
    print(f"      Zone 0 [0..169]   = {len(z0)} numbers | Group 1 [2160, 1780] (sum 3940)")
    print(f"      Zone 1 [172..388] = {len(z1)} numbers | Group 2 [1164, 1496, 1817] (sum 4477 / 3313)")
    print(f"      Zone 2 [392..452] = {len(z2)} numbers | Group 3 [1300, 1706] (sum 3006)")
    print(f"      Zone 3 [455..519] = {len(z3)} numbers | Sum of zone lengths = {len(z0)+len(z1)+len(z2)+len(z3)} (+ 7 = 520)")

    # Test using sums [3940, 4477, 3006], [3940, 3313, 3006], differences [380, 321, 406],
    # and their digits as arithmetic and Vigenère keys over the zones and C1_509
    c1_509 = [x for x in CIPHER_1 if x <= 1312]
    s_509 = "".join(ward_w[x - 1][0].upper() for x in c1_509)

    key_candidates = {
        "SUMS_VA_3": [3940, 4477, 3006],
        "SUMS_VB_3": [3940, 3313, 3006],
        "DIFFS_3": [380, 321, 406],
        "ALL_7": ALL_7,
        "DIGITS_VA_12": [int(d) for d in "394044773006"],
        "DIGITS_VB_12": [int(d) for d in "394033133006"],
    }

    best_q = -99.0
    best_desc = ""
    best_txt = ""
    for kname, kvec in key_candidates.items():
        L = len(kvec)
        # 1. Numerical addition/subtraction before WARD_DOI
        for sign in (+1, -1):
            dec_num = "".join(ward_w[(x + sign * kvec[i % L] - 1) % nw][0].upper() for i, x in enumerate(c1_509))
            q = ef.quadgram_per_char(dec_num)
            if q > best_q:
                best_q, best_desc, best_txt = q, f"NUM_{sign:+d}_{kname}", dec_num
        # 2. Post-DOI Vigenère / Beaufort
        for sign in (+1, -1):
            dec_vig = "".join(chr(65 + (ord(ch) - 65 + sign * kvec[i % L]) % 26) for i, ch in enumerate(s_509))
            q = ef.quadgram_per_char(dec_vig)
            if q > best_q:
                best_q, best_desc, best_txt = q, f"VIG_{sign:+d}_{kname}", dec_vig

    # Also per-zone shift (Zone 1 shifted by S1, Zone 2 by S2, Zone 3 by S3)
    for vname, svec in [("VA", SUMS_VA), ("VB", SUMS_VB), ("DIFFS", [380, 321, 406])]:
        for sign in (+1, -1):
            parts = ["".join(ward_w[(x - 1) % nw][0].upper() for x in z0 if x <= 1312)]
            for z, sv in zip([z1, z2, z3], svec):
                parts.append("".join(ward_w[(x + sign * sv - 1) % nw][0].upper() for x in z if x <= 1312))
            joined = "".join(parts)
            q = ef.quadgram_per_char(joined)
            if q > best_q:
                best_q, best_desc, best_txt = q, f"ZONE_{sign:+d}_{vname}", joined

    cov4, w4 = ef.dp_word_segmentation(best_txt)
    print(f"\n  * Cryptographic key test derived from sums and the 7 numbers (30 variants):")
    print(f"      Best result: {best_desc} -> q_per_char = {best_q:.4f} (real English ~ -4.30, chance ~ -6.50), cov4 = {cov4:.1f}%")
    print(f"      Sample: {best_txt[:80]}...")


def perspective_4_cartography_peaks_and_trilateration():
    print("\n================================================================================")
    print(" PERSPECTIVE 4: SURVEYING, PEAKS OF OTTER, AND EXACT 3-CIRCLE TRILATERATION")
    print("================================================================================")
    print("  * 4A. Direct comparison with elevations of the 3 Peaks of Otter summits:")
    print("      - Group 1 sum    = 3,940  vs  Flat Top Mountain   = 3,990.4 ft LiDAR (historical ~4,000 ft; Sharp Top = 3,862-3,875 ft)")
    print("      - Group 2 (>1312)= 3,313  vs  Harkening Hill      = 3,358.6 ft LiDAR (historical ~3,372 ft)")
    print("      - Group 3 sum    = 3,006  vs  Little Harkening Hill= 2,952.0 ft LiDAR / Chestnut Mtn = 3,100.9 ft")
    print("      (Deviations from the 3 LiDAR summits: -50.4 ft, -45.6 ft, and +54.0 ft; in exact descending order)")

    print("\n  * 4B. Conversion to historical distance and area units (19th-century Virginia):")
    for label, val in [("S1 (3940)", 3940), ("S2_all (4477)", 4477), ("S2_gt (3313)", 3313), ("S3 (3006)", 3006), ("V_C (7253)", 7253), ("V_B (10259)", 10259), ("V_A (11423)", 11423)]:
        mi_ft = val / 5280.0
        mi_yd = val / 1760.0
        mi_lk = val * 0.66 / 5280.0
        mi_po = val * 16.5 / 5280.0
        acres_sqpo = val / 160.0  # 160 square poles = 1 exact acre
        print(f"      {label:14s}: {mi_ft:5.2f} mi (ft) | {mi_yd:5.2f} mi (yd) | {mi_lk:5.2f} mi (links) | {mi_po:6.2f} mi (poles) | {acres_sqpo:6.2f} acres (sq.poles)")

    # 4C. EXACT 3-CIRCLE TRILATERATION over real USGS summits/gaps
    survey_path = DATA_DIR / "processed/usgs_montvale_survey_data.json"
    if survey_path.exists():
        survey = json.load(open(survey_path, "r", encoding="utf-8"))
        buf_lat, buf_lon = 37.3854, -79.7317
        cos_lat = math.cos(math.radians(buf_lat))

        def to_xy_ft(lat: float, lon: float) -> tuple[float, float]:
            return (lon - buf_lon) * 364_000.0 * cos_lat, (lat - buf_lat) * 364_000.0

        seen = set()
        landmarks = [{"name": "Buford's Tavern", "x": 0.0, "y": 0.0}]
        for p in survey["landforms"]:
            if p.get("ele_ft") is not None and p["fclass"] in ("Summit", "Gap", "Ridge", "Pillar"):
                x, y = to_xy_ft(p["lat"], p["lon"])
                if math.hypot(x, y) <= 9.0 * 5280.0:
                    k = (p["name"], round(p["lat"], 3), round(p["lon"], 3))
                    if k not in seen:
                        seen.add(k)
                        landmarks.append({"name": p["name"], "x": x, "y": y})

        def circle_intersections(x1, y1, r1, x2, y2, r2):
            dx, dy = x2 - x1, y2 - y1
            d = math.hypot(dx, dy)
            if d == 0 or d > r1 + r2 or d < abs(r1 - r2):
                return []
            a = (r1 * r1 - r2 * r2 + d * d) / (2.0 * d)
            h_sq = max(0.0, r1 * r1 - a * a)
            h = math.sqrt(h_sq)
            xm = x1 + a * dx / d
            ym = y1 + a * dy / d
            rx = -dy * (h / d)
            ry = dx * (h / d)
            return [(xm + rx, ym + ry), (xm - rx, ym - ry)]

        def count_exact_trilaterations(radii_3: list[float], unit_ft: float, tol_ft: float = 150.0):
            r1, r2, r3 = [r * unit_ft for r in radii_3]
            hits = []
            n_lm = len(landmarks)
            for i in range(n_lm):
                p1 = landmarks[i]
                for j in range(n_lm):
                    if j == i:
                        continue
                    p2 = landmarks[j]
                    pts = circle_intersections(p1["x"], p1["y"], r1, p2["x"], p2["y"], r2)
                    if not pts:
                        continue
                    for k in range(n_lm):
                        if k == i or k == j:
                            continue
                        p3 = landmarks[k]
                        for ix, iy in pts:
                            err = abs(math.hypot(ix - p3["x"], iy - p3["y"]) - r3)
                            dist_buf_mi = math.hypot(ix, iy) / 5280.0
                            if err <= tol_ft and 3.0 <= dist_buf_mi <= 5.0:
                                hits.append((err, dist_buf_mi, p1["name"], p2["name"], p3["name"], ix, iy))
            hits.sort(key=lambda t: t[0])
            return hits

        print(f"\n  * 4C. Geometric 3-circle trilateration over {len(landmarks)} real USGS landmarks (tol <= 150 ft, 3..5 mi from Buford's):")
        rng = random.Random(2026)
        for vname, rvec in [("V_A [3940, 4477, 3006]", SUMS_VA), ("V_B [3940, 3313, 3006]", SUMS_VB)]:
            for uname, u_ft in [("yards (3 ft)", 3.0), ("poles (16.5 ft)", 16.5)]:
                real_hits = count_exact_trilaterations(rvec, u_ft, tol_ft=150.0)
                # Monte Carlo control (100 random triples on the same scale [2800..4600])
                mc_counts = [
                    len(count_exact_trilaterations([rng.randint(2800, 4600) for _ in range(3)], u_ft, tol_ft=150.0))
                    for _ in range(100)
                ]
                print(
                    f"      {vname} in {uname:14s}: {len(real_hits):3d} triple closures "
                    f"(chance control = {statistics.mean(mc_counts):.1f} closures on average, {sum(1 for c in mc_counts if c > 0)}% of draws)"
                )
                if real_hits:
                    best = real_hits[0]
                    lat_f = buf_lat + best[6] / 364_000.0
                    lon_f = buf_lon + best[5] / (364_000.0 * cos_lat)
                    print(f"        Best closure: err={best[0]:.1f} ft at {best[1]:.2f} mi from ({best[2]}, {best[3]}, {best[4]}) -> ({lat_f:.4f}N, {lon_f:.4f}W)")


def perspective_5_treasure_accounting_and_chronology():
    print("\n================================================================================")
    print(" PERSPECTIVE 5: TREASURE ACCOUNTING (CIPHER_2), DATES, AND SEXAGESIMAL")
    print("================================================================================")
    print("  * Canonical figures from the 1885 narrative:")
    print("      - Gold 1st deposit (1819) = 1,014 lb | Gold 2nd deposit (1821) = 1,907 lb -> Total Gold   = 2,921 lb")
    print("      - Silver 1st deposit      = 3,812 lb | Silver 2nd deposit      = 1,288 lb -> Total Silver = 5,100 lb")
    print("      - Total metal weight      = 8,021 lb | Jewels = 13,000 USD     | Associates + Morriss = 31 shares")
    print("      - Expedition departure year from Virginia (Jan 4, 1822 letter) = 1817")

    print("\n  * Numerical cross-check against sums and the 7 elements:")
    print(f"      - Element 1817 (closing G2 [1164, 1496, 1817]) matches the expedition year '1817' EXACTLY!")
    print(f"      - 2160 = 6 * 360 = 36 * 60 (classic sexagesimal number: 36 deg 00' or 1,296,000 / 600)")
    print(f"      - 3940 - 3812 (1st silver deposit) = +128 | 3006 - 2921 (total gold) = +85")
    print(f"      - Division across the 31 treasure shares:")
    for label, val in [("3940", 3940), ("4477", 4477), ("3313", 3313), ("3006", 3006), ("7253", 7253), ("10259", 10259), ("11423", 11423), ("Sum 7 elems (11423)", 11423)]:
        print(f"          {label:22s}: {val} / 31 = {val/31:7.3f} (rem = {val % 31:2d})")


def perspective_6_forensic_cognitive_anatomy():
    print("\n================================================================================")
    print(" PERSPECTIVE 6: FORENSIC AND COGNITIVE AUDIT OF THE 3 CONTIGUOUS GROUPS")
    print("================================================================================")
    print("  1. Decimal rounding signature (trailing '0'):")
    zeros_7 = sum(1 for x in ALL_7 if x % 10 == 0)
    zeros_19 = sum(1 for x in CIPHER_1 if x >= 1000 and x % 10 == 0)
    zeros_lt = sum(1 for x in CIPHER_1 if x < 1000 and x % 10 == 0)
    print(f"      - Among the 7 adjacent numbers : {zeros_7}/7 ({100*zeros_7/7:.1f}%) end in '0' (2160, 1780, 1300; and 1300 ends in '00')")
    print(f"      - Among the 19 numbers >= 1000 : {zeros_19}/19 ({100*zeros_19/19:.1f}%) end in '0' (expected by chance = 10.0%)")
    print(f"      - Among the 501 numbers < 1000 : {zeros_lt}/501 ({100*zeros_lt/501:.1f}%) end in '0'")

    print("\n  2. Symmetry and bursts in the writing flow:")
    print("      - Group 1: ... 219, 812, [2160, 1780], 99, 35 ...  (emerges right after 812, at the closing parenthesis boundary)")
    print("      - Group 2: ... 71, 218, [1164, 1496, 1817], 51 ... (ascending staircase of ~+326 per step: +332 and +321, ending at year 1817)")
    print("      - Group 3: ... 72, 84, [1300, 1706], 814, 221 ...  (closes immediately at 814, 2 words shy of the final parenthesis '816')")
    print("      -> Moreover, before and after triple G2 [1164, 1496, 1817] there are exactly 50 and 50 numbers (< 1000) up to")
    print("         the neighboring markers 1000 (pos 338) and 1431 (pos 442): [1000] --(50 nums)--> [1164,1496,1817] --(50 nums)--> [1431]!")


if __name__ == "__main__":
    perspective_1_number_theory()
    perspective_2_corpus_indexing()
    perspective_3_cipher1_architecture_and_keys()
    perspective_4_cartography_peaks_and_trilateration()
    perspective_5_treasure_accounting_and_chronology()
    perspective_6_forensic_cognitive_anatomy()
