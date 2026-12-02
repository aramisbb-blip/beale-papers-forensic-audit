"""
Geodetic, Topographic, and Forensic Evaluation of 4-Digit Numbers (>= 1000)
as Physical Terrain Landmarks vs. Steganographic Padding / Distances.

Tests five hypothesis families against real USGS datasets (3DEP 1m LiDAR,
GNIS Landforms, historic Buford's Gap / Virginia & Tennessee RR rail alignment,
and Montvale DEM grid, Bedford County, VA) with strict Monte Carlo controls:

  1. Linear stationing (Railroad Stationing XX+YY in 100-ft stations and Gunter's
     chains CC+LL of 66 ft): origin-free correlation between |M_{k+1} - M_k| and
     intermediate block metrics (< 1000), plus actual projection onto the Buford's
     Gap railroad track (Montvale).
  2. Elevation bench marks (Summits and Gaps in feet [1000..2906]):
     comparison against real USGS LiDAR landforms around Buford's Tavern and physical
     maximum-slope test (|Delta_Z| / Horizontal_distance) against real terrain relief.
  3. Witness-point triangulation ('Virginia Pointers' / Resection) across the 3
     contiguous groups with no intervening block: [2160, 1780], [1164, 1496, 1817],
     and [1300, 1706].
  4. 'Pure Chaff / Noise' hypothesis (< 1000 discarded 100%): analysis of the bare
     vector of 19 markers (>= 1000) and 11 markers (> 1312) as local (X, Y) coordinates
     or vector differences from Buford's Tavern.
  5. Forensic Test of Contextual Independence (100,000 permutations): were the 19
     markers >= 1000 planted prior to the padding (< 1000), or do they sprout attached
     to the typographic boundary of 'governments (816)' on page 19 of the 1885 print?
"""

import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from _paths import DATA_DIR, setup_paths

setup_paths()

import json
import math
import random
import statistics
from collections import Counter

from data_beale import CIPHER_1, CIPHER_2, CIPHER_3
from english_fitness import EnglishFitness
from ward_1885_pamphlet import CIPHER_1_LINES_1885, get_ward_doi_words

BUFORD_LAT = 37.3854
BUFORD_LON = -79.7317
BUFORD_ELE_FT = 975.46
FEET_PER_DEG_LAT = 364_000.0
SURVEY_JSON = DATA_DIR / "processed/usgs_montvale_survey_data.json"


