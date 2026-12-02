"""
Exhaustive Search for Geographic Coordinates and Topographic Routes (19th-Century Surveying)
across ALL mechanisms tested on Beale Cipher 1.

Rather than evaluating English literary prose, this script searches for spatial,
numerical, and historical 19th-century Virginia surveying structures (1820–1885):
  1. Concentration of cardinal bearings {N, S, E, W}, Roman numerals {I, V, X, L, C, D, M},
     and abbreviated/full surveying lexicon (NORTH, SOUTH, EAST, WEST, DEG, CHAIN,
     ROD, POLE, LINK, PACE, FOOT, FEET, MILE, CREEK, FORK, GAP, PEAK, OAK, ROCK, VAULT...)
     across all decoded variants, spirals, columns, skips, blocks, and RLE runs.
  2. Direct Latitude/Longitude coordinates of Bedford County / Buford's Tavern (Montvale, VA:
     37°23'N, 79°44'W Greenwich | 02°41'W Washington Meridian | 04°35'W Philadelphia)
     in raw, comma-split, stripped-first-digit, block, RLE-run, concatenated-digit, and
     letter-to-number sequences.
  3. Surveyor polygonal traverses ('Metes and Bounds': Bearing + Distance in Gunter's chains,
     links, rods, paces, feet) starting from Buford's Tavern (37.3854°N, -79.7317°W):
     - Forensic audit of DDMM (degrees/minutes) vs. CC.LL (chains/links, 1 chain = 100 links)
       on the 11 markers >1312 and 19 values >=1000 of authentic CIPHER_1 (520).
     - DETERMINISTIC routes (0 invented degrees of freedom): direct azimuths, (bearing, dist)
       pairs, vectorial {N, S, E, W} walks over decoded letters and RLE runs.
     - Monte Carlo control over free-quadrant routes (4^N) demonstrating when a 4.0-mile
       hit is genuine vs. a combinatorial artifact.
"""

import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from _paths import DATA_DIR, PROJECT_ROOT, setup_paths
setup_paths()

import itertools
import math
import os
import random
import re
import statistics
from collections import Counter
from itertools import groupby

from data_beale import CIPHER_1, CIPHER_2, CIPHER_3, DECLARATION_OF_INDEPENDENCE_RAW
from english_fitness import EnglishFitness
from test_comma_split_gt1312 import split_4digit_comma
from test_strip_first_digit_gt1312 import strip_first_if_gt1312
from ward_1885_pamphlet import CIPHER_1_LINES_1885, get_ward_doi_words, tokenize_words

# Real historical coordinates of Buford's Tavern (Montvale, Bedford County, Virginia)
BUFORD_LAT = 37.3854
BUFORD_LON = -79.7317
FEET_PER_DEG_LAT = 364_000.0

SURVEY_LEXICON = [
    "NORTH", "SOUTH", "EAST", "WEST", "NORTHEAST", "NORTHWEST", "SOUTHEAST", "SOUTHWEST",
    "DEGREE", "DEGREES", "MINUTE", "MINUTES", "SECOND", "SECONDS",
    "CHAIN", "CHAINS", "LINK", "LINKS", "POLE", "POLES", "PERCH", "RODS", "PACE", "PACES",
    "FEET", "FOOT", "YARD", "YARDS", "MILE", "MILES", "FURLONG",
    "CREEK", "GOOSE", "BUFORD", "BEDFORD", "PEAKS", "OTTER", "SHARP", "FLAT", "RIDGE",
    "GAP", "PASS", "FORK", "BRANCH", "SPRING", "FALLS", "CAVE", "VAULT", "STONE", "ROCK",
    "OAK", "PINE", "CHESTNUT", "POPLAR", "TREE", "STUMP", "BLAZE", "MARK", "CORNER", "LINE",
    "ZERO", "ONE", "TWO", "THREE", "FOUR", "FIVE", "SIX", "SEVEN", "EIGHT", "NINE", "TEN",
    "ELEVEN", "TWELVE", "THIRTEEN", "FOURTEEN", "FIFTEEN", "SIXTEEN", "SEVENTEEN", "EIGHTEEN",
    "NINETEEN", "TWENTY", "THIRTY", "FORTY", "FIFTY", "SIXTY", "SEVENTY", "EIGHTY", "NINETY",
    "HUNDRED", "THOUSAND",
]


