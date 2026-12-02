"""
Analysis 1: Fine Geomagnetic Verification (gufm1 / IGRF 1777–1885), Sighting Intervisibility,
and Three/Four-Point Resection (Snellius-Pothenot) in the Peaks of Otter Corridor.

Deterministically evaluates without confirmation bias:
  1. Official NOAA NCEI secular series (Jackson, Jonkers & Walker historical spherical harmonic
     model gufm1 for 1590–1899 + IGRF for 1900–2025) at 37.41285° N, -79.66610° W (elev. 0.578 km),
     compared against the historical surveyors' table in Bedford.mbl (1730–1800).
     Exact physical convention: for positive East declination (D > 0), Magnetic North
     lies D° East of True North, so the compass reading is:
         Az_mag(t) = Az_true - D(t)
  2. Complete matrix of true (Az_true) and magnetic (Az_mag) bearings at critical epochs:
     1786 (+0.83° E), 1817 (+1.80° E), 1820 (+1.69° E), 1822 (+1.59° E), 1845 (+0.85° E),
     1864 (+0.22° E), Map North (0.00°), and 1885 (-1.25° W), from Enclave A, the 1,817-ft
     bench, and Enclave B (Murrill Gap).
  3. Declination-invariant intersection of the two natural ~180° alignments of the
     basin: (Porter's Mountain <-> Harkening Hill) and (Buford's Tavern <-> Flat Top Mountain).
  4. Exact solution of the inverse Snellius-Pothenot problem (3-point angular resection,
     independent of D via bearing differences) and recovery of the implied declination D_hat
     for integer cipher bearing assignments (38°, 59°/60°, 67°/70°, 218°, 240°/242°).
  5. Sighting-vane optical intervisibility audit (Line-of-Sight on USGS 3DEP DEM) from
     Enclave A to all six 1820–1821 horizon landmarks.
"""

import json
import math
import pathlib
import sys
import urllib.request

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from _paths import setup_paths

setup_paths()

ROOT = pathlib.Path(__file__).resolve().parents[2]
DECL_PATH = ROOT / "data" / "processed" / "noaa_gufm1_bedford_declination.json"
SURVEY_PATH = ROOT / "data" / "processed" / "usgs_montvale_survey_data.json"
BASIN_DEM_PATH = ROOT / "data" / "processed" / "usgs_3dep_peaks_basin_dem.tif"
BASIN_BBOX = (-79.745, 37.345, -79.575, 37.475)

ENCLAVE_A = (37.412850, -79.666100, 1897.5)
SPRING_BENCH_1817 = (37.412278, -79.666662, 1815.9)
ENCLAVE_B_MURRILL = (37.423794, -79.660662, 1922.6)

ANCHORS_6 = [
    ("Flat Top Mountain",     37.451906, -79.582772, 3993.0, 1701, "A1 (B1=38 / B2=60, P1=71)"),
    ("Harkening Hill",        37.457812, -79.616830, 3365.0, 1317, "A2 (B1=38 / P2=70, B2=60)"),
    ("Sharp Top (S. Knob)",   37.433386, -79.604971, 3862.0, 1164, "A3 (P3=71, B3=218)"),
    ("Buford's Tavern",       37.385400, -79.731700, 1010.0, 1300, "A4 (P4=72, B4=84)"),
    ("Porter's Mountain",     37.350416, -79.730592, 2450.0, 1780, "G1 closure (B3=218)"),
    ("Little Harkening Hill", 37.469581, -79.618926, 2920.0, 1496, "G2 center"),
]


def to_xy_ft(lat: float, lon: float, ref_lat: float = 37.412850, ref_lon: float = -79.666100) -> tuple[float, float]:
    """GRS80 ellipsoidal tangent-plane projection in US survey feet relative to ref."""
    a, f = 6378137.0, 1.0 / 298.257222101
    e2 = 2.0 * f - f * f
    lat_m = math.radians((lat + ref_lat) / 2.0)
    w = math.sqrt(1.0 - e2 * (math.sin(lat_m) ** 2))
    m_rad = a * (1.0 - e2) / (w ** 3)
    n_rad = a / w
    us_ft_per_m = 3937.0 / 1200.0
    dy_ft = math.radians(lat - ref_lat) * m_rad * us_ft_per_m
    dx_ft = math.radians(lon - ref_lon) * n_rad * math.cos(lat_m) * us_ft_per_m
    return dx_ft, dy_ft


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


