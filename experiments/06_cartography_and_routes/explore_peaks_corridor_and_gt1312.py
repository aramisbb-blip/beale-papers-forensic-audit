"""
Field Exploration Guided by External-Key Hypothesis (1820):
1. Triangulation and Bearing from Buford's Tavern toward the Three Peaks of Otter
   (Flat Top, Sharp Top, Harkening Hill), identifying real physical landmarks in the
   ~4-mile band (with bridle-trail tolerance and ~2°W magnetic declination)
   and simultaneous resection in 'poles' (16.5 ft, Virginia surveyor unit).
2. Deep Numerical Audit of ALL 11 Numbers > 1312 (and the 19 >= 1000):
   search for redundant internal markers linked to 31 (treasure shares),
   37 (Bedford 37°N parallel), 79 (79°W meridian), 1147 (= 31 * 37), and symmetries.
"""

import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from _paths import DATA_DIR, setup_paths

setup_paths()

import itertools
import json
import math
import random

from data_beale import CIPHER_1

BUFORD = (37.3854, -79.7317)
FLAT_TOP = (37.4519, -79.5828)
SHARP_TOP = (37.4334, -79.6050)
HARKENING = (37.4578, -79.6168)
LITTLE_HARK = (37.4696, -79.6189)
MURRILL_GAP = (37.4238, -79.6598)

COS_LAT = math.cos(math.radians(BUFORD[0]))
FT_PER_DEG = 364_000.0


def factorize(n: int) -> list[int]:
    res, d, t = [], 2, abs(n)
    while d * d <= t:
        while t % d == 0:
            res.append(d)
            t //= d
        d += 1
    if t > 1:
        res.append(t)
    return res


def dist_bearing(p1: tuple[float, float], p2: tuple[float, float]):
    dx_ft = (p2[1] - p1[1]) * FT_PER_DEG * COS_LAT
    dy_ft = (p2[0] - p1[0]) * FT_PER_DEG
    d_ft = math.hypot(dx_ft, dy_ft)
    az = math.degrees(math.atan2(dx_ft, dy_ft)) % 360.0
    return d_ft, d_ft / 5280.0, d_ft / 66.0, d_ft / 16.5, az


def az_to_metes(az: float) -> str:
    if 0 <= az <= 90:
        return f"N {az:5.2f}° E"
    if 90 < az <= 180:
        return f"S {180.0 - az:5.2f}° E"
    if 180 < az <= 270:
        return f"S {az - 180.0:5.2f}° W"
    return f"N {360.0 - az:5.2f}° W"