def haversine_miles(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    r_earth = 3958.8
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return r_earth * 2.0 * math.asin(math.sqrt(a))


def haversine_feet(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    return haversine_miles(lat1, lon1, lat2, lon2) * 5280.0


def pearson_r(xs: list[float], ys: list[float]) -> float:
    if len(xs) < 3 or len(xs) != len(ys):
        return 0.0
    mx, my = statistics.mean(xs), statistics.mean(ys)
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    denx = math.sqrt(sum((x - mx) ** 2 for x in xs))
    deny = math.sqrt(sum((y - my) ** 2 for y in ys))
    if denx == 0 or deny == 0:
        return 0.0
    return num / (denx * deny)


def spearman_rho(xs: list[float], ys: list[float]) -> float:
    def rank_data(arr: list[float]) -> list[float]:
        indexed = sorted(enumerate(arr), key=lambda t: t[1])
        ranks = [0.0] * len(arr)
        i = 0
        while i < len(indexed):
            j = i
            while j + 1 < len(indexed) and indexed[j + 1][1] == indexed[i][1]:
                j += 1
            avg_rank = (i + j) / 2.0 + 1.0
            for k in range(i, j + 1):
                ranks[indexed[k][0]] = avg_rank
            i = j + 1
        return ranks

    return pearson_r(rank_data(xs), rank_data(ys))


def extract_markers_and_blocks(seq: list[int], threshold: int):
    """Extract [(pos, marker)] and the intermediate blocks between consecutive markers."""
    markers = [(i, x) for i, x in enumerate(seq) if x >= threshold]
    between_blocks = []
    for k in range(len(markers) - 1):
        i1 = markers[k][0]
        i2 = markers[k + 1][0]
        between_blocks.append(seq[i1 + 1 : i2])
    pre_block = seq[: markers[0][0]] if markers else []
    post_block = seq[markers[-1][0] + 1 :] if markers else []
    return markers, pre_block, between_blocks, post_block


def section_0_inventory():
    print("================================================================================")
    print(" 0. COMPARATIVE INVENTORY OF 4-DIGIT NUMBERS (>= 1000) ACROSS ALL 3 CIPHERS")
    print("================================================================================")
    for name, c in [("CIPHER_1 (Location)", CIPHER_1), ("CIPHER_2 (Contents)", CIPHER_2), ("CIPHER_3 (Names)", CIPHER_3)]:
        ge1000 = [x for x in c if x >= 1000]
        print(f"  {name:24s} | total={len(c):3d} | >=1000: {len(ge1000):2d} ({100*len(ge1000)/len(c):4.1f}%) | max={max(c):4d} | values={ge1000}")

    markers, pre, between, post = extract_markers_and_blocks(CIPHER_1, 1000)
    print(f"\n  Structure of the 19 markers >= 1000 in CIPHER_1:")
    print(f"    Initial preamble: len={len(pre)} ({pre})")
    for k, ((pos1, m1), blk, (pos2, m2)) in enumerate(zip(markers[:-1], between, markers[1:]), 1):
        s_blk = sum(blk)
        mu_blk = s_blk / len(blk) if blk else 0.0
        print(
            f"    Segment {k:2d}: [{m1:4d} @ {pos1:3d}] --(len={len(blk):3d}, sum={s_blk:5d}, mean={mu_blk:5.1f})--> "
            f"[{m2:4d} @ {pos2:3d}] | |Delta_M| = {abs(m2 - m1):4d}"
        )
    print(f"    Final closing   : len={len(post)} (sum={sum(post)})")


def section_1_stationing_and_railroad(survey: dict):
    print("\n================================================================================")
    print(" 1. LINEAR STATIONING ('STATIONING' XX+YY / CHAINS CC+LL) & RAILROAD TEST")
    print("================================================================================")
    print("  Hypothesis: The 4-digit numbers are physical stations numbered along a")
    print("  corridor (e.g., Station 17+01 = 1,701 ft or 17.01 chains) and the intermediate")
    print("  blocks (< 1000) encode the distance between consecutive stations.")
    print("  Physical law: if both measure the same segment, |M_{k+1} - M_k| must correlate with the block.\n")

    rng = random.Random(1885)
    for label, thr in [(">= 1000 (19 landmarks, 18 segments)", 1000), ("> 1312 (11 landmarks, 10 segments)", 1313), ("> 1320 (10 landmarks, 9 segments)", 1321)]:
        markers, _, between, _ = extract_markers_and_blocks(CIPHER_1, thr)
        deltas = [float(abs(markers[k + 1][1] - markers[k][1])) for k in range(len(between))]
        metrics = {
            "len(block)": [float(len(b)) for b in between],
            "sum(block)": [float(sum(b)) for b in between],
            "mean(block)": [float(sum(b) / len(b)) if b else 0.0 for b in between],
            "max(block)": [float(max(b)) if b else 0.0 for b in between],
        }
        print(f"  * Threshold {label}:")
        for mname, vals in metrics.items():
            r_val = pearson_r(deltas, vals)
            rho_val = spearman_rho(deltas, vals)
            # Monte Carlo permutation over deltas
            ge_count = 0
            shuf = list(deltas)
            for _ in range(5000):
                rng.shuffle(shuf)
                if abs(pearson_r(shuf, vals)) >= abs(r_val):
                    ge_count += 1
            p_perm = ge_count / 5000.0
            print(f"      vs {mname:13s}: Pearson r = {r_val:+6.3f} | Spearman rho = {rho_val:+6.3f} | p_perm = {p_perm:.3f}")

        # Also filtering segments with len > 0
        nz_idx = [i for i, b in enumerate(between) if len(b) > 0]
        d_nz = [deltas[i] for i in nz_idx]
        l_nz = [float(len(between[i])) for i in nz_idx]
        print(f"      [Only segments len > 0, n={len(nz_idx)}]: Pearson r(|Delta_M|, len) = {pearson_r(d_nz, l_nz):+6.3f}")

    # Real geometry along the historic Buford's Gap rail alignment (Virginia & Tennessee RR)
    rail_pts = [pt for path in survey["rail_paths"] for pt in path]
    closest_rail = min(
        rail_pts,
        key=lambda p: haversine_feet(BUFORD_LAT, BUFORD_LON, p[1], p[0]),
    )
    d_rail_ft = haversine_feet(BUFORD_LAT, BUFORD_LON, closest_rail[1], closest_rail[0])
    print(f"\n  * Real geometry of the historic rail line (Virginia & Tennessee RR / Norfolk Southern):")
    print(f"    Closest rail point to Buford's Tavern: ({closest_rail[1]:.5f}N, {closest_rail[0]:.5f}W) at {d_rail_ft:.0f} ft ({d_rail_ft/5280:.3f} mi)")
    print("    Reach from Buford's Depot of the maximum (2906) and minimum (1000) markers by unit:")
    for uname, u_ft in [
        ("Railroad stationing (XX+YY feet, 1 u = 1 ft)", 1.0),
        ("Gunter's chains.links (CC.LL, 1 u = 0.66 ft)", 0.66),
        ("Yards (1 u = 3.0 ft)", 3.0),
        ("Poles / Rods / Perches (1 u = 16.5 ft)", 16.5),
        ("Whole Gunter's chains (1 u = 66.0 ft)", 66.0),
    ]:
        d_min = 1000 * u_ft / 5280.0
        d_max = 2906 * u_ft / 5280.0
        print(f"      - {uname:48s}: [1000..2906] = {d_min:6.2f} to {d_max:6.2f} miles")


def section_2_elevation_benchmarks_and_slope(survey: dict):
    print("\n================================================================================")
    print(" 2. ELEVATION BENCH MARKS (FEET) AND REAL PHYSICAL SLOPE TEST")
    print("================================================================================")
    landforms = [
        p for p in survey["landforms"]
        if p.get("ele_ft") is not None
        and haversine_miles(BUFORD_LAT, BUFORD_LON, p["lat"], p["lon"]) <= 8.0
    ]
    seen_keys = set()
    summits_gaps = []
    for p in landforms:
        if p["fclass"] in ("Summit", "Gap", "Ridge", "Cliff", "Pillar"):
            k = (p["name"], round(p["lat"], 4), round(p["lon"], 4))
            if k not in seen_keys:
                seen_keys.add(k)
                summits_gaps.append(p)
    print(f"  Official USGS landforms with 1m LiDAR elevation within <= 8.0 miles of Buford's Tavern: {len(summits_gaps)}")
    for p in sorted(summits_gaps, key=lambda x: haversine_miles(BUFORD_LAT, BUFORD_LON, x["lat"], x["lon"]))[:14]:
        d_mi = haversine_miles(BUFORD_LAT, BUFORD_LON, p["lat"], p["lon"])
        print(f"    - {p['fclass']:7s} | {p['name']:26s} | dist={d_mi:4.2f} mi | LiDAR elev = {p['ele_ft']:7.1f} ft")

    # Do the 16 unique values >= 1000 in C1 match landform elevations better than chance?
    unique_c1 = sorted(set(x for x in CIPHER_1 if x >= 1000))
    real_eles = [p["ele_ft"] for p in summits_gaps]

    def count_ele_matches(vals: list[int], tol_ft: float = 15.0) -> int:
        return sum(1 for v in vals if any(abs(v - e) <= tol_ft for e in real_eles))

    c1_matches = count_ele_matches(unique_c1, tol_ft=15.0)
    rng = random.Random(2026)
    mc_matches = [
        count_ele_matches([rng.randint(1000, 2906) for _ in range(len(unique_c1))], tol_ft=15.0)
        for _ in range(5000)
    ]
    p_ele = sum(1 for m in mc_matches if m >= c1_matches) / len(mc_matches)
    print(f"\n  * Match of the {len(unique_c1)} unique values >=1000 with real USGS elevations (+-15 ft):")
    print(f"    Actual C1 hits = {c1_matches}/{len(unique_c1)} | Uniform random mean [1000..2906] = {statistics.mean(mc_matches):.2f} | p = {p_ele:.3f}")
    for v in unique_c1:
        near = [f"{p['name']} ({p['ele_ft']:.0f} ft, {haversine_miles(BUFORD_LAT, BUFORD_LON, p['lat'], p['lon']):.1f} mi)" for p in summits_gaps if abs(v - p["ele_ft"]) <= 15.0]
        if near:
            print(f"      Value {v} ft ~ {', '.join(near)}")

    # Actual maximum terrain slope in the 625-point DEM grid around Montvale
    grid = survey["dem_grid"]
    max_dem_grade = 0.0
    p99_grades = []
    for i in range(len(grid)):
        for j in range(i + 1, len(grid)):
            d_ft = haversine_feet(grid[i]["lat"], grid[i]["lon"], grid[j]["lat"], grid[j]["lon"])
            if 1000.0 <= d_ft <= 3500.0:
                grade = 100.0 * abs(grid[i]["ele_ft"] - grid[j]["ele_ft"]) / d_ft
                p99_grades.append(grade)
                if grade > max_dem_grade:
                    max_dem_grade = grade
    p99_grades.sort()
    p99_val = p99_grades[int(0.99 * len(p99_grades))] if p99_grades else 0.0
    print(f"\n  * Physical slope test ('Slope / Cliff Test') in the real Montvale mountains:")
    print(f"    Real maximum slope in DEM grid (625 points): max={max_dem_grade:.1f}%, 99th percentile={p99_val:.1f}%")

    markers, _, between, _ = extract_markers_and_blocks(CIPHER_1, 1000)
    print("    If M_k is elevation in feet and len(block) is the walked distance toward M_{k+1}:")
    print(f"      - There are 3 jumps with len(block) = 0 yet elevation drops of 380 ft (2160->1780), 332+321 ft (1164->1496->1817), and 406 ft (1300->1706) -> INFINITE slope!")
    for unit_name, u_ft in [("poles/rods (16.5 ft)", 16.5), ("Gunter's chains (66 ft)", 66.0)]:
        impossible = []
        for k, blk in enumerate(between):
            if len(blk) == 0:
                continue
            dz = abs(markers[k + 1][1] - markers[k][1])
            dh = len(blk) * u_ft
            grade = 100.0 * dz / dh
            if grade > 50.0:
                impossible.append((markers[k][1], markers[k + 1][1], len(blk), dz, round(grade, 1)))
        print(f"      - In {unit_name:24s}: {len(impossible)}/15 non-empty segments require slopes > 50% (cliffs):")
        for m1, m2, lb, dz, gr in impossible[:5]:
            print(f"          {m1} ft -> {m2} ft in {lb} u ({lb*u_ft:.0f} horiz ft): elev_diff={dz} ft => slope = {gr}%!")


def section_3_pointers_triangulation(survey: dict):
    print("\n================================================================================")
    print(" 3. TRIANGULATION TEST ('VIRGINIA POINTERS') IN CONTIGUOUS PAIRS AND TRIOS")
    print("================================================================================")
    print("  Three contiguous groups of 4-digit numbers appear in CIPHER_1 (intermediate distance = 0):")
    print("    Group A (pos 170..171): [2160, 1780]       | neighboring blocks: left=16, right=75")
    print("    Group B (pos 389..391): [1164, 1496, 1817] | neighboring blocks: left=50, right=50")
    print("    Group C (pos 453..454): [1300, 1706]       | neighboring blocks: left=10, right=8\n")

    # Evaluate across the 625-cell DEM grid around Buford's Tavern:
    # how many "vault" cells 3.5..4.5 miles from Buford's have, within radius R miles,
    # cells or peaks matching the elevations of a trio like [1164, 1496, 1817]?
    grid = survey["dem_grid"]
    vault_candidates = [
        g for g in grid
        if 3.5 <= haversine_miles(BUFORD_LAT, BUFORD_LON, g["lat"], g["lon"]) <= 4.5
    ]

    def can_triangulate_trio(trio_eles: tuple[int, int, int], max_radius_mi: float = 1.5, tol_ft: float = 20.0) -> int:
        hits = 0
        for vc in vault_candidates:
            neighbors = [
                g["ele_ft"] for g in grid
                if haversine_miles(vc["lat"], vc["lon"], g["lat"], g["lon"]) <= max_radius_mi
            ]
            if all(any(abs(target - ne) <= tol_ft for ne in neighbors) for target in trio_eles):
                hits += 1
        return hits

    real_trio_hits = can_triangulate_trio((1164, 1496, 1817))
    rng = random.Random(1822)
    rand_trio_hits = [
        can_triangulate_trio((rng.randint(1000, 2500), rng.randint(1000, 2500), rng.randint(1000, 2500)))
        for _ in range(500)
    ]
    print(f"  * Anti-pareidolia control for elevation triangulation (3.5..4.5 mi ring from Buford's, 1.5 mi radius):")
    print(f"    - Candidate cells viewing elevations [1164, 1496, 1817] (+-20 ft): {real_trio_hits}/{len(vault_candidates)}")
    print(f"    - Mean across 500 TOTALLY RANDOM trios in [1000..2500] ft : {statistics.mean(rand_trio_hits):.1f}/{len(vault_candidates)} ({100*sum(1 for x in rand_trio_hits if x > 0)/500:.1f}% chance success)")
    print("    -> In continuous mountain relief (975 to 2,600+ ft), almost ANY trio of elevations in [1000..2000] exists")
    print("       on neighboring slopes by the Intermediate Value Theorem (topographic continuity).")


def section_4_pure_noise_chaff_hypothesis():
    print("\n================================================================================")
    print(" 4. '< 1000 IS PURE NOISE' HYPOTHESIS: EXCLUSIVE ANALYSIS OF THE 19 MARKERS (>=1000)")
    print("================================================================================")
    ef = EnglishFitness()
    ward_w = get_ward_doi_words(use_c2_overrides=True)
    ge19 = [x for x in CIPHER_1 if x >= 1000]
    gt11 = [x for x in CIPHER_1 if x > 1312]

    # 4A. If the 19 values (or first 18 in 9 pairs, or 10 >1320 in 5 pairs) were (dX, dY) coordinates from Buford's
    gt10 = [x for x in CIPHER_1 if x > 1320]
    print(f"  * Ten strict values > 1320 (5 exact pairs): {[(gt10[2*k], gt10[2*k+1]) for k in range(5)]}")
    for uname, u_ft in [("feet (1 ft)", 1.0), ("links (0.66 ft)", 0.66), ("poles (16.5 ft)", 16.5)]:
        print(f"     Radial distances sqrt(X^2 + Y^2) from origin in {uname}:")
        rads = [math.hypot(gt10[2 * k] * u_ft, gt10[2 * k + 1] * u_ft) / 5280.0 for k in range(5)]
        print(f"       {[round(r, 3) for r in rads]} miles")

    # 4B. Do the 19 numbers (or their differences, digit sums, mod 26, mod 1312) conceal a short message?
    candidates = {
        "MOD_1312_INIT": "".join(ward_w[(x - 1) % len(ward_w)][0].upper() for x in ge19),
        "LAST_3_DIGITS_DOI": "".join(ward_w[(x % 1000) - 1][0].upper() if (x % 1000) >= 1 else "Z" for x in ge19),
        "DIGIT_SUM_A1Z26": "".join(chr(ord("A") + (sum(int(d) for d in str(x)) - 1) % 26) for x in ge19),
        "MOD_26_A1Z26": "".join(chr(ord("A") + (x - 1) % 26) for x in ge19),
        "DIFFS_MOD26": "".join(chr(ord("A") + abs(ge19[i + 1] - ge19[i]) % 26) for i in range(len(ge19) - 1)),
    }
    print("\n  * Direct decodings on the isolated 19-number vector (>= 1000):")
    for cname, s in candidates.items():
        q = ef.quadgram_per_char(s)
        cov4, words4 = ef.dp_word_segmentation(s)
        print(f"    - {cname:20s}: '{s}' (q={q:.3f}, cov4={cov4:.1f}%, words={words4})")


def section_5_forensic_clustering_816():
    print("\n================================================================================")
    print(" 5. DECISIVE FORENSIC TEST: PRE-PLACED LANDMARK SKELETON OR BURSTS AFTER '(816)'?")
    print("================================================================================")
    print("  Physical reminder from the 1885 pamphlet (p. 19):")
    print("    Printed parenthetical numbers stop precisely at 'governments ; (816)'.")
    print("    If Beale had first placed 19 physical landmarks (>=1000) in 1822 and padded")
    print("    the gaps with 'chaff/noise' (<1000), the numbers <1000 adjacent to those landmarks")
    print("    would have NO reason whatsoever to cluster in the 1885 blind zone 812..999.\n")

    n = len(CIPHER_1)
    idx_ge1000 = [i for i, x in enumerate(CIPHER_1) if x >= 1000]
    # Numbers < 1000 in the boundary/blind zone >= 812 (end of parentheses 812..816 and unnumbered 817..999)
    high_lt1000_set = set(i for i, x in enumerate(CIPHER_1) if 812 <= x < 1000)

    # Count how many of the 19 numbers >= 1000 have at least one number from [812..999] within <= 2 positions
    def count_adjacent_to_812_zone(seq: list[int], window: int = 2) -> int:
        ge_pos = [i for i, x in enumerate(seq) if x >= 1000]
        hi_pos = set(i for i, x in enumerate(seq) if 812 <= x < 1000)
        hits = 0
        for p in ge_pos:
            if any((p + d) in hi_pos for d in range(-window, window + 1) if d != 0):
                hits += 1
        return hits

    obs_hits_w1 = count_adjacent_to_812_zone(CIPHER_1, window=1)
    obs_hits_w2 = count_adjacent_to_812_zone(CIPHER_1, window=2)

    print(f"  * Direct inspection of immediate context (+-2 positions) around the 19 values >= 1000:")
    for i in idx_ge1000:
        lo = max(0, i - 2)
        hi = min(n, i + 3)
        ctx = [f"[{CIPHER_1[k]}]" if k == i else (f"*{CIPHER_1[k]}*" if 812 <= CIPHER_1[k] < 1000 else str(CIPHER_1[k])) for k in range(lo, hi)]
        print(f"      pos {i:3d} ({CIPHER_1[i]:4d}): {'  '.join(ctx)}")

    # Permutation test keeping the positions of the 19 >=1000 landmarks FIXED and freely
    # permuting the 501 "noise" numbers (<1000) across the remaining 501 slots (100,000 trials)
    lt1000_vals = [x for x in CIPHER_1 if x < 1000]
    lt1000_positions = [i for i, x in enumerate(CIPHER_1) if x < 1000]
    ge1000_set = set(idx_ge1000)

    rng = random.Random(1885)
    trials = 100_000
    ge_w1 = 0
    ge_w2 = 0
    sum_w1 = 0
    sum_w2 = 0

    # Precompute for each slot j (0..500) which >=1000 landmarks lie within distance <=1 or <=2
    slot_touches_w1 = []
    slot_touches_w2 = []
    for pos in lt1000_positions:
        t1 = [m_idx for m_idx, p in enumerate(idx_ge1000) if abs(p - pos) == 1]
        t2 = [m_idx for m_idx, p in enumerate(idx_ge1000) if 1 <= abs(p - pos) <= 2]
        slot_touches_w1.append(t1)
        slot_touches_w2.append(t2)

    is_hi_flags = [1 if 812 <= x < 1000 else 0 for x in lt1000_vals]
    n_hi = sum(is_hi_flags)

    for _ in range(trials):
        # Randomly choose n_hi positions among the 501 slots < 1000
        chosen = rng.sample(range(len(lt1000_positions)), n_hi)
        hit_m1 = set()
        hit_m2 = set()
        for idx_slot in chosen:
            for m_i in slot_touches_w1[idx_slot]:
                hit_m1.add(m_i)
            for m_i in slot_touches_w2[idx_slot]:
                hit_m2.add(m_i)
        c1 = len(hit_m1)
        c2 = len(hit_m2)
        sum_w1 += c1
        sum_w2 += c2
        if c1 >= obs_hits_w1:
            ge_w1 += 1
        if c2 >= obs_hits_w2:
            ge_w2 += 1

    mean_w1 = sum_w1 / trials
    mean_w2 = sum_w2 / trials
    p_w1 = ge_w1 / trials
    p_w2 = ge_w2 / trials

    print(f"\n  * Exact Permutation Test Result ({trials:,} simulations with the {n_hi} values in [812..999]):")
    print(f"    - Immediate neighborhood (+-1 position, against [812..999] padding only):")
    print(f"        Observed in CIPHER_1 = {obs_hits_w1}/19 landmarks adjacent to [812..999]")
    print(f"        Expected if <1000 padding were independent = {mean_w1:.2f}/19 | p = {p_w1:.6f} ({ge_w1}/{trials:,})")
    print(f"    - Short neighborhood (+-2 positions, against [812..999] padding only):")
    print(f"        Observed in CIPHER_1 = {obs_hits_w2}/19 landmarks flanked by [812..999]")
    print(f"        Expected if <1000 padding were independent = {mean_w2:.2f}/19 | p = {p_w2:.6f} ({ge_w2}/{trials:,})")

    # Overall clustering into high-value bursts (>= 812, including both 812..999 and other >= 1000)
    def count_burst_neighbors_ge812(seq: list[int]) -> int:
        ge1000_i = [i for i, x in enumerate(seq) if x >= 1000]
        ge812_s = set(i for i, x in enumerate(seq) if x >= 812)
        return sum(1 for i in ge1000_i if (i - 1) in ge812_s or (i + 1) in ge812_s)

    obs_burst = count_burst_neighbors_ge812(CIPHER_1)
    shuf_seq = list(CIPHER_1)
    ge_burst = 0
    sum_burst = 0
    for _ in range(trials):
        rng.shuffle(shuf_seq)
        cb = count_burst_neighbors_ge812(shuf_seq)
        sum_burst += cb
        if cb >= obs_burst:
            ge_burst += 1
    print(f"\n  * High-number burst clustering (immediate neighbor +-1 with value >= 812):")
    print(f"    - Observed in CIPHER_1 = {obs_burst}/19 ({100*obs_burst/19:.1f}%) form contiguous bursts >= 812")
    print(f"    - Expected under independent placement = {sum_burst/trials:.2f}/19 | p = {ge_burst/trials:.6f} ({ge_burst}/{trials:,})")


if __name__ == "__main__":
    with open(SURVEY_JSON, "r", encoding="utf-8") as fh:
        survey_data = json.load(fh)
    section_0_inventory()
    section_1_stationing_and_railroad(survey_data)
    section_2_elevation_benchmarks_and_slope(survey_data)
    section_3_pointers_triangulation(survey_data)
    section_4_pure_noise_chaff_hypothesis()
    section_5_forensic_clustering_816()