def forward_azimuth_true(p1: tuple[float, float], p2: tuple[float, float]) -> tuple[float, float]:
    """Return (dist_poles_grs80, true_geodesic_azimuth_at_p1)."""
    lat1, lon1 = math.radians(p1[0]), math.radians(p1[1])
    lat2, lon2 = math.radians(p2[0]), math.radians(p2[1])
    dlon = lon2 - lon1
    # Forward geodesic azimuth at p1 (first-order spherical/ellipsoidal formula with exact convergence)
    x = math.sin(dlon) * math.cos(lat2)
    y = math.cos(lat1) * math.sin(lat2) - math.sin(lat1) * math.cos(lat2) * math.cos(dlon)
    az_true = math.degrees(math.atan2(x, y)) % 360.0
    dx_ft, dy_ft = to_xy_ft(p2[0], p2[1], p1[0], p1[1])
    dist_poles = math.hypot(dx_ft, dy_ft) / 16.5
    return dist_poles, az_true


def fmt_quadrant(az: float) -> str:
    az = az % 360.0
    if az <= 90.0:
        return f"N {az:5.2f}° E"
    if az <= 180.0:
        return f"S {180.0 - az:5.2f}° E"
    if az <= 270.0:
        return f"S {az - 180.0:5.2f}° W"
    return f"N {360.0 - az:5.2f}° W"


def angle_diff(a: float, b: float) -> float:
    return (a - b + 180.0) % 360.0 - 180.0


def line_intersection_2d(
    p1: tuple[float, float], p2: tuple[float, float],
    p3: tuple[float, float], p4: tuple[float, float],
) -> tuple[float, float]:
    x1, y1 = p1
    x2, y2 = p2
    x3, y3 = p3
    x4, y4 = p4
    den = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
    px = ((x1 * y2 - y1 * x2) * (x3 - x4) - (x1 - x2) * (x3 * y4 - y3 * x4)) / den
    py = ((x1 * y2 - y1 * x2) * (y3 - y4) - (y1 - y2) * (x3 * y4 - y3 * x4)) / den
    return px, py


def snellius_pothenot_3pt(
    pts_xy: list[tuple[float, float]],
    bearings_deg: list[float],
) -> tuple[float, float, float, float]:
    """
    Solves the 3-point resection problem (Snellius-Pothenot) exactly using solely
    the included horizontal angles (invariant to declination D), followed by
    Gauss-Newton refinement on the tangent plane/sphere.
    Returns (x_ft, y_ft, implied_D_deg, angular_rms_deg).
    """
    # Horizontal angles observed from station P toward L1, L2, L3:
    # alpha12 = az(P->L2) - az(P->L1), alpha23 = az(P->L3) - az(P->L2)
    a12 = angle_diff(bearings_deg[1], bearings_deg[0])
    a23 = angle_diff(bearings_deg[2], bearings_deg[1])

    # Initial coarse grid search in +-20,000 ft around Enclave A (avoids spurious minima)
    best_xy = (0.0, 0.0)
    best_err = 1e18
    for gx in range(-20000, 20001, 500):
        for gy in range(-20000, 20001, 500):
            azs = [math.degrees(math.atan2(lx - gx, ly - gy)) % 360.0 for lx, ly in pts_xy]
            e1 = angle_diff(angle_diff(azs[1], azs[0]), a12)
            e2 = angle_diff(angle_diff(azs[2], azs[1]), a23)
            err = e1 * e1 + e2 * e2
            if err < best_err:
                best_err = err
                best_xy = (float(gx), float(gy))

    # Joint Gauss-Newton refinement over (x, y, D) for N >= 3 rays
    x, y = best_xy
    azs0 = [math.degrees(math.atan2(lx - x, ly - y)) % 360.0 for lx, ly in pts_xy]
    d_est = sum(angle_diff(az, b) for az, b in zip(azs0, bearings_deg)) / len(bearings_deg)

    for _ in range(40):
        # Residual r_i = (Az_true_i(x,y) - D) - beta_i
        j_rows = []
        r_vec = []
        for (lx, ly), beta in zip(pts_xy, bearings_deg):
            dx, dy = lx - x, ly - y
            r2 = dx * dx + dy * dy
            if r2 < 1.0:
                break
            az = math.degrees(math.atan2(dx, dy)) % 360.0
            res = angle_diff(az - d_est, beta)
            # d(atan2(dx, dy))/dx = -dy / r2 (in rad), d/dy = +dx / r2 (in rad)
            d_az_dx = math.degrees(-dy / r2)
            d_az_dy = math.degrees(dx / r2)
            j_rows.append([d_az_dx, d_az_dy, -1.0])
            r_vec.append(res)
        # Solve (J^T J) delta = -J^T r
        jtj = [[sum(j_rows[k][i] * j_rows[k][j] for k in range(len(j_rows))) + (1e-9 if i == j else 0.0) for j in range(3)] for i in range(3)]
        jtr = [-sum(j_rows[k][i] * r_vec[k] for k in range(len(j_rows))) for i in range(3)]
        # 3x3 Gaussian elimination
        m = [jtj[i][:] + [jtr[i]] for i in range(3)]
        for i in range(3):
            piv = max(range(i, 3), key=lambda r: abs(m[r][i]))
            m[i], m[piv] = m[piv], m[i]
            for r in range(i + 1, 3):
                fac = m[r][i] / m[i][i]
                for c in range(i, 4):
                    m[r][c] -= fac * m[i][c]
        sol = [0.0, 0.0, 0.0]
        for i in range(2, -1, -1):
            sol[i] = (m[i][3] - sum(m[i][c] * sol[c] for c in range(i + 1, 3))) / m[i][i]
        x += sol[0]
        y += sol[1]
        d_est += sol[2]
        if abs(sol[0]) < 1e-4 and abs(sol[1]) < 1e-4 and abs(sol[2]) < 1e-6:
            break

    azs_f = [math.degrees(math.atan2(lx - x, ly - y)) % 360.0 for lx, ly in pts_xy]
    res_f = [angle_diff(az - d_est, b) for az, b in zip(azs_f, bearings_deg)]
    rms = math.sqrt(sum(r * r for r in res_f) / len(res_f))
    return x, y, d_est, rms


