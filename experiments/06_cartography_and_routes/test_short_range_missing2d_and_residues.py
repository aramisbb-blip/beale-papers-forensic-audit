"""
Analysis 3: Short-Range Statistical and Geometric Evaluation (1m LiDAR, 10-ft step)
on the 9 Missing Two-Digit Numbers [20, 32, 45, 47, 53, 54, 57, 75, 91] and Internal
Block Residues [37, 37, 18, 4] / [37, 37, 18, 72] at Enclave A.

Executes strict Monte Carlo controls to distinguish between:
  (A) Expected combinatorial effects (coupon collector per decade) vs. real anomalies,
  (B) Sub-unit corrections (links / feet) on the 4 Enclave A radii [1701, 1317, 1164, 1300],
  (C) Short-range vectors on the real USGS 3DEP 1m LiDAR 10-foot grid
      (enclave_a_fine10ft.tif, 101x101 cells = +-500 ft around 37.41285° N, -79.66610° W),
      evaluating local slope and curvature (excavable benches <= 18% slope).
"""

import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from _paths import setup_paths

setup_paths()

from data_beale import CIPHER_1, CIPHER_2, CIPHER_3
from ward_1885_pamphlet import get_ward_doi_words

ROOT = pathlib.Path(__file__).resolve().parents[2]
FINE_DEM_PATH = ROOT / "data" / "processed" / "enclave_a_fine10ft.tif"

ENCLAVE_A = (37.412850, -79.666100)
ANCHORS_4 = [
    ("Flat Top",       37.451906, -79.582772, 1701),
    ("Harkening Hill", 37.457812, -79.616830, 1317),
    ("Sharp Top",      37.433386, -79.604971, 1164),
    ("Buford's",       37.385400, -79.731700, 1300),
]

MISSING_2D = [20, 32, 45, 47, 53, 54, 57, 75, 91]
BRIDGES_B = [38.0, 60.0, 218.0, 84.0]
PRECURSORS_P = [71.0, 70.0, 71.0, 72.0]
RESIDUES_R4 = [37.0, 37.0, 18.0, 4.0]
RESIDUES_R72 = [37.0, 37.0, 18.0, 72.0]


def to_xy_ft(lat: float, lon: float, ref_lat: float = 37.412850, ref_lon: float = -79.666100) -> tuple[float, float]:
    a, f = 6378137.0, 1.0 / 298.257222101
    e2 = 2.0 * f - f * f
    lat_m = math.radians((lat + ref_lat) / 2.0)
    w = math.sqrt(1.0 - e2 * (math.sin(lat_m) ** 2))
    m_rad = a * (1.0 - e2) / (w ** 3)
    n_rad = a / w
    us_ft = 3937.0 / 1200.0
    dy = math.radians(lat - ref_lat) * m_rad * us_ft
    dx = math.radians(lon - ref_lon) * n_rad * math.cos(lat_m) * us_ft
    return dx, dy


def xy_to_latlon(dx_ft: float, dy_ft: float, ref_lat: float = 37.412850, ref_lon: float = -79.666100) -> tuple[float, float]:
    a, f = 6378137.0, 1.0 / 298.257222101
    e2 = 2.0 * f - f * f
    lat_m = math.radians(ref_lat)
    w = math.sqrt(1.0 - e2 * (math.sin(lat_m) ** 2))
    m_rad = a * (1.0 - e2) / (w ** 3)
    n_rad = a / w
    m_per_ft = 1200.0 / 3937.0
    dlat = math.degrees((dy_ft * m_per_ft) / m_rad)
    dlon = math.degrees((dx_ft * m_per_ft) / (n_rad * math.cos(math.radians(ref_lat + dlat / 2.0))))
    return ref_lat + dlat, ref_lon + dlon


