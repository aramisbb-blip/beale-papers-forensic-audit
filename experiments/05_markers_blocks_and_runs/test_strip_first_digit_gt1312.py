"""
Exhaustive Decryption Test of C1 by Stripping the First Digit from All Numbers > 1312.
Transformation: if x > 1312 -> int(str(x)[1:]).
All 11 affected values map cleanly into the valid range [18..906] within WARD_DOI (1312 words),
producing a continuous sequence of 520 valid indices with no gaps ('?').
"""

import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from _paths import DATA_DIR, PROJECT_ROOT, setup_paths
setup_paths()

import statistics
import string
import time

from data_beale import CIPHER_1, CIPHER_2, CIPHER_3, get_declaration_words
from english_fitness import EnglishFitness
from track2_book_ciphers import load_candidate_corpora
from track3_doi_concordance import build_concordance_ranks
from track5_grille_skip_transposition import BACON_24, rail_fence_decrypt, z_score_length_adjusted
from track6_polyalphabetic_polybius import fast_q_nums, solve_periodic_quadgram
from track8_blindspot_audit import sa_columnar_solve
from track9_prime_hypotheses import sieve_primes
from ward_1885_pamphlet import CIPHER_1_LINES_1885, get_ward_doi_words, tokenize_words

ALPHA = string.ascii_uppercase


def strip_first_if_gt1312(x: int) -> int:
    return int(str(x)[1:]) if x > 1312 else x


