"""
Archival and Metes-and-Bounds Audit in 'Poles' (1777–1864) for Enclave A
('Clayton' / 'Claytor' Tract on the 1864 Map, Upper Camp Creek / Hemp Mill Branch
Hollow on Widows or Taylors Mountain).

Reproduces from data/processed/bedford_enclave_a_grants_1777_1855.json
(parent land grants from the Library of Virginia / Bedford Surveyors Records):
  1. Geometric verification in 'poles' (10.0 MBL units = 1 pole = 16.5 ft) of
     which parent grant physically encloses Enclave A (CGB 9:678, 1,800 acres,
     1786 survey in Bedford Surveyors Records p. 328) and which are its direct
     adjoiners (CGB 73:67 surveyed 6 Sep 1822; CGB 9:460; CGB 23:752 surveyed in 1777
     for William Buford; CGB 74:37 surveyed 5 Aug 1820; and CGB 112:59 of 1853/1855).
  2. Complete reading of relevant metes-and-bounds calls in 'poles', corner trees, springs,
     trails ('new gap path', 'w.o. on a path', 'locust by a Spring', 'pile of stone
     near a large rock in a field'), and historical neighbors (William Buford, Callaway,
     Taylor, Campbell, Ewing, Read, Luck, Williamson, Eubank).
"""

import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from _paths import DATA_DIR, setup_paths

setup_paths()

import json
import math
import re


def parse_bearing(b_str: str) -> float | None:
    b = re.sub(r"\[.*?\]", "", b_str).strip().upper()
    if b in ("N", "NORTH"):
        return 0.0
    if b in ("E", "EAST"):
        return 90.0
    if b in ("S", "SOUTH"):
        return 180.0
    if b in ("W", "WEST"):
        return 270.0
    if b == "NE":
        return 45.0
    if b == "SE":
        return 135.0
    if b == "SW":
        return 225.0
    if b == "NW":
        return 315.0
    m = re.match(r"^([NS])\s*(\d+(?:\.\d+)?)\s*([EW])$", b)
    if not m:
        return None
    ns, deg, ew = m.group(1), float(m.group(2)), m.group(3)
    if ns == "N" and ew == "E":
        return deg
    if ns == "S" and ew == "E":
        return 180.0 - deg
    if ns == "S" and ew == "W":
        return 180.0 + deg
    return 360.0 - deg


def point_in_poly(px: float, py: float, poly: list[tuple[float, float]]) -> bool:
    if len(poly) < 3:
        return False
    inside = False
    n = len(poly)
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if ((yi > py) != (yj > py)) and (px < (xj - xi) * (py - yi) / (yj - yi + 1e-12) + xi):
            inside = not inside
        j = i
    return inside


def dist_pt_seg(px: float, py: float, x1: float, y1: float, x2: float, y2: float) -> float:
    dx, dy = x2 - x1, y2 - y1
    if dx == 0.0 and dy == 0.0:
        return math.hypot(px - x1, py - y1)
    t = max(0.0, min(1.0, ((px - x1) * dx + (py - y1) * dy) / (dx * dx + dy * dy)))
    return math.hypot(px - (x1 + t * dx), py - (y1 + t * dy))


def main():
    json_path = DATA_DIR / "processed" / "bedford_enclave_a_grants_1777_1855.json"
    with open(json_path, encoding="utf-8") as f:
        bundle = json.load(f)

    ea_x, ea_y = bundle["enclave_a_calibrated_mbl"]
    print("================================================================================")
    print(" 1. PARENT GRANTS AND SURVEYS IN 'POLES' AROUND ENCLAVE A")
    print("================================================================================")
    print(f"  Calibrated coordinate of Enclave A (10 u = 1 pole): MBL = ({ea_x}, {ea_y})\n")

    results = []
    for g in bundle["grants"]:
        x0, y0 = g["mbl_loc"]
        pts = [(x0, y0)]
        cx, cy = x0, y0
        calls = []
        for ln in g["verbatim_mbl"].splitlines():
            s = ln.strip()
            m = re.match(r"^(?:Ln|Lm|lc)\s+([^;]*);([^;]*);(.*)$", s, re.I)
            if m:
                az = parse_bearing(m.group(1))
                dm = re.match(r"^(\d+(?:\.\d+)?)\s*P", m.group(2).strip(), re.I)
                if az is not None and dm:
                    dp = float(dm.group(1))
                    cx += dp * 10.0 * math.sin(math.radians(az))
                    cy -= dp * 10.0 * math.cos(math.radians(az))
                    pts.append((cx, cy))
                calls.append(s)
            elif s.lower().startswith("pt "):
                calls.append(s)

        inside = point_in_poly(ea_x, ea_y, pts)
        min_p = min(
            dist_pt_seg(ea_x, ea_y, pts[i][0], pts[i][1], pts[(i + 1) % len(pts)][0], pts[(i + 1) % len(pts)][1])
            for i in range(len(pts))
        ) / 10.0
        results.append((0 if inside else 1, min_p, g, len(pts) - 1, calls))

    results.sort(key=lambda r: (r[0], r[1]))
    for flag, min_p, g, n_legs, _ in results:
        status = "*** CONTAINS ENCLAVE A ***" if flag == 0 else f"edge at {min_p:6.1f} poles"
        print(f"  {status:30s} | [{g['date_granted']:11s}] {g['ref']:11s} | {n_legs:2d} legs | {g['grantee']}")
        print(f"      -> {g['description']}")

    print("\n================================================================================")
    print(" 2. KEY BOUNDARY CALLS IN 'POLES' AND PHYSICAL LANDMARKS IN ORIGINAL GRANTS")
    print("================================================================================")
    highlights = ["CGB 9:678", "CGB 23:752", "CGB 74:37", "CGB 73:67", "CGB 112:59", "CGB 9:460"]
    by_ref = {g["ref"]: g for _, _, g, _, _ in results}
    for r in highlights:
        g = by_ref[r]
        print(f"\n  --- {g['ref']} ({g['date_granted']}) | {g['grantee']} ---")
        for ln in g["verbatim_mbl"].splitlines():
            s = ln.strip()
            if s.startswith("!") or any(
                k in s.lower()
                for k in ["buford", "burford", "path", "spring", "rock", "stone", "ewing", "campbell", "71p", "218p", "31p", "79w"]
            ):
                print(f"    {s}")


if __name__ == "__main__":
    main()