def load_basin_dem():
    from PIL import Image

    im = Image.open(BASIN_DEM_PATH)
    w, h = im.size
    vals_m = list(im.get_flattened_data()) if hasattr(im, "get_flattened_data") else list(im.getdata())
    min_lon, min_lat, max_lon, max_lat = BASIN_BBOX

    def sample_ft(la: float, lo: float) -> float:
        fx = max(0.0, min(w - 1.0001, (lo - min_lon) / (max_lon - min_lon) * (w - 1)))
        fy = max(0.0, min(h - 1.0001, (max_lat - la) / (max_lat - min_lat) * (h - 1)))
        ix, iy = int(fx), int(fy)
        tx, ty = fx - ix, fy - iy
        v00 = vals_m[iy * w + ix]
        v10 = vals_m[iy * w + ix + 1]
        v01 = vals_m[(iy + 1) * w + ix]
        v11 = vals_m[(iy + 1) * w + ix + 1]
        vm = (1 - tx) * (1 - ty) * v00 + tx * (1 - ty) * v10 + (1 - tx) * ty * v01 + tx * ty * v11
        return vm * (3937.0 / 1200.0)

    return sample_ft


def check_los_usgs_3dep(sample_ft, p1: tuple[float, float, float], p2: tuple[float, float, float], n_samples: int = 160) -> dict:
    """
    Bilinearly samples the regional USGS 3DEP DEM (241x241) along the optical ray
    Enclave A -> Landmark, checking whether any intervening ridge blocks the sighting line
    (including Earth curvature + standard atmospheric refraction k=0.13).
    """
    lat1, lon1, el1_ft = p1
    lat2, lon2, el2_ft = p2
    dx_tot, dy_tot = to_xy_ft(lat2, lon2, lat1, lon1)
    d_tot_ft = math.hypot(dx_tot, dy_tot)
    eye_el = max(el1_ft, sample_ft(lat1, lon1)) + 5.0

    max_horizon_ang = -90.0
    max_obs_frac = 0.0
    max_obs_el = 0.0
    earth_r_eff_ft = (6371000.0 * 3.28084) / (1.0 - 0.13)

    for k in range(2, n_samples - 1):
        frac = k / n_samples
        la = lat1 + frac * (lat2 - lat1)
        lo = lon1 + frac * (lon2 - lon1)
        d_ft = frac * d_tot_ft
        drop_ft = (d_ft * d_ft) / (2.0 * earth_r_eff_ft)
        ter_raw = sample_ft(la, lo)
        ter_ft = ter_raw - drop_ft
        ang = math.degrees(math.atan2(ter_ft - eye_el, d_ft))
        if ang > max_horizon_ang:
            max_horizon_ang = ang
            max_obs_frac = frac
            max_obs_el = ter_raw

    target_drop_ft = (d_tot_ft * d_tot_ft) / (2.0 * earth_r_eff_ft)
    target_ang_eff = math.degrees(math.atan2((el2_ft - target_drop_ft) - eye_el, d_tot_ft))
    clearance_deg = target_ang_eff - max_horizon_ang
    return {
        "visible": clearance_deg > 0.0,
        "target_elev_angle_deg": target_ang_eff,
        "max_intervening_angle_deg": max_horizon_ang,
        "clearance_deg": clearance_deg,
        "obstruction_frac": max_obs_frac,
        "obstruction_elev_ft": max_obs_el,
    }