def main():
    t0 = time.time()
    ef = EnglishFitness()
    qt = ef.q_table

    ward_w = get_ward_doi_words(use_c2_overrides=True)
    dunlap_w = get_declaration_words()
    nw = len(ward_w)  # 1312

    c1_strip = [strip_first_if_gt1312(x) for x in CIPHER_1]
    marker_positions = [i for i, x in enumerate(CIPHER_1) if x > 1312]

    print("=== 1. TRANSFORMATION OF THE 11 NUMBERS > 1312 (STRIPPING THE 1ST DIGIT) ===")
    for pos in marker_positions:
        orig = CIPHER_1[pos]
        new_v = c1_strip[pos]
        w_str = ward_w[new_v - 1]
        print(f"  pos={pos:3d} | {orig} -> {new_v:3d} | WARD_DOI word='{w_str:<14s}' -> initial='{w_str[0].upper()}'")
    print(f"  Resulting range of C1_STRIP (520 numbers): min={min(c1_strip)}, max={max(c1_strip)} (100% <= 1312)")

    l_ward_1st = "".join(ward_w[x - 1][0].upper() for x in c1_strip)
    l_ward_last = "".join(ward_w[x - 1][-1].upper() for x in c1_strip)
    l_dunlap_1st = "".join(dunlap_w[x - 1][0].upper() for x in c1_strip)

    print(f"\n=== 2. DIRECT LINEAR READING OF THE 520 TRANSFORMED NUMBERS (ON WARD_DOI) ===")
    rep_dir = ef.full_report(l_ward_1st)
    z_dir = z_score_length_adjusted(rep_dir["q_per_char"], 520)
    print(f"  Length={rep_dir['len']} | z_adj={z_dir:+.2f} | q={rep_dir['q_per_char']:.4f} | cov4={rep_dir['cov4_pct']:.2f}% | vowels={rep_dir['vowels_pct']:.1f}%")
    print(f"  Full text (520 letters):")
    for i in range(0, 520, 65):
        print(f"    [{i:3d}-{i+64:3d}]: {l_ward_1st[i:i+65]}")

    top_all = []
    total_evals = 0

    def record(s: str, tag: str):
        nonlocal total_evals
        clean = "".join(c for c in s.upper() if "A" <= c <= "Z")
        if len(clean) < 18:
            return
        total_evals += 1
        q = ef.quadgram_per_char(clean)
        z = z_score_length_adjusted(q, len(clean))
        if len(top_all) < 25 or z > top_all[-1][0]:
            top_all.append((z, q, tag, clean))
            top_all.sort(key=lambda r: r[0], reverse=True)
            if len(top_all) > 25:
                top_all.pop()

    # -------------------------------------------------------------------------
    # A. WARD_DOI & DUNLAP_DOI ATTRIBUTES + CONCORDANCE + MIRROR + OFFSETS
    # -------------------------------------------------------------------------
    for dname, dw in [("WARD", ward_w), ("DUNLAP", dunlap_w)]:
        dn = len(dw)
        record("".join(dw[x - 1][0] for x in c1_strip), f"DOI|{dname}|1st")
        record("".join(dw[x - 1][1] if len(dw[x - 1]) > 1 else dw[x - 1][0] for x in c1_strip), f"DOI|{dname}|2nd")
        record("".join(dw[x - 1][2] if len(dw[x - 1]) > 2 else dw[x - 1][-1] for x in c1_strip), f"DOI|{dname}|3rd")
        record("".join(dw[x - 1][-1] for x in c1_strip), f"DOI|{dname}|last")
        record("".join(dw[x - 1][i % len(dw[x - 1])] for i, x in enumerate(c1_strip)), f"DOI|{dname}|cyc_pos")
        record("".join(dw[dn - x][0] for x in c1_strip), f"DOI|{dname}|mirror_1st")
        for d in range(-25, 26):
            if d != 0:
                record("".join(dw[(x - 1 + d) % dn][0] for x in c1_strip), f"DOI_OFF|{dname}|1st|d={d}")

    rfwd, rrev = build_concordance_ranks(ward_w)
    record("".join(ALPHA[(rfwd[x][1] - 1) % 26] for x in c1_strip), "CONC|fwd_rank_az")
    record("".join(ALPHA[(rfwd[x][0] + rfwd[x][1]) % 26] for x in c1_strip), "CONC|L_plus_r")
    record("".join(ALPHA[(rfwd[x][0] - rfwd[x][1]) % 26] for x in c1_strip), "CONC|L_minus_r")

    # -------------------------------------------------------------------------
    # B. TRANSPOSITION OVER 520 CONTINUOUS LETTERS (NO '?' AT THE 11 MARKERS)
    # -------------------------------------------------------------------------
    dims_520 = [(4, 130), (5, 104), (8, 65), (10, 52), (13, 40), (20, 26), (26, 20), (40, 13), (52, 10), (65, 8), (104, 5), (130, 4)]
    for rows, cols in dims_520:
        grid = [l_ward_1st[r * cols : (r + 1) * cols] for r in range(rows)]
        by_col = "".join(grid[r][c] for c in range(cols) for r in range(rows))
        record(by_col, f"GRID520|{rows}x{cols}|cols")
        record(by_col[::-1], f"GRID520|{rows}x{cols}|cols_REV")
        gb = [row if r % 2 == 0 else row[::-1] for r, row in enumerate(grid)]
        record("".join(gb[r][c] for c in range(cols) for r in range(rows)), f"GRID520|{rows}x{cols}|boustro_cols")
        if cols >= 20:
            for r in range(rows):
                record(grid[r], f"GRID520|{rows}x{cols}|only_row={r}")
        if rows >= 20:
            for c in range(cols):
                record("".join(grid[r][c] for r in range(rows)), f"GRID520|{rows}x{cols}|only_col={c}")

    # Page 21 of the 1885 pamphlet (29 lines with the 11 transformed numbers)
    lines_strip = [[ward_w[strip_first_if_gt1312(x) - 1][0].upper() for x in row] for row in CIPHER_1_LINES_1885]
    for col_i in range(19):
        record("".join(row[col_i] for row in lines_strip if col_i < len(row)), f"PAGE21_STRIP|col={col_i}")
    record("".join(row[-1] for row in lines_strip), "PAGE21_STRIP|last_of_line")
    record("".join(row[i % len(row)] for i, row in enumerate(lines_strip)), "PAGE21_STRIP|main_diag")

    # Columnar SA over the 520-letter streams
    for w in [5, 8, 10, 13, 20, 26]:
        _, _, s_sa1 = sa_columnar_solve(l_ward_1st, w, ef, steps=1000, seed=1312)
        _, _, s_sal = sa_columnar_solve(l_ward_last, w, ef, steps=1000, seed=1312)
        record(s_sa1, f"COL_SA_520|1st|W={w}")
        record(s_sal, f"COL_SA_520|last|W={w}")

    # Skips / Decimation (step 2..26), Rail Fence, and Primes over transformed 520
    for k in range(2, 27):
        for off in range(k):
            sub = l_ward_1st[off::k]
            if len(sub) >= 20:
                record(sub, f"SKIP520|step={k},off={off}")
                record(sub[::-1], f"SKIP520|step={k},off={off}|REV")
    for rails in range(2, 21):
        record(rail_fence_decrypt(l_ward_1st, rails), f"RAILFENCE520|rails={rails}")

    primes, pset, _ = sieve_primes(5000)
    record("".join(l_ward_1st[i - 1] for i in range(1, 521) if i in pset), "PRIMES_STRIP|prime_pos_1based")
    record("".join(ward_w[x - 1][0].upper() for x in c1_strip if x in pset), "PRIMES_STRIP|prime_values")
    record("".join(ward_w[(c1_strip[i] - primes[i] - 1) % nw][0].upper() for i in range(520)), "PRIMES_STRIP|C1_strip-primes")
    record("".join(ward_w[(c1_strip[i] + primes[i] - 1) % nw][0].upper() for i in range(520)), "PRIMES_STRIP|C1_strip+primes")

    # Baconian 520 / 5 = 104 letters
    med = statistics.median(c1_strip)
    for bname, bits in [
        ("even", [x % 2 == 0 for x in c1_strip]),
        ("ge_med", [x >= med for x in c1_strip]),
        ("rising", [c1_strip[i] >= c1_strip[i - 1] if i > 0 else False for i in range(520)]),
        ("vowel", [l_ward_1st[i] in "AEIOU" for i in range(520)]),
    ]:
        for inv in (False, True):
            bv = [not b if inv else b for b in bits]
            vals = [(bv[i] << 4) | (bv[i + 1] << 3) | (bv[i + 2] << 2) | (bv[i + 3] << 1) | bv[i + 4] for i in range(0, 520, 5)]
            record("".join(ALPHA[v % 26] for v in vals), f"BACON_STRIP|{bname}|inv={int(inv)}")

    # -------------------------------------------------------------------------
    # C. TWO-STAGE NUMERICAL-SPACE OPERATIONS ON C1_STRIP
    # -------------------------------------------------------------------------
    record("".join(ward_w[(c1_strip[i] - c1_strip[i - 1] - 1) % nw][0] for i in range(1, 520)), "NUM2|diff_mod")
    record("".join(ward_w[(c1_strip[i] + c1_strip[i - 1] - 1) % nw][0] for i in range(1, 520)), "NUM2|sum_mod")
    for oname, other in [("C2", CIPHER_2), ("C3", CIPHER_3)]:
        for sh in range(-15, 16):
            record("".join(ward_w[(c1_strip[i] - other[(i + sh) % len(other)] - 1) % nw][0] for i in range(520)), f"CROSS_STRIP|C1-{oname}|sh={sh}")
            record("".join(ward_w[(c1_strip[i] + other[(i + sh) % len(other)] - 1) % nw][0] for i in range(520)), f"CROSS_STRIP|C1+{oname}|sh={sh}")

    # Use the already-stripped marker value as the shift for the following block!
    cur_shift = 0
    seq_sub_m = []
    seq_add_m = []
    m_set = set(marker_positions)
    for i, x in enumerate(c1_strip):
        if i in m_set:
            cur_shift = x
        else:
            seq_sub_m.append(ward_w[(x - cur_shift - 1) % nw][0])
            seq_add_m.append(ward_w[(x + cur_shift - 1) % nw][0])
    record("".join(seq_sub_m), "BLOCK_SHIFT|sub_stripped_marker")
    record("".join(seq_add_m), "BLOCK_SHIFT|add_stripped_marker")

    # -------------------------------------------------------------------------
    # D. HISTORICAL BOOKS (>= 1300 WORDS WITHOUT MODULO!), AFFINE, AUTOKEY, VIGENÈRE & RUNNING-KEY
    # -------------------------------------------------------------------------
    c_nums = [ord(c) - 65 for c in l_ward_1st]
    c80 = c_nums[:80]

    # Affine ciphers on L_WARD_520
    for a in [1, 3, 5, 7, 9, 11, 15, 17, 19, 21, 23, 25]:
        for b in range(26):
            p = [(a * x + b) % 26 for x in c_nums]
            record("".join(ALPHA[x] for x in p), f"AFFINE_520|a={a},b={b}")

    # Quadgram Vigenère / Beaufort (p = 2..15, continuous and with reset after the 11 markers)
    reset_pts = [0] + [p + 1 for p in marker_positions if p + 1 < 520]
    for p in range(2, 16):
        for beau in (False, True):
            mname = "Beau" if beau else "Vig"
            _, k1, s1 = solve_periodic_quadgram(c_nums, p, qt, beaufort=beau, block_starts=None, restarts=2)
            _, k2, s2 = solve_periodic_quadgram(c_nums, p, qt, beaufort=beau, block_starts=reset_pts, restarts=2)
            record(s1, f"VIG_QUAD_520|{mname}|cont|p={p}|k={k1}")
            record(s2, f"VIG_QUAD_520|{mname}|reset11|p={p}|k={k2}")

    # Exhaustive Autokey primers 1..3 (4 modes = 73,112 keys) over the 520 gapless letters
    primers = [[a] for a in range(26)] + [[a, b] for a in range(26) for b in range(26)] + [
        [a, b, c] for a in range(26) for b in range(26) for c in range(26)
    ]
    for pr in primers:
        plen = len(pr)
        p80 = [0] * 80
        for i in range(80):
            kv = pr[i] if i < plen else p80[i - plen]
            p80[i] = (c80[i] - kv) % 26
        total_evals += 1
        if fast_q_nums(p80, qt) > -5.55:
            pf = [0] * 520
            for i, cv in enumerate(c_nums):
                kv = pr[i] if i < plen else pf[i - plen]
                pf[i] = (cv - kv) % 26
            record("".join(ALPHA[x] for x in pf), f"AUTOKEY520|PT_VIG|pr={''.join(ALPHA[x] for x in pr)}")

        for i in range(80):
            kv = pr[i] if i < plen else p80[i - plen]
            p80[i] = (kv - c80[i]) % 26
        total_evals += 1
        if fast_q_nums(p80, qt) > -5.55:
            pf = [0] * 520
            for i, cv in enumerate(c_nums):
                kv = pr[i] if i < plen else pf[i - plen]
                pf[i] = (kv - cv) % 26
            record("".join(ALPHA[x] for x in pf), f"AUTOKEY520|PT_BEAU|pr={''.join(ALPHA[x] for x in pr)}")

        for i in range(80):
            kv = pr[i] if i < plen else c80[i - plen]
            p80[i] = (c80[i] - kv) % 26
        total_evals += 1
        if fast_q_nums(p80, qt) > -5.55:
            pf = [(c_nums[i] - (pr[i] if i < plen else c_nums[i - plen])) % 26 for i in range(520)]
            record("".join(ALPHA[x] for x in pf), f"AUTOKEY520|CT_VIG|pr={''.join(ALPHA[x] for x in pr)}")

        for i in range(80):
            kv = pr[i] if i < plen else c80[i - plen]
            p80[i] = (kv - c80[i]) % 26
        total_evals += 1
        if fast_q_nums(p80, qt) > -5.55:
            pf = [((pr[i] if i < plen else c_nums[i - plen]) - c_nums[i]) % 26 for i in range(520)]
            record("".join(ALPHA[x] for x in pf), f"AUTOKEY520|CT_BEAU|pr={''.join(ALPHA[x] for x in pr)}")

    # Key books (>= 1300 words cover C1_STRIP 100% without modulo!) + letter-by-letter Running-Key
    corpora = load_candidate_corpora()
    for bname, raw in corpora.items():
        bw = tokenize_words(raw)
        if len(bw) >= 1300:
            for rname, fn in [("1st", lambda w: w[0]), ("last", lambda w: w[-1])]:
                for off in range(0, min(20, len(bw) - 1300 + 1)):
                    record("".join(fn(bw[x - 1 + off]).upper() for x in c1_strip), f"BOOK_STRIP|{bname}|{rname}|off={off}")

        k_stream = [ord(c) - 65 for c in raw.upper() if "A" <= c <= "Z"][:30000]
        if len(k_stream) >= 520:
            for off in range(0, len(k_stream) - 520 + 1):
                pv80 = [(c80[i] - k_stream[off + i]) % 26 for i in range(80)]
                pb80 = [(k_stream[off + i] - c80[i]) % 26 for i in range(80)]
                total_evals += 2
                if fast_q_nums(pv80, qt) > -5.50:
                    pf = [(c_nums[i] - k_stream[off + i]) % 26 for i in range(520)]
                    record("".join(ALPHA[x] for x in pf), f"RUNKEY520_VIG|{bname}|off={off}")
                if fast_q_nums(pb80, qt) > -5.50:
                    pf = [(k_stream[off + i] - c_nums[i]) % 26 for i in range(520)]
                    record("".join(ALPHA[x] for x in pf), f"RUNKEY520_BEAU|{bname}|off={off}")

    dt = time.time() - t0
    print(f"\n=== 3. SWEEP SUMMARY ({total_evals:,} TESTS IN {dt:.2f}s) ===")
    print("Real English reference (C2): z = +30.0, q = -4.3268, cov4 = 75.30% | Real discovery threshold: z_adj > +10.0\n")
    print("TOP 12 GLOBAL CANDIDATES ON C1 WITH 1ST DIGIT STRIPPED FOR >1312:")
    for rank, (z, q, tag, txt) in enumerate(top_all[:12], 1):
        cov4, w4 = ef.dp_word_segmentation(txt)
        print(f"  #{rank:02d} | len={len(txt):3d} | z_adj={z:+5.2f} | q={q:.4f} | cov4={cov4:5.2f}% | {tag}")
        print(f"       words4={w4[:8]} | sample={txt[:78]}")


if __name__ == "__main__":
    main()