def load_fine10ft_dem():
    from PIL import Image

    im = Image.open(FINE_DEM_PATH)
    w, h = im.size  # 101x101, exact 10.0-ft step over [-500..+500] ft around ENCLAVE_A
    us_ft = 3937.0 / 1200.0
    vals_m = list(im.get_flattened_data()) if hasattr(im, "get_flattened_data") else list(im.getdata())
    z_ft = [v * us_ft for v in vals_m]

    def eval_point(dx_ft: float, dy_ft: float) -> dict:
        # In enclave_a_fine10ft.tif: x in [-500, +500] -> col 0..100; y in [-500, +500] -> row 100..0
        c = (dx_ft + 500.0) / 10.0
        r = (500.0 - dy_ft) / 10.0
        ic = max(1, min(w - 2, int(round(c))))
        ir = max(1, min(h - 2, int(round(r))))
        zc = z_ft[ir * w + ic]
        dz_dx = (z_ft[ir * w + (ic + 1)] - z_ft[ir * w + (ic - 1)]) / 20.0
        dz_dy = (z_ft[(ir - 1) * w + ic] - z_ft[(ir + 1) * w + ic]) / 20.0
        slope_pct = 100.0 * math.hypot(dz_dx, dz_dy)
        lap = (
            z_ft[ir * w + (ic + 1)]
            + z_ft[ir * w + (ic - 1)]
            + z_ft[(ir - 1) * w + ic]
            + z_ft[(ir + 1) * w + ic]
            - 4.0 * zc
        ) / 100.0
        return {
            "in_bounds": (-500.0 <= dx_ft <= 500.0 and -500.0 <= dy_ft <= 500.0),
            "elev_ft": zc,
            "slope_pct": slope_pct,
            "laplacian": lap,
        }

    return z_ft, w, h, eval_point


def best_resection_rms_poles(anchors_xy: list[tuple[float, float]], target_poles: list[float]) -> tuple[float, float, float]:
    best_r = 1e18
    bx, by = 0.0, 0.0
    for gx in range(-600, 601, 15):
        for gy in range(-600, 601, 15):
            sq = 0.0
            for (ax, ay), tp in zip(anchors_xy, target_poles):
                dp = math.hypot(ax - gx, ay - gy) / 16.5 - tp
                sq += dp * dp
            if sq < best_r:
                best_r = sq
                bx, by = float(gx), float(gy)
    return math.sqrt(best_r / len(target_poles)), bx, by