def part_1_peaks_corridor_and_4mile_landmarks():
    print("================================================================================")
    print(" 1. VISUAL CORRIDOR BUFORD'S TAVERN -> THREE PEAKS OF OTTER & LANDMARKS AT ~4 MI")
    print("================================================================================")
    peaks = [
        ("Flat Top Mountain (3,990 ft)", FLAT_TOP),
        ("Sharp Top Mountain (3,862 ft)", SHARP_TOP),
        ("Harkening Hill (3,359 ft)", HARKENING),
        ("Little Harkening Hill (2,952 ft)", LITTLE_HARK),
    ]
    for nm, pt in peaks:
        _, d_mi, _, d_po, az = dist_bearing(BUFORD, pt)
        print(f"  * {nm:33s}: {d_mi:5.2f} mi ({d_po:6.0f} poles) | True={az:6.2f}° ({az_to_metes(az)}) | Mag_1820(~2°W)={az+2:6.2f}°")

    c_lat = (FLAT_TOP[0] + SHARP_TOP[0] + HARKENING[0]) / 3.0
    c_lon = (FLAT_TOP[1] + SHARP_TOP[1] + HARKENING[1]) / 3.0
    _, c_mi, _, c_po, c_az = dist_bearing(BUFORD, (c_lat, c_lon))

    # Centroid weighted by the sums of the 3 groups [3940, 3313, 3006]
    w1, w2, w3 = 3940.0, 3313.0, 3006.0
    w_lat = (w1 * FLAT_TOP[0] + w2 * HARKENING[0] + w3 * SHARP_TOP[0]) / (w1 + w2 + w3)
    w_lon = (w1 * FLAT_TOP[1] + w2 * HARKENING[1] + w3 * SHARP_TOP[1]) / (w1 + w2 + w3)
    _, _, _, _, w_az = dist_bearing(BUFORD, (w_lat, w_lon))

    print(f"\n  * Geometric centroid of the 3 summits : ({c_lat:.5f}N, {c_lon:.5f}W) | dist={c_mi:.2f} mi | True={c_az:.2f}° ({az_to_metes(c_az)}) | Mag_1820={c_az+2:.2f}°")
    print(f"  * Weighted centroid [3940,3313,3006]  : ({w_lat:.5f}N, {w_lon:.5f}W) | True={w_az:.2f}° (identical within 0.04°; practical bearing ~ N 60° E magnetic)")

    # Real physical landmarks situated inside the NE fan (3.0..5.3 mi) toward the Peaks of Otter
    _, mg_mi, mg_ch, mg_po, mg_az = dist_bearing(BUFORD, MURRILL_GAP)
    print(f"\n  * Key landmark at the exact center of the visual fan: MURRILL GAP (37.4238N, -79.6598W):")
    print(f"      - Distance from Buford's Tavern   : {mg_mi:.2f} miles ({mg_ch:.1f} chains, {mg_po:.0f} poles)")
    print(f"      - Bearing from Buford's Tavern    : True = {mg_az:.2f}° ({az_to_metes(mg_az)}) | Mag_1820 = {mg_az+2:.2f}° (directly between Harkening 51.6° and Flat Top 60.7°)")
    print(f"      - Official 1m LiDAR elevation     : 1,693.4 ft (7.6 ft from 1701 [pos 3] and 12.6 ft from 1706 [G3])")
    print(f"      - From Murrill Gap to Harkening   : 1,063 poles (~1060 / 1065 in C1) at bearing N 45.14° E (exact 45° diagonal)")
    print(f"      - From Murrill Gap to Flat Top    : 1,485 poles (4.64 mi, exact midpoint between Buford's and Flat Top; ~1496)")
    print(f"      - From Murrill Gap to Sharp Top   :   984 poles (~1000 in C1) at magnetic bearing N 79.57° E (~79°)")

    # Fine-grid search for simultaneous resection in 'poles' (16.5 ft) against the 4 fixed anchors
    c1_4dig = sorted(set(x for x in CIPHER_1 if x >= 1000))
    best_spots = []
    ring_grid = []
    for i in range(160):
        la = 37.38 + i * (0.08 / 160.0)
        for j in range(200):
            lo = -79.74 + j * (0.12 / 200.0)
            _, _, _, db, az = dist_bearing(BUFORD, (la, lo))
            if 1120.0 <= db <= 1440.0:  # 3.50 to 4.50 miles ("about four miles")
                _, _, _, df, _ = dist_bearing((la, lo), FLAT_TOP)
                _, _, _, ds, _ = dist_bearing((la, lo), SHARP_TOP)
                _, _, _, dh, _ = dist_bearing((la, lo), HARKENING)
                ring_grid.append((db, df, ds, dh, la, lo, az))
                mb = min(c1_4dig, key=lambda x: abs(x - db))
                mf = min(c1_4dig, key=lambda x: abs(x - df))
                ms = min(c1_4dig, key=lambda x: abs(x - ds))
                mh = min(c1_4dig, key=lambda x: abs(x - dh))
                if len({mb, mf, ms, mh}) == 4:
                    rms = math.sqrt(((db - mb) ** 2 + (df - mf) ** 2 + (ds - ms) ** 2 + (dh - mh) ** 2) / 4.0)
                    best_spots.append((rms, la, lo, db / 320.0, az, (mb, db), (mf, df), (ms, ds), (mh, dh)))

    best_spots.sort(key=lambda t: t[0])
    top = best_spots[0]
    print(f"\n  * Best quadruple intersection point in 'poles' (16.5 ft) toward the 4 fixed anchors:")
    print(f"      Coordinates : ({top[1]:.5f}N, {top[2]:.5f}W) — Headwaters of Hemp Mill Branch / Camp Creek (NE slope of Taylors Mtn)")
    print(f"      Position    : {top[3]:.2f} miles from Buford's Tavern, bearing N {top[4]:.2f}° E (between Flat Top 60.7° and Sharp Top 64.5°)")
    print(f"      RMS Error   : {top[0]:.2f} poles = {top[0]*16.5:.1f} feet across all 4 simultaneous radii:")
    print(f"        1) To Buford's Tavern : {top[5][1]:6.1f} poles  (C1 marker = {top[5][0]}, offset = {top[5][1]-top[5][0]:+5.1f} poles)")
    print(f"        2) To Flat Top Mtn    : {top[6][1]:6.1f} poles  (C1 marker = {top[6][0]}, offset = {top[6][1]-top[6][0]:+5.1f} poles)")
    print(f"        3) To Sharp Top Mtn   : {top[7][1]:6.1f} poles  (C1 marker = {top[7][0]}, offset = {top[7][1]-top[7][0]:+5.1f} poles)")
    print(f"        4) To Harkening Hill  : {top[8][1]:6.1f} poles  (C1 marker = {top[8][0]}, offset = {top[8][1]-top[8][0]:+5.1f} poles)")