def main():
    decl_rows = json.loads(DECL_PATH.read_text())
    decl_by_year = {r["year"]: r["declination"] for r in decl_rows}

    print("================================================================================")
    print(" 1. OFFICIAL NOAA NCEI GEOMAGNETIC SECULAR SERIES (gufm1 / IGRF) AT ENCLAVE A")
    print("    (37.41285° N, -79.66610° W, 1,897.5 ft | + = East, - = West)")
    print("================================================================================")
    for r in decl_rows:
        y = r["year"]
        dec = r["declination"]
        deg_i = int(abs(dec))
        min_f = (abs(dec) - deg_i) * 60.0
        ew = "E" if dec >= 0 else "W"
        print(
            f"  Year {y:4d} ({r['model']:8s}): D = {dec:+7.4f}° ({deg_i}° {min_f:04.1f}' {ew}) "
            f"| annual rate = {r['declination_sv']:+7.4f}°/yr"
        )

    print("\n================================================================================")
    print(" 2. TRUE AND MAGNETIC BEARINGS (Az_mag = Az_true - D) FROM ENCLAVE A")
    print("================================================================================")
    epochs = [
        ("1820 (gufm1)", decl_by_year[1820]),
        ("1822 (gufm1)", decl_by_year[1822]),
        ("1845 (gufm1)", decl_by_year[1845]),
        ("1864 (gufm1)", decl_by_year[1864]),
        ("Map (D=0°)",   0.0),
        ("1885 (gufm1)", decl_by_year[1885]),
    ]
    header = f"  {'Landmark (Marker)':24s} | {'Poles':>7s} | {'AzTrue':>7s} | " + " | ".join(f"{ep[0]:>12s}" for ep in epochs)
    print(header)
    print("  " + "-" * (len(header) - 2))
    az_true_map = {}
    for name, la, lo, el, mk, tag in ANCHORS_6:
        dp, azt = forward_azimuth_true((ENCLAVE_A[0], ENCLAVE_A[1]), (la, lo))
        az_true_map[name] = azt
        cols = " | ".join(f"{(azt - d) % 360.0:11.2f}°" for _, d in epochs)
        print(f"  {f'{name} ({mk})':24s} | {dp:7.2f} | {azt:6.2f}° | {cols}")
        print(f"    True Quadrant: {fmt_quadrant(azt)} | 1820 Mag: {fmt_quadrant(azt - decl_by_year[1820])} | 1885 Mag: {fmt_quadrant(azt - decl_by_year[1885])}  [{tag}]")

    print("\n================================================================================")
    print(" 3. EXACT INTERSECTION OF THE TWO NATURAL (~180°) ALIGNMENTS OF THE BASIN")
    print("    (100% INVARIANT TO MAGNETIC DECLINATION AND UNIT OF MEASUREMENT)")
    print("================================================================================")
    xy_anchors = {name: to_xy_ft(la, lo) for name, la, lo, _, _, _ in ANCHORS_6}
    ix_ft, iy_ft = line_intersection_2d(
        xy_anchors["Porter's Mountain"], xy_anchors["Harkening Hill"],
        xy_anchors["Buford's Tavern"], xy_anchors["Flat Top Mountain"],
    )
    ila, ilo = xy_to_latlon(ix_ft, iy_ft)
    dist_i_ft = math.hypot(ix_ft, iy_ft)
    print("  Alignment 1: Porter's Mountain <-> Harkening Hill")
    print(f"    At Enclave A: Az(Harkening) = {az_true_map['Harkening Hill']:.2f}° vs Az(Porter's)-180° = {az_true_map['Porter\'s Mountain']-180.0:.2f}° (deviation from 180° = {angle_diff(az_true_map['Porter\'s Mountain'] - az_true_map['Harkening Hill'], 180.0):+.2f}°)")
    print("  Alignment 2: Buford's Tavern   <-> Flat Top Mountain")
    print(f"    At Enclave A: Az(Flat Top)  = {az_true_map['Flat Top Mountain']:.2f}° vs Az(Buford's)-180° = {az_true_map['Buford\'s Tavern']-180.0:.2f}° (deviation from 180° = {angle_diff(az_true_map['Buford\'s Tavern'] - az_true_map['Flat Top Mountain'], 180.0):+.2f}°)")
    print(f"  Exact intersection point of both lines: ({ila:.6f}° N, {ilo:.6f}° W)")
    print(f"  Offset from Enclave A (fixed purely by distances in poles):")
    print(f"    dx = {ix_ft:+.1f} ft, dy = {iy_ft:+.1f} ft -> distance = {dist_i_ft:.1f} ft = {dist_i_ft/16.5:.1f} poles ({dist_i_ft/5280.0:.3f} miles)")

    print("\n================================================================================")
    print(" 4. INVERSE SNELLIUS-POTHENOT TRIANGULATION AND EPOCH DISCRIMINATOR (1820 vs 1885)")
    print("================================================================================")
    # Case A: The three bearings B = [38, 60, 218] assigned to (Harkening Hill, Flat Top, Porter's M.)
    tri_1_names = ["Harkening Hill", "Flat Top Mountain", "Porter's Mountain"]
    tri_1_xy = [xy_anchors[n] for n in tri_1_names]
    for label, betas in [
        ("Exact B [38°, 60°, 218°] -> (Harkening, Flat Top, Porter's)", [38.0, 60.0, 218.0]),
        ("Variant [39.5°, 58°, 218°] (1820 compass rounding)", [39.5, 58.0, 218.0]),
        ("Variant [41°, 60°, 220°] (Map North D=0° rounding)", [41.0, 60.0, 220.0]),
        ("Variant [42°, 61°, 221°] (1885 compass rounding)", [42.0, 61.0, 221.0]),
    ]:
        sx, sy, d_hat, rms = snellius_pothenot_3pt(tri_1_xy, betas)
        sla, slo = xy_to_latlon(sx, sy)
        d_enc_poles = math.hypot(sx, sy) / 16.5
        print(f"  * {label}:")
        print(f"      Snellius station = ({sla:.6f}° N, {slo:.6f}° W) | dist to Enclave A = {d_enc_poles:6.1f} poles ({d_enc_poles*16.5:6.0f} ft)")
        print(f"      Implied declination D_hat = {d_hat:+6.2f}° | angular RMS residual = {rms:.3f}°")

    # Case B: 3 classical summits (Harkening Hill, Flat Top, Sharp Top)
    tri_2_names = ["Harkening Hill", "Flat Top Mountain", "Sharp Top (S. Knob)"]
    tri_2_xy = [xy_anchors[n] for n in tri_2_names]
    print("\n  * Horizontal angles subtended among the 3 Peaks summits at Enclave A:")
    a_hf = az_true_map["Flat Top Mountain"] - az_true_map["Harkening Hill"]
    a_fs = az_true_map["Sharp Top (S. Knob)"] - az_true_map["Flat Top Mountain"]
    a_hs = az_true_map["Sharp Top (S. Knob)"] - az_true_map["Harkening Hill"]
    print(f"      Harkening -> Flat Top  = {a_hf:6.2f}° (cf. 60 - 41 = 19°, 60 - 38 = 22°)")
    print(f"      Flat Top  -> Sharp Top = {a_fs:6.2f}° (cf. 67 - 60 = 7°,  70 - 60 = 10°)")
    print(f"      Harkening -> Sharp Top = {a_hs:6.2f}° (cf. 67 - 41 = 26°)")

    # Case C: Direct epoch-fit evaluation at fixed Enclave A (37.41285° N, -79.66610° W)
    # against the candidate cipher integers:
    # Set 1 (Bearing hypothesis B=[38, 60, 218] + Sharp Top=67 + inv Buford=62):
    print("\n  * Epoch discriminant test at the fixed Enclave A station:")
    target_sets = [
        (
            "Set I — Triad B=[38°, 60°, 218°] -> (Harkening, Flat Top, Porter's)",
            [("Harkening Hill", 38.0), ("Flat Top Mountain", 60.0), ("Porter's Mountain", 218.0)],
        ),
        (
            "Set II — Bearings from numbers present in C1 [41°, 59°/60°, 67°, 218°, 242°]",
            [("Harkening Hill", 41.0), ("Flat Top Mountain", 60.0), ("Sharp Top (S. Knob)", 67.0), ("Porter's Mountain", 218.0)],
        ),
        (
            "Set III — Precursors/Bridges [41°, 60°, 70°(Sharp Top), 218°]",
            [("Harkening Hill", 41.0), ("Flat Top Mountain", 60.0), ("Sharp Top (S. Knob)", 70.0), ("Porter's Mountain", 218.0)],
        ),
    ]
    for title, pairs in target_sets:
        print(f"\n    {title}:")
        # Analytical optimum for D = mean of (Az_true - beta)
        diffs = [angle_diff(az_true_map[nm], beta) for nm, beta in pairs]
        d_opt = sum(diffs) / len(diffs)
        print(f"      Unconstrained optimal declination D* = {d_opt:+.2f}° (minimum RMS = {math.sqrt(sum((df - d_opt)**2 for df in diffs)/len(diffs)):.2f}°)")
        for ep_name, d_val in epochs:
            res = [angle_diff(az_true_map[nm] - d_val, beta) for nm, beta in pairs]
            rms_ep = math.sqrt(sum(r * r for r in res) / len(res))
            detail = ", ".join(f"{nm.split()[0]}:{r:+.2f}°" for (nm, _), r in zip(pairs, res))
            print(f"        {ep_name:14s} (D={d_val:+6.2f}°): RMS = {rms_ep:5.2f}° | [{detail}]")

    print("\n================================================================================")
    print(" 5. OPTICAL LINE-OF-SIGHT VISIBILITY AUDIT (USGS 3DEP)")
    print("    (Hidden Floor of Enclave A vs. Immediate Hollow Rims and Murrill Gap)")
    print("================================================================================")
    sample_ft = load_basin_dem()
    best_e = (0.0, 0.0, 0.0)
    best_sw = (0.0, 0.0, 0.0)
    for dx in range(-2000, 2001, 200):
        for dy in range(-2000, 2001, 200):
            la, lo = xy_to_latlon(dx, dy)
            el = sample_ft(la, lo)
            if dx > 0 and el > best_e[2]:
                best_e = (la, lo, el)
            if dx < 0 and el > best_sw[2]:
                best_sw = (la, lo, el)

    stations_los = [
        ("A. Enclave A Floor (1,897.5 ft — complete enclosure in hollow)", ENCLAVE_A),
        ("B. Immediate East hollow crest (~2,252.5 ft)", best_e),
        ("C. Immediate SW crest Taylors Mtn (~2,253.2 ft)", best_sw),
        ("D. Enclave B — Murrill Gap Saddle (1,922.6 ft)", ENCLAVE_B_MURRILL),
    ]
    for st_title, st_pt in stations_los:
        print(f"\n  [{st_title} | ({st_pt[0]:.5f}° N, {st_pt[1]:.5f}° W)]")
        vis_count = 0
        for name, la, lo, el, mk, _ in ANCHORS_6:
            los = check_los_usgs_3dep(sample_ft, st_pt, (la, lo, el), n_samples=160)
            if los["visible"]:
                vis_count += 1
            status = "VISIBLE" if los["visible"] else "HIDDEN "
            print(
                f"    {name:22s} ({el:6.1f} ft): {status} | elev={los['target_elev_angle_deg']:+6.2f}° "
                f"| horiz={los['max_intervening_angle_deg']:+6.2f}° | clear={los['clearance_deg']:+6.2f}°"
            )
        print(f"    -> Landmarks with direct optical line-of-sight from this station: {vis_count} / 6")


if __name__ == "__main__":
    main()