def main():
    rng = random.Random(20261129)
    doi_words = get_ward_doi_words(use_c2_overrides=True)

    print("================================================================================")
    print(" 1. COMBINATORIAL CONTROL (COUPON COLLECTOR) ON THE 9 MISSING 2-DIGIT NUMS 10..99")
    print("================================================================================")
    dec_counts = {d: sum(1 for x in CIPHER_1 if 10 * d <= x <= 10 * d + 9) for d in range(1, 10)}
    obs_miss_by_dec = {
        d: [v for v in range(10 * d, 10 * d + 10) if v not in set(CIPHER_1)]
        for d in range(1, 10)
    }
    tot_2d_draws = sum(dec_counts.values())
    exp_miss_total = sum(10.0 * ((0.9) ** n) for n in dec_counts.values())
    print(f"  Total 2-digit draws in CIPHER_1: {tot_2d_draws}")
    for d in range(1, 10):
        n_d = dec_counts[d]
        exp_d = 10.0 * ((0.9) ** n_d)
        print(
            f"    Decade {10*d}..{10*d+9}: draws={n_d:2d} | exp. missing={exp_d:4.2f} "
            f"| obs.={len(obs_miss_by_dec[d])} {obs_miss_by_dec[d]}"
        )
    print(f"  -> Expected missing under i.i.d. uniform sampling per decade: {exp_miss_total:.2f} vs. observed: {len(MISSING_2D)}")

    # 50,000-replicate Monte Carlo simulation matching exact per-decade sample sizes:
    n_trials = 50000
    cnt_le9 = 0
    cnt_mod79 = 0
    cnt_span71 = 0
    cnt_pair111 = 0
    for _ in range(n_trials):
        miss = []
        for d in range(1, 10):
            seen = {10 * d + rng.randrange(10) for _ in range(dec_counts[d])}
            for v in range(10 * d, 10 * d + 10):
                if v not in seen:
                    miss.append(v)
        if len(miss) <= 9:
            cnt_le9 += 1
        if miss and sum(miss) % 79 == 0:
            cnt_mod79 += 1
        if len(miss) >= 2 and (miss[-1] - miss[0]) in (70, 71, 72):
            cnt_span71 += 1
        if len(miss) >= 2 and (miss[0] + miss[-1]) == 111:
            cnt_pair111 += 1

    # Probability that at least one integer in 10..99 is simultaneously absent in C1, C2, and C3:
    c2_dec = {d: sum(1 for x in CIPHER_2 if 10 * d <= x <= 10 * d + 9) for d in range(1, 10)}
    c3_dec = {d: sum(1 for x in CIPHER_3 if 10 * d <= x <= 10 * d + 9) for d in range(1, 10)}
    p_91_miss_each = ((0.9) ** dec_counts[9]) * ((0.9) ** c2_dec[9]) * ((0.9) ** c3_dec[9])
    exp_joint_miss_all90 = sum(
        10.0 * ((0.9) ** (dec_counts[d] + c2_dec[d] + c3_dec[d])) for d in range(1, 10)
    )

    print(f"  Monte Carlo ({n_trials:,d} draws respecting exact per-decade counts):")
    print(f"    - P(N_missing <= 9)               = {cnt_le9/n_trials:.4f} (slightly denser coverage than chance: 9 vs {exp_miss_total:.2f})")
    print(f"    - P(Sum(missing) mod 79 == 0)     = {cnt_mod79/n_trials:.4f} (observed: 474 = 6 * 79)")
    print(f"    - P(max - min in {{70,71,72}})      = {cnt_span71/n_trials:.4f} (observed: 91 - 20 = 71)")
    print(f"    - P(min + max == 111 = 3*37)      = {cnt_pair111/n_trials:.4f} (observed: 20 + 91 = 111)")
    print(f"    - Triple absence of #91 ('{doi_words[90]}') in C1({dec_counts[9]} in 90s), C2({c2_dec[9]} in 90s) and C3({c3_dec[9]} in 90s):")
    print(f"      P(#91 absent in all 3 under uniform chance) = {p_91_miss_each:.5f} | Expected across 10..99 = {exp_joint_miss_all90:.3f} (observed = 1: only #91)")

    print("\n================================================================================")
    print(" 2. RADIAL SUB-UNIT TEST IN A1..A4 WITH RESIDUES [37, 37, 18, 4]")
    print("================================================================================")
    anchors_xy = [to_xy_ft(la, lo) for _, la, lo, _ in ANCHORS_4]
    base_poles = [float(mk) for _, _, _, mk in ANCHORS_4]
    rms0, bx0, by0 = best_resection_rms_poles(anchors_xy, base_poles)
    print(f"  Integer base [1701, 1317, 1164, 1300] poles: RMS_4 = {rms0:.3f} poles ({rms0*16.5:.1f} ft) at dx={bx0:+.0f}, dy={by0:+.0f} ft")

    for label, scale_poles, r_vec in [
        ("+ R_blk in links (+R/25 poles)", +1.0 / 25.0, RESIDUES_R4),
        ("- R_blk in links (-R/25 poles)", -1.0 / 25.0, RESIDUES_R4),
        ("+ R_blk in feet  (+R/16.5 poles)", +1.0 / 16.5, RESIDUES_R4),
        ("- R_blk in feet  (-R/16.5 poles)", -1.0 / 16.5, RESIDUES_R4),
        ("+ R_72  in links (+[37,37,18,72]/25)", +1.0 / 25.0, RESIDUES_R72),
    ]:
        mod_p = [bp + scale_poles * rv for bp, rv in zip(base_poles, r_vec)]
        rms_m, bxm, bym = best_resection_rms_poles(anchors_xy, mod_p)
        verdict = "IMPROVES" if rms_m < rms0 else "WORSENS / NO IMPROVEMENT"
        print(f"    {label:38s}: RMS_4 = {rms_m:.3f} poles ({rms_m*16.5:.1f} ft) at dx={bxm:+.0f}, dy={bym:+.0f} ft [{verdict}]")

    # Monte Carlo control over random residues r_i in [0..B_i - 1]:
    obs_rms_r72, _, _ = best_resection_rms_poles(anchors_xy, [bp + rv / 25.0 for bp, rv in zip(base_poles, RESIDUES_R72)])
    n_mc_r = 5000
    better_r72 = 0
    for _ in range(n_mc_r):
        rv_rand = [rng.randrange(int(b)) for b in BRIDGES_B]
        rm_r, _, _ = best_resection_rms_poles(anchors_xy, [bp + rv / 25.0 for bp, rv in zip(base_poles, rv_rand)])
        if rm_r <= obs_rms_r72:
            better_r72 += 1
    print(f"    -> Monte Carlo control ({n_mc_r:,d} random tuples 0 <= r_i < B_i in links): P(RMS_4 <= {obs_rms_r72:.3f}p) = {better_r72/n_mc_r:.4f}")

    print("\n================================================================================")
    print(" 3. MICRO-TOPOGRAPHIC 1m LiDAR EVALUATION (101x101, 10 FT STEP) AT ENCLAVE A")
    print("================================================================================")
    z_ft, w, h, eval_pt = load_fine10ft_dem()
    origin_info = eval_pt(0.0, 0.0)

    # Slope distribution across the entire 1,000 x 1,000 ft patch around Enclave A:
    all_slopes = []
    for gx in range(-480, 481, 20):
        for gy in range(-480, 481, 20):
            all_slopes.append(eval_pt(float(gx), float(gy))["slope_pct"])
    all_slopes.sort()
    frac_bench_le18 = sum(1 for s in all_slopes if s <= 18.0) / len(all_slopes)
    median_slope = all_slopes[len(all_slopes) // 2]
    print(
        f"  Baseline stats of 1,000x1,000 ft LiDAR patch: origin elev. = {origin_info['elev_ft']:.1f} ft (slope = {origin_info['slope_pct']:.1f}%)"
    )
    print(
        f"  Median hillside slope = {median_slope:.1f}% | Terrain fraction on gentle bench (<=18%) = {100*frac_bench_le18:.1f}%"
    )

    # Candidate vectors derived from (P, B), R_blk, and MISSING_2D:
    def vec_sum_polar(mags: list[float], azs: list[float], unit_ft: float) -> tuple[float, float]:
        dx = sum(m * unit_ft * math.sin(math.radians(a)) for m, a in zip(mags, azs))
        dy = sum(m * unit_ft * math.cos(math.radians(a)) for m, a in zip(mags, azs))
        return dx, dy

    candidates = [
        ("V1: Resultant (P_i @ B_i) in links (= 91.7 ft ~ 91 @ N 72.2° E)", *vec_sum_polar(PRECURSORS_P, BRIDGES_B, 0.66)),
        ("V2: Resultant (P_i @ B_i) in feet  (= 138.9 ft @ N 72.2° E)", *vec_sum_polar(PRECURSORS_P, BRIDGES_B, 1.0)),
        ("V3: Sum(B)=400 links @ B3=218°     (= 264.0 ft SW -> bench 1,817)", *vec_sum_polar([400.0], [218.0], 0.66)),
        ("V4: Residues R4=[37,37,18,4] @ B_i in links (= 44.1 ft ENE)", *vec_sum_polar(RESIDUES_R4, BRIDGES_B, 0.66)),
        ("V5: Residues R4=[37,37,18,4] @ B_i in feet  (= 66.8 ft ENE)", *vec_sum_polar(RESIDUES_R4, BRIDGES_B, 1.0)),
        ("V6: Residues R72=[37,37,18,72] @ B_i in feet (= 128.4 ft E)", *vec_sum_polar(RESIDUES_R72, BRIDGES_B, 1.0)),
        ("V7: Universal missing 91 ft @ B3=218° (SW toward hollow)", *vec_sum_polar([91.0], [218.0], 1.0)),
        ("V8: Mirror pairs M_2d [(20@91°)+(32@75°)+(45@57°)+(47@54°)] in links", *vec_sum_polar([20, 32, 45, 47], [91, 75, 57, 54], 0.66)),
        ("V9: Sequential chain M_2d (dist=[20,45,53,57], az=[32,47,54,75]) in ft", *vec_sum_polar([20, 45, 53, 57], [32, 47, 54, 75], 1.0)),
    ]

    print("\n  Landing points on 1m LiDAR (compared against the 32-38% median hillside slope):")
    for lbl, dx, dy in candidates:
        inf = eval_pt(dx, dy)
        la, lo = xy_to_latlon(dx, dy)
        r_ft = math.hypot(dx, dy)
        az_d = math.degrees(math.atan2(dx, dy)) % 360.0
        pct_rank = 100.0 * sum(1 for s in all_slopes if s <= inf["slope_pct"]) / len(all_slopes)
        print(
            f"    * {lbl}\n"
            f"        dist={r_ft:5.1f} ft @ {az_d:6.2f}° -> ({la:.6f}° N, {lo:.6f}° W) | "
            f"elev={inf['elev_ft']:6.1f} ft | slope={inf['slope_pct']:4.1f}% ({pct_rank:4.1f}% terrain percentile)"
        )


if __name__ == "__main__":
    main()