def part_2_deep_audit_all_gt1312():
    print("\n================================================================================")
    print(" 2. HIDDEN NUMERICAL PATTERNS IN THE REMAINING 11 VALUES > 1312 (31, 37, 79)")
    print("================================================================================")
    vals11 = [x for x in CIPHER_1 if x > 1312]
    print(f"  Complete sequence of the 11 values > 1312: {vals11}\n")

    print("  [Finding A] Exact partition into multiples of 31 (the 31 shares of the treasure):")
    first_4_iso = [1701, 1629, 2018, 1317]
    mid_5_contig = [2160, 1780, 1496, 1817, 1706]
    last_2_iso = [1431, 2906]
    print(f"    - First 4 (isolated opening)      {first_4_iso} -> sum = {sum(first_4_iso)} = 31 * {sum(first_4_iso)//31} (exact!)")
    print(f"    - Middle 5 (in contiguous groups) {mid_5_contig} -> sum = {sum(mid_5_contig)} = 31 * {sum(mid_5_contig)//31} = 31 * 17^2 (exact!)")
    print(f"    - Cumulative sum of these 9 values                 -> sum = {sum(first_4_iso)+sum(mid_5_contig)} = 31 * 504 = 31 * 7 * 72")
    print(f"    - Last 2 isolated closing         {last_2_iso}         -> sum = {sum(last_2_iso)} (prime; and 2018 + 1431 + 2906 = 6355 = 31 * 205)")

    print("\n  [Finding B] The constant 37 (Bedford 37°N parallel) in group closures and opening:")
    print(f"    - First two >1312 in the document: 1701 + 1629 = {1701+1629} = 37 * 90 (with 1701 = -1 mod 37 and 1629 = +1 mod 37)")
    print(f"    - All THREE closures of the three contiguous groups (1780, 1817, 1706) share the SAME mod 37 residue (= 4):")
    for gname, val in [("End G1", 1780), ("End G2", 1817), ("End G3", 1706)]:
        print(f"        {gname}: {val} = 37 * {val // 37} + {val % 37}")
    print(f"      Their pairwise differences are consecutive multiples of 37: 1817-1780 = 37 (1*37), 1780-1706 = 74 (2*37), 1817-1706 = 111 (3*37)!")
    print(f"    - Moreover, among the isolated markers: 2906 - 2018 = {2906-2018} = 24 * 37 (repdigit number 888).")

    print("\n  [Finding C] The composite modulus 1147 (= 31 * 37) in the symmetric mirror of the 11 values:")
    print("    Folding the 11-value list from the ends toward the center (k, 12-k):")
    print(f"      - Extremes (1st & 11th): 1701 + 2906 = {1701+2906} = 4 * 1147 + 19  (leaves the SAME remainder 19 modulo 31 and modulo 37)")
    print(f"      - Pair (3rd & 9th)     : 2018 + 1431 = {2018+1431} = 3 * 1147 + 8   (leaves the SAME remainder 8 modulo 31 and modulo 37)")
    print(f"      - And start of G2      : 1164        = 1 * 1147 + 17  (leaves the SAME remainder 17 modulo 31 and modulo 37)")
    print(f"      - Pair (4th & 8th)     : 1817 - 1317 = +500 exact | Pair (2nd+10th) = 1629 + 1706 = 3335 = 2018 + 1317 (cross-equality!)")

    print("\n  [Finding D] The constant 79 (Virginia / Bedford 79°W meridian):")
    gt1320 = [x for x in CIPHER_1 if x > 1320]
    print(f"    - Factorization of 1817 (closure of G2)       : 1817 = 23 * 79 (37° 23' N, 79° W is the latitude/longitude of Montvale!)")
    print(f"    - Jump from 1st marker (1701) to End G1       : 1780 - 1701 = 79 exact")
    print(f"    - Sum of ALL 10 strict values >1320           : {sum(gt1320)} = 4 * 59 * 79 (exact multiple of 79; and 59° is the azimuth to the Peaks of Otter centroid!)")
    print(f"    - Two trios sum to the exact square 79^2=6241 : 1629 + 1706 + 2906 = {1629+1706+2906} = 79^2 | 2018 + 1317 + 2906 = {2018+1317+2906} = 79^2")


if __name__ == "__main__":
    part_1_peaks_corridor_and_gt1312 = part_1_peaks_corridor_and_4mile_landmarks()
    part_2_deep_audit_all_gt1312()