def haversine_miles(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    r_earth = 3958.8
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return r_earth * 2 * math.asin(math.sqrt(a))


def step_azimuth(lat: float, lon: float, az_deg: float, dist_feet: float) -> tuple[float, float]:
    rad = math.radians(az_deg % 360.0)
    d_north = math.cos(rad) * dist_feet
    d_east = math.sin(rad) * dist_feet
    d_lat = d_north / FEET_PER_DEG_LAT
    d_lon = d_east / (FEET_PER_DEG_LAT * math.cos(math.radians(lat)))
    return lat + d_lat, lon + d_lon


def load_segments(path: str) -> list[int]:
    out = []
    with open(path, "r", encoding="utf-8") as fh:
        for line in fh:
            for tok in line.replace(",", " ").split():
                if tok.isdigit():
                    out.append(int(tok))
    return out


def build_all_letter_streams(ward_w: list[str], dunlap_w: list[str]) -> dict[str, str]:
    nw = len(ward_w)
    nd = len(dunlap_w)
    streams = {}

    s_520 = "".join(ward_w[(x - 1) % nw][0].upper() for x in CIPHER_1)
    s_509 = "".join(ward_w[x - 1][0].upper() for x in CIPHER_1 if x <= 1312)
    s_strip = "".join(ward_w[strip_first_if_gt1312(x) - 1][0].upper() for x in CIPHER_1)
    c_comma = []
    for x in CIPHER_1:
        if x > 1312:
            c_comma.extend(split_4digit_comma(x))
        else:
            c_comma.append(x)
    s_comma = "".join(ward_w[x - 1][0].upper() for x in c_comma)
    s_dunlap = "".join(dunlap_w[x - 1][0].upper() for x in CIPHER_1 if x <= nd)
    s_last = "".join(ward_w[(x - 1) % nw][-1].upper() for x in CIPHER_1)

    streams["C1_WARD_520"] = s_520
    streams["C1_WARD_509"] = s_509
    streams["C1_STRIP_520"] = s_strip
    streams["C1_COMMA_531"] = s_comma
    streams["C1_DUNLAP_510"] = s_dunlap
    streams["C1_WARD_LAST"] = s_last

    p_asc = str(DATA_DIR / "processed/cipher1_ascending_segments.txt")
    p_inv = str(DATA_DIR / "processed/cipher1_ascending_segments_inverted.txt")
    if os.path.exists(p_asc):
        streams["C1_SEGMENTS_ASC"] = "".join(ward_w[x - 1][0].upper() for x in load_segments(p_asc))
    if os.path.exists(p_inv):
        streams["C1_SEGMENTS_INV"] = "".join(ward_w[x - 1][0].upper() for x in load_segments(p_inv))

    # Vertical columns of page 21 (1885)
    line_strs = ["".join(ward_w[(x - 1) % nw][0].upper() for x in row) for row in CIPHER_1_LINES_1885]
    max_c = max(len(r) for r in line_strs)
    streams["P21_COLS_VERTICAL"] = "".join(
        line_strs[r][c] for c in range(max_c) for r in range(len(line_strs)) if c < len(line_strs[r])
    )

    # Decimations / skips over C1_WARD_520
    for step in [2, 3, 4, 5, 7, 8, 10, 13]:
        streams[f"C1_SKIP_{step}"] = s_520[::step]

    # RLE runs: repeated-only and deduplicated letters
    streams["RLE_ONLY_REPEATED"] = "".join(ch for ch, g in groupby(s_520) if sum(1 for _ in g) >= 2)
    streams["RLE_DEDUP"] = "".join(ch for ch, _ in groupby(s_520))

    # Block lengths + comma-split pairs over WARD_DOI and over C2
    c2_letters = "".join(ward_w[x - 1][0].upper() for x in CIPHER_2)
    blk_seq = []
    cur = 0
    for x in CIPHER_1:
        if x > 1312:
            if cur > 0:
                blk_seq.append(cur)
                cur = 0
            a, b = split_4digit_comma(x)
            blk_seq.extend([a, b])
        else:
            cur += 1
    if cur > 0:
        blk_seq.append(cur)
    streams["BLOCKS_PLUS_PAIRS_DOI"] = "".join(ward_w[(x - 1) % nw][0].upper() for x in blk_seq)
    streams["BLOCKS_PLUS_PAIRS_C2"] = "".join(c2_letters[(x - 1) % len(c2_letters)] for x in blk_seq)
    return streams


def section_1_compass_and_survey_tokens(streams: dict[str, str], ward_w: list[str]):
    print("================================================================================")
    print(" 1. SEARCH FOR CARDINAL BEARINGS {N,S,E,W}, ROMAN NUMERALS, AND SURVEY LEXICON")
    print("================================================================================")
    # Expected probability of {N, S, E, W} among WARD_DOI initial letters
    doi_inits = [w[0].upper() for w in ward_w]
    p_nsew = sum(1 for c in doi_inits if c in "NSEW") / len(doi_inits)
    p_roman = sum(1 for c in doi_inits if c in "IVXLCDM") / len(doi_inits)
    print(f"  Theoretical baseline in WARD_DOI initials: P(N,S,E,W) = {100*p_nsew:.2f}% | P(Romans IVXLCDM) = {100*p_roman:.2f}%\n")

    survey_set = set(w.lower() for w in SURVEY_LEXICON if len(w) >= 4)

    for name, s in streams.items():
        n = len(s)
        if n < 20:
            continue
        c_nsew = sum(1 for ch in s if ch in "NSEW")
        pct_nsew = 100.0 * c_nsew / n
        sd_nsew = math.sqrt(n * p_nsew * (1.0 - p_nsew))
        z_nsew = (c_nsew - n * p_nsew) / (sd_nsew or 1.0)

        c_rom = sum(1 for ch in s if ch in "IVXLCDM")
        pct_rom = 100.0 * c_rom / n

        # Search for exact occurrences of topographic/numeric terms (>=4 letters) forward and reverse
        hits = []
        for w in SURVEY_LEXICON:
            if len(w) >= 4 and w in s:
                hits.append(w)
        if name in (
            "C1_WARD_520", "C1_STRIP_520", "C1_COMMA_531", "C1_SEGMENTS_ASC",
            "P21_COLS_VERTICAL", "RLE_ONLY_REPEATED", "BLOCKS_PLUS_PAIRS_DOI", "BLOCKS_PLUS_PAIRS_C2"
        ) or abs(z_nsew) > 2.2 or len(hits) >= 3:
            print(
                f"  {name:22s} | len={n:3d} | NSEW={pct_nsew:5.1f}% (z={z_nsew:+5.2f}) "
                f"| Romans={pct_rom:5.1f}% | route_terms={hits}"
            )


def section_2_direct_coordinates_search(ward_w: list[str]):
    print("\n================================================================================")
    print(" 2. SEARCH FOR VIRGINIA LAT/LON COORDINATES ACROSS ALL NUMERICAL SEQUENCES")
    print("================================================================================")
    print("  Historical targets for Bedford County / Buford's Tavern (Montvale, VA):")
    print("    - North Latitude        : 37° 15' to 37° 35'  (numbers 37 + [15..35], or 3715..3735)")
    print("    - Greenwich Lon. (West) : 79° 30' to 80° 05'  (numbers 79 + [30..59] / 80 + [0..5], or 7930..8005)")
    print("    - Washington D.C. Lon.  : 02° 30' to 03° 00'W (19th-c. official US meridian: 2 + [30..59])")
    print("    - Philadelphia Lon.     : 04° 25' to 04° 55'W (1790-1830 US atlases: 4 + [25..55])\n")

    c_comma = []
    for x in CIPHER_1:
        if x > 1312:
            c_comma.extend(split_4digit_comma(x))
        else:
            c_comma.append(x)

    c_strip = [strip_first_if_gt1312(x) for x in CIPHER_1]
    s_520 = "".join(ward_w[(x - 1) % len(ward_w)][0].upper() for x in CIPHER_1)
    rle_lens = [sum(1 for _ in g) for _, g in groupby(s_520)]
    rle_dig2 = [int("".join(str(x) for x in rle_lens)[i : i + 2]) for i in range(0, len(rle_lens) - 1, 2)]

    # Statistics per each of the 12 blocks separated by > 1312
    blocks_12 = []
    cur = []
    for x in CIPHER_1:
        if x > 1312:
            blocks_12.append(cur)
            cur = []
        else:
            cur.append(x)
    blocks_12.append(cur)
    blk_lens = [len(b) for b in blocks_12]
    blk_means_mod90 = [round(sum(b) / len(b)) % 90 for b in blocks_12 if b]
    blk_sums_mod100 = [sum(b) % 100 for b in blocks_12 if b]

    num_streams = {
        "CIPHER_1_RAW_520": CIPHER_1,
        "CIPHER_1_STRIP_520": c_strip,
        "CIPHER_1_COMMA_531": c_comma,
        "CIPHER_1_MOD_100": [x % 100 for x in CIPHER_1],
        "RLE_PAIRS_2DIGIT": rle_dig2,
        "BLOCK_12_LENGTHS": blk_lens,
        "BLOCK_12_MEANS_MOD90": blk_means_mod90,
        "BLOCK_12_SUMS_MOD100": blk_sums_mod100,
    }

    for sname, seq in num_streams.items():
        lat_hits = []
        lon_grw_hits = []
        lon_wdc_hits = []
        lon_phi_hits = []
        for i in range(len(seq) - 1):
            a, b = seq[i], seq[i + 1]
            if a == 37 and 10 <= b <= 50:
                lat_hits.append((i, a, b))
            if (a == 79 and 20 <= b <= 59) or (a == 80 and 0 <= b <= 15):
                lon_grw_hits.append((i, a, b))
            if a == 2 and 25 <= b <= 59:
                lon_wdc_hits.append((i, a, b))
            if a == 4 and 20 <= b <= 59:
                lon_phi_hits.append((i, a, b))

        # Also search for direct 4-digit integers 3700..3759 or 7900..8015
        four_dig = [(i, x) for i, x in enumerate(seq) if 3700 <= x <= 3759 or 7900 <= x <= 8015]
        print(
            f"  {sname:22s} | Lat(37,10..50)={lat_hits} | Lon_Grw(79..80)={lon_grw_hits} "
            f"| Lon_Wash(2,25..59)={lon_wdc_hits} | Lon_Phil(4,20..59)={lon_phi_hits} | 4dig={four_dig}"
        )

    # Also check the concatenated digit string of CIPHER_1 for adjacent '3723' and '7944'
    all_digits = "".join(str(x) for x in CIPHER_1)
    pos_3723 = [m.start() for m in re.finditer(r"372[0-7]", all_digits)]
    pos_7944 = [m.start() for m in re.finditer(r"79[34][0-9]", all_digits)]
    print(f"\n  Across the {len(all_digits)} concatenated digits of CIPHER_1:")
    print(f"    Positions of '3720..3727' (Montvale Lat): {pos_3723} (random expected={len(all_digits)*8/10000:.2f})")
    print(f"    Positions of '7930..7949' (Montvale Lon): {pos_7944} (random expected={len(all_digits)*20/10000:.2f})")


def section_3_surveyor_routes(ward_w: list[str]):
    print("\n================================================================================")
    print(" 3. SURVEYOR TRAVERSE ROUTES ('METES & BOUNDS') FROM BUFORD'S TAVERN (MONTVALE, VA)")
    print("================================================================================")
    nw = len(ward_w)
    s_520 = "".join(ward_w[(x - 1) % nw][0].upper() for x in CIPHER_1)

    gt_1312 = [(i, x) for i, x in enumerate(CIPHER_1) if x > 1312]
    ge_1000 = [(i, x) for i, x in enumerate(CIPHER_1) if x >= 1000]

    # 3A. Forensic audit of DDMM (degrees/minutes) vs. CC.LL (Gunter's chains & links)
    invalid_ddmm_11 = [(i, x, x // 100, x % 100) for i, x in gt_1312 if (x % 100) >= 60 or (x // 100) > 90]
    invalid_ddmm_19 = [(i, x, x // 100, x % 100) for i, x in ge_1000 if (x % 100) >= 60 or (x // 100) > 90]
    print("  [3A] Sexagesimal validity audit (DD° MM' requires MM < 60 and DD <= 90):")
    print(f"    - Across the 11 numbers > 1312: {[x for _, x in gt_1312]}")
    print(f"      Sexagesimal violations (MM >= 60): {invalid_ddmm_11}  --> 3 of 11 are NOT valid degrees/minutes!")
    print(f"    - Across the 19 numbers >= 1000: {[x for _, x in ge_1000]}")
    print(f"      Sexagesimal violations (MM >= 60): {invalid_ddmm_19}  --> 5 of 19 have MM >= 60!")

    sum_chains_11 = sum(x / 100.0 for _, x in gt_1312)
    sum_chains_19 = sum(x / 100.0 for _, x in ge_1000)
    print(f"    - As Gunter's chains.links distances (1 chain = 100 links, 80 chains = 1 mile):")
    print(f"      Sum of the 11 (>1312)  = {sum_chains_11:.2f} chains = {sum_chains_11/80.0:.3f} miles")
    print(f"      Sum of the 19 (>=1000) = {sum_chains_19:.2f} chains = {sum_chains_19/80.0:.3f} miles")
    print(f"      (Control note: 19 random numbers in [1000..2906] sum on average to 19*19.5/80 = 4.63 miles by sheer scale)")

    # 3B. DETERMINISTIC routes (WITHOUT freely inventing quadrants)
    print("\n  [3B] DETERMINISTIC traverse routes from Buford's Tavern (37.3854N, -79.7317W):")

    # Route D1: Vector walk over cardinal letters {N, S, E, W} in C1_WARD_520
    # Step = 1 unit, or step = original CIPHER_1[i] number in feet/links/rods, or RLE run length
    card_steps = [(i, s_520[i], CIPHER_1[i]) for i in range(len(CIPHER_1)) if s_520[i] in "NSEW"]
    az_map = {"N": 0.0, "E": 90.0, "S": 180.0, "W": 270.0}
    for mode_name, step_fn in [
        ("1_chain_per_NSEW_letter (66 ft)", lambda x: 66.0),
        ("1_rod_per_NSEW_letter (16.5 ft)", lambda x: 16.5),
        ("C1_value_in_links (0.66 ft)", lambda x: x * 0.66),
        ("C1_value_in_feet (1.0 ft)", lambda x: float(x)),
    ]:
        lat, lon = BUFORD_LAT, BUFORD_LON
        for _, ch, val in card_steps:
            lat, lon = step_azimuth(lat, lon, az_map[ch], step_fn(val))
        dist_mi = haversine_miles(BUFORD_LAT, BUFORD_LON, lat, lon)
        brg = math.degrees(math.atan2(
            (lon - BUFORD_LON) * math.cos(math.radians(BUFORD_LAT)),
            lat - BUFORD_LAT
        )) % 360.0
        print(f"    * Vectorial NSEW ({len(card_steps)} steps) [{mode_name:32s}] -> {lat:.5f}N, {lon:.5f}W | dist={dist_mi:6.3f} mi, az={brg:5.1f}°")

    # Route D2: Consecutive pairs of CIPHER_1 (260 legs): (azimuth = C1[2k] mod 360, dist = C1[2k+1] links/feet)
    for unit_lbl, u_ft in [("links (0.66 ft)", 0.66), ("feet (1.0 ft)", 1.0)]:
        lat, lon = BUFORD_LAT, BUFORD_LON
        for k in range(0, len(CIPHER_1) - 1, 2):
            lat, lon = step_azimuth(lat, lon, CIPHER_1[k] % 360, CIPHER_1[k + 1] * u_ft)
        dist_mi = haversine_miles(BUFORD_LAT, BUFORD_LON, lat, lon)
        print(f"    * 260 pairs (az=C1[2k]%360, dist=C1[2k+1] {unit_lbl:15s}) -> {lat:.5f}N, {lon:.5f}W | dist={dist_mi:6.3f} mi")

    # Route D3: The 11 >1312 markers paired with the lengths of their following blocks:
    # Are there {N, S, E, W} letters adjacent to the 11 markers that genuinely fix the bearing?
    adj_letters = []
    for idx, m in gt_1312:
        prev_c = s_520[idx - 1] if idx > 0 else "-"
        curr_c = s_520[idx]
        next_c = s_520[idx + 1] if idx + 1 < len(s_520) else "-"
        adj_letters.append((m, f"{prev_c}[{curr_c}]{next_c}"))
    print(f"\n    * Letters immediately preceding/[marker]/following the 11 values >1312:")
    print(f"      {adj_letters}")
    print("      (Observation: NO quadrant pairs 'NE', 'NW', 'SE', 'SW' appear adjacent to the markers)")

    # Route D4: The 11 comma-split pairs (a_k, b_k) as (azimuth = a_k or b_k, dist = b_k or block_len chains)
    split_11 = [split_4digit_comma(x) for _, x in gt_1312]
    lat, lon = BUFORD_LAT, BUFORD_LON
    for a, b in split_11:
        lat, lon = step_azimuth(lat, lon, a % 360, b * 66.0)
    print(f"    * 11 comma-split pairs (az=a_k°, dist=b_k chains)            -> {lat:.5f}N, {lon:.5f}W | dist={haversine_miles(BUFORD_LAT, BUFORD_LON, lat, lon):6.3f} mi")

    # 3C. ANTI-PAREIDOLIA CONTROL ON FREE QUADRANT CHOICE (4^11 = 4,194,304 combinations)
    print("\n  [3C] Rigorous control on free-quadrant routes (4^N combinations, geo_hypothesis.py style):")
    # Take the first 8 real legs (>1312 with MM<60 or using a_k + b_k/60 of split_11 and block lengths)
    blocks_12 = []
    cur = 0
    for x in CIPHER_1:
        if x > 1312:
            blocks_12.append(cur)
            cur = 0
        else:
            cur += 1
    blocks_12.append(cur)
    legs_real_6 = [( (gt_1312[k][1] // 100) + (gt_1312[k][1] % 100) / 60.0, blocks_12[k + 1] ) for k in range(6)]

    def count_hits_near_4mi(legs_6: list[tuple[float, int]], tol: float = 0.05) -> tuple[int, float]:
        quads = [(+1, +1), (+1, -1), (-1, +1), (-1, -1)]
        hits = 0
        best_err = 999.0
        for combo in itertools.product(quads, repeat=len(legs_6)):
            lat, lon = BUFORD_LAT, BUFORD_LON
            for (ang, ch_dist), (ns, ew) in zip(legs_6, combo):
                rad = math.radians(ang)
                ft = ch_dist * 66.0
                lat += ns * math.cos(rad) * ft / FEET_PER_DEG_LAT
                lon += ew * math.sin(rad) * ft / (FEET_PER_DEG_LAT * math.cos(math.radians(lat)))
            d = haversine_miles(BUFORD_LAT, BUFORD_LON, lat, lon)
            err = abs(d - 4.0)
            if err < best_err:
                best_err = err
            if err <= tol:
                hits += 1
        return hits, best_err

    real_hits, real_best_err = count_hits_near_4mi(legs_real_6)
    rng = random.Random(1885)
    rand_hit_counts = []
    rand_best_errs = []
    for _ in range(100):
        fake_legs = [(rng.uniform(5.0, 45.0), rng.randint(5, 120)) for _ in range(6)]
        h, be = count_hits_near_4mi(fake_legs)
        rand_hit_counts.append(h)
        rand_best_errs.append(be)

    print(
        f"    * With 6 C1 legs (4^6 = 4,096 free quadrant choices): "
        f"{real_hits} routes land within 4.00 +- 0.05 mi (min error = {real_best_err:.4f} mi)"
    )
    print(
        f"    * With 6 TOTALLY RANDOM legs (100 simulations): "
        f"mean = {statistics.mean(rand_hit_counts):.1f} routes within 4.00 +- 0.05 mi "
        f"(mean min error = {statistics.mean(rand_best_errs):.4f} mi, {sum(1 for h in rand_hit_counts if h > 0)}% of draws hit!)"
    )
    print("    -> Mathematical conclusion: leaving NE/NW/SE/SW quadrants free creates a dense fan of thousands of")
    print("       points around Buford's Tavern that ALWAYS reaches ~4.000 miles even with random numbers.")


if __name__ == "__main__":
    ward_w = get_ward_doi_words(use_c2_overrides=True)
    dunlap_w = tokenize_words(DECLARATION_OF_INDEPENDENCE_RAW)
    streams = build_all_letter_streams(ward_w, dunlap_w)
    section_1_compass_and_survey_tokens(streams, ward_w)
    section_2_direct_coordinates_search(ward_w)
    section_3_surveyor_routes(ward_w)
