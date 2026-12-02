"""
Geographical Hypothesis: Cipher 1 Markers as DDMM Navigation Bearings
======================================================================
Theory:
    The 6 numbers >= 1000 act as navigation instructions in DDMM format
    (Degrees + Minutes). Each marker defines the bearing of the
    following leg. The length of the following block (number of elements) is the
    distance in chains (standard surveying unit of the era, 1 chain = 66 feet).

Structure of Cipher 1:
    [3 numbers]   →  MARKER 1701  →  [117 numbers]
    →  MARKER 1003  →  [98 numbers]
    →  MARKER 1214  →  [61 numbers]
    →  MARKER 1200  →  [112 numbers]
    →  MARKER 1000  →  [19 numbers]
    →  MARKER 2906  →  [150 numbers]

    The first block of 3 numbers is the PREAMBLE (possible initial reference).
    Each marker gives the bearing of the FOLLOWING leg.
    The last block (150 numbers) ends at the treasure landmark.

Historical units:
    1 Gunter's chain = 66 feet = 20.117 meters
    1 rod/pole/perch = 16.5 feet = 1/4 chain
    1 link = 0.66 feet = 1/100 chain
"""

import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from _paths import DATA_DIR, PROJECT_ROOT, setup_paths
setup_paths()

import math
import itertools
from data_beale import CIPHER_1, get_declaration_words
from beale_transposition_solver import segment_by_threshold, decode_numbers

# ─── GEOGRAPHICAL CONSTANTS ───────────────────────────────────────────────────

# Starting point: Buford's Old Tavern, Montvale, Bedford County, VA
START_LAT = 37.1170
START_LON = -79.9050

# Bedford County, VA — approximate geographical bounds (1820s historical extent)
BEDFORD_BOUNDS = {
    'lat_min': 36.90,
    'lat_max': 37.50,
    'lon_min': -80.10,
    'lon_max': -79.40,
}

# Historical distance units (conversion factor to feet)
DISTANCE_UNITS = {
    'chains': 66.0,
    'rods':   16.5,
    'links':  0.66,
    'feet':   1.0,
}

FEET_PER_DEG_LAT = 364_000.0

# ─── CIPHER DATA ──────────────────────────────────────────────────────────────

THRESHOLD = 1000
MARKERS_WITH_POS = [(idx + 1, n) for idx, n in enumerate(CIPHER_1) if n >= THRESHOLD]
MARKERS          = [m for _, m in MARKERS_WITH_POS]
chunks           = segment_by_threshold(CIPHER_1, threshold=THRESHOLD)
BLOCK_LENGTHS    = [c['length'] for c in chunks]

# ─── NAVIGATION FUNCTIONS ────────────────────────────────────────────────────

def ddmm_to_decimal(ddmm):
    degrees = ddmm // 100
    minutes = ddmm  % 100
    decimal = degrees + minutes / 60.0
    return degrees, minutes, decimal


def move_point(lat, lon, bearing_angle, distance_feet, quadrant):
    rad = math.radians(bearing_angle)
    north_comp = math.cos(rad)
    east_comp  = math.sin(rad)
    ns_sign = +1.0 if 'N' in quadrant else -1.0
    ew_sign = +1.0 if 'E' in quadrant else -1.0
    feet_per_deg_lon = FEET_PER_DEG_LAT * math.cos(math.radians(lat))
    delta_lat = ns_sign * north_comp * distance_feet / FEET_PER_DEG_LAT
    delta_lon = ew_sign * east_comp  * distance_feet / feet_per_deg_lon
    return lat + delta_lat, lon + delta_lon


def haversine_miles(lat1, lon1, lat2, lon2):
    R = 3958.8
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlam = math.radians(lon2 - lon1)
    a = math.sin(dphi/2)**2 + math.cos(phi1)*math.cos(phi2)*math.sin(dlam/2)**2
    return R * 2 * math.asin(math.sqrt(a))


def in_bedford(lat, lon):
    return (BEDFORD_BOUNDS['lat_min'] <= lat <= BEDFORD_BOUNDS['lat_max'] and
            BEDFORD_BOUNDS['lon_min'] <= lon <= BEDFORD_BOUNDS['lon_max'])


def sep(title=''):
    print('\n' + '=' * 72)
    if title:
        print(f'  {title}')
    print('=' * 72)


# ─── MAIN ANALYSIS ────────────────────────────────────────────────────────────

def run_analysis():
    words = get_declaration_words()

    sep('GEOGRAPHICAL HYPOTHESIS — Markers as DDMM Bearings')
    print(f'Starting point: {START_LAT}N, {START_LON}W')
    print(f'  (Buford\'s Old Tavern, Montvale, Bedford County, VA)')

    # ── 1. Extracted bearings ─────────────────────────────────────────────────
    sep('1. Bearings extracted from markers (DDMM format)')
    print(f'\n  {"#":<4}{"Pos":<6}{"Marker":<10}{"Deg":<8}{"Min":<6}{"Decimal":<11}{"Next block":<14}{"Chains":<8}{"Feet":<10}{"Miles"}')
    print(f'  {"-"*90}')

    legs = []
    for i, ((pos, marker), block_len) in enumerate(zip(MARKERS_WITH_POS, BLOCK_LENGTHS[1:])):
        d, m, dec = ddmm_to_decimal(marker)
        legs.append((dec, block_len, marker, pos))
        feet = block_len * 66
        miles = feet / 5280
        print(f'  {i+1:<4}{pos:<6}{marker:<10}{d:<8}{m:<6}{dec:<11.4f}{block_len:<14}{block_len:<8}{feet:<10,}{miles:.2f}')

    total_ch = sum(l[1] for l in legs)
    print(f'\n  Total cumulative distance: {total_ch} chains = {total_ch*66/5280:.2f} miles (maximum straight-line)')

    # ── 2. Preamble ───────────────────────────────────────────────────────────
    sep('2. Preamble — First 3 numbers of Cipher 1')
    preamble = chunks[0]['data']
    decoded_pre = decode_numbers(preamble, words)
    print(f'\n  Numbers: {preamble}  →  Decoded letters: "{decoded_pre}"')
    for n in preamble:
        if 1 <= n <= len(words):
            print(f'    No. {n:>4}  →  word #{n}: "{words[n-1]}"  →  initial: {words[n-1][0].upper()}')

    # ── 3. Search for valid routes ────────────────────────────────────────────
    for unit_name, unit_feet in [('chains', 66.0), ('rods', 16.5)]:
        sep(f'3. Valid routes in Bedford County — Distance in {unit_name.upper()}')

        QUADRANTS  = ['NE', 'NW', 'SE', 'SW']
        n_legs     = len(legs)
        total_comb = 4 ** n_legs
        TARGET     = 4.0  # miles (historical figure from the 1885 pamphlet)

        print(f'\n  Unit: 1 {unit_name[:-1]} = {unit_feet} feet')
        print(f'  Combinations evaluated: 4^{n_legs} = {total_comb:,}')
        print(f'  Target: final distance ~{TARGET} miles from Buford\'s Tavern\n')

        valid_routes = []
        for combo in itertools.product(QUADRANTS, repeat=n_legs):
            lat, lon = START_LAT, START_LON
            waypoints = [(lat, lon)]
            ok = True
            for (bearing_dec, dist_unit, marker, pos), quadrant in zip(legs, combo):
                dist_feet = dist_unit * unit_feet
                lat, lon  = move_point(lat, lon, bearing_dec, dist_feet, quadrant)
                waypoints.append((lat, lon))
                if not in_bedford(lat, lon):
                    ok = False
                    break
            if ok:
                fl, flo = waypoints[-1]
                d = haversine_miles(START_LAT, START_LON, fl, flo)
                valid_routes.append({'combo': combo, 'waypoints': waypoints,
                                     'final_lat': fl, 'final_lon': flo, 'dist': d})

        valid_routes.sort(key=lambda r: abs(r['dist'] - TARGET))
        print(f'  Routes within Bedford County: {len(valid_routes)} / {total_comb:,}')

        top = min(8, len(valid_routes))
        print(f'\n  Top {top} closest to {TARGET} miles:\n')
        print(f'  {"Rank":<5}{"Dist (mi)":<12}{"Final Lat":<14}{"Final Lon":<14}{"Quadrants (Leg 1→6)"}')
        print(f'  {"-"*70}')
        for rank, r in enumerate(valid_routes[:top], 1):
            combo_str = ' → '.join(r['combo'])
            print(f'  {rank:<5}{r["dist"]:<12.3f}{r["final_lat"]:<14.6f}{r["final_lon"]:<14.6f}{combo_str}')

        if valid_routes:
            best = valid_routes[0]
            print(f'\n  --- BEST CANDIDATE ({unit_name}) ---')
            print(f'  Final coordinates: {best["final_lat"]:.6f}N, {best["final_lon"]:.6f}W')
            print(f'  Distance to origin: {best["dist"]:.3f} miles')
            print(f'  Quadrants         : {" → ".join(best["combo"])}')
            print(f'\n  Route breakdown:')
            for i, ((bearing_dec, dist_u, marker, pos), q) in enumerate(zip(legs, best['combo'])):
                d, m, _ = ddmm_to_decimal(marker)
                wp = best['waypoints'][i+1]
                print(f'    Leg {i+1}: {q[0]} {d}°{m:02d}\' {q[1]}  '
                      f'{dist_u} {unit_name} ({dist_u*unit_feet/5280:.3f} mi)  '
                      f'→  {wp[0]:.5f}N, {wp[1]:.5f}W')
            gmaps = f'https://www.google.com/maps/search/?api=1&query={best["final_lat"]},{best["final_lon"]}'
            print(f'\n  Google Maps: {gmaps}')

    print('\n')


if __name__ == '__main__':
    run_analysis()
