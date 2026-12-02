"""
Joint Execution of Fronts 1, 3, and 4 on Beale Cipher 1:
- FRONT 1: Variable-skip steganography (Chain-Skip guided by C2, DOI, Beale Letters,
  self-skip by value/digits), Spiral readings (8 orientations), and Knight's Tour
  over exact grids of 520, 510, and the 29 lines of page 21 (1885).
- FRONT 3: American Civil War Virginia Ciphers (1861-1865): Vigenère and Beaufort
  with keyword-mixed alphabets (Confederate Keyed Vigenère), Bifid Cipher (5x5),
  and alternating Route Cipher.
- FRONT 4: Physical tracking of the author's "eye-scan path" across pages 17, 18, 19, and 20
  of the original 1885 pamphlet (page transitions, proximity to printed markers (10*k),
  and sharp drop-off after the last printed marker '(816)' on page 19).
"""

import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from _paths import DATA_DIR, PROJECT_ROOT, setup_paths
setup_paths()

import random
import statistics
import string
import time
from collections import Counter

from data_beale import CIPHER_1, CIPHER_2, CIPHER_3
from english_fitness import EnglishFitness
from test_strip_first_digit_gt1312 import strip_first_if_gt1312
from track5_grille_skip_transposition import z_score_length_adjusted
from ward_1885_pamphlet import (
    BEALE_LETTER_JAN_4_1822,
    BEALE_LETTER_MAY_9_1822,
    CIPHER_1_LINES_1885,
    get_ward_doi_words,
    tokenize_words,
)

ALPHA = string.ascii_uppercase


def spiral_read(grid: list[str], clockwise: bool = True) -> str:
    rows = len(grid)
    cols = len(grid[0])
    top, bottom, left, right = 0, rows - 1, 0, cols - 1
    out = []
    while top <= bottom and left <= right:
        if clockwise:
            for c in range(left, right + 1):
                out.append(grid[top][c])
            top += 1
            for r in range(top, bottom + 1):
                out.append(grid[r][right])
            right -= 1
            if top <= bottom:
                for c in range(right, left - 1, -1):
                    out.append(grid[bottom][c])
                bottom -= 1
            if left <= right:
                for r in range(bottom, top - 1, -1):
                    out.append(grid[r][left])
                left += 1
        else:
            for r in range(top, bottom + 1):
                out.append(grid[r][left])
            left += 1
            for c in range(left, right + 1):
                out.append(grid[bottom][c])
            bottom -= 1
            if left <= right:
                for r in range(bottom, top - 1, -1):
                    out.append(grid[r][right])
                right -= 1
            if top <= bottom:
                for c in range(right, left - 1, -1):
                    out.append(grid[top][c])
                top += 1
    return "".join(out)


def keyed_alphabet(keyword: str, drop_j: bool = False) -> str:
    seen = []
    base = ALPHA.replace("J", "") if drop_j else ALPHA
    kw = keyword.upper().replace("J", "I") if drop_j else keyword.upper()
    for ch in kw + base:
        if ch in base and ch not in seen:
            seen.append(ch)
    return "".join(seen)


def bifid_decrypt(text: str, poly_alpha: str, period: int) -> str:
    t = text.upper().replace("J", "I")
    pos = {ch: (i // 5, i % 5) for i, ch in enumerate(poly_alpha)}
    n = len(t)
    out = []
    for start in range(0, n, period):
        blk = [c for c in t[start : start + period] if c in pos]
        m = len(blk)
        if m == 0:
            continue
        coords = []
        for c in blk:
            r, col = pos[c]
            coords.extend([r, col])
        rows = coords[:m]
        cols = coords[m:]
        for r, col in zip(rows, cols):
            out.append(poly_alpha[r * 5 + col])
    return "".join(out)


def run_front_1(ef: EnglishFitness, ward_w: list[str]):
    print("================================================================================")
    print(" FRONT 1: VARIABLE SKIP (CHAIN-SKIP), SPIRALS, AND KNIGHT'S TOUR")
    print("================================================================================")
    nw = len(ward_w)
    l_520 = "".join(ward_w[(x - 1) % nw][0].upper() for x in CIPHER_1)
    l_509 = "".join(ward_w[x - 1][0].upper() for x in CIPHER_1 if x <= nw)
    l_510 = "".join(ward_w[(x - 1) % nw][0].upper() for x in CIPHER_1 if x <= 1320)
    l_strip = "".join(ward_w[strip_first_if_gt1312(x) - 1][0].upper() for x in CIPHER_1)

    top_f1 = []
    cnt_f1 = 0

    def rec(s: str, tag: str):
        nonlocal cnt_f1
        if len(s) < 20:
            return
        cnt_f1 += 1
        q = ef.quadgram_per_char(s)
        z = z_score_length_adjusted(q, len(s))
        if len(top_f1) < 12 or z > top_f1[-1][0]:
            top_f1.append((z, q, tag, s))
            top_f1.sort(key=lambda r: r[0], reverse=True)
            if len(top_f1) > 12:
                top_f1.pop()

    # 1A. Chain-skip guided by word lengths and digits
    c2_words_len = [len(ward_w[x - 1]) for x in CIPHER_2]
    doi_words_len = [len(w) for w in ward_w]
    b4_words_len = [len(w) for w in tokenize_words(BEALE_LETTER_JAN_4_1822)]
    b9_words_len = [len(w) for w in tokenize_words(BEALE_LETTER_MAY_9_1822)]
    c2_digits = [int(d) for x in CIPHER_2 for d in str(x) if d != "0"]
    c3_digits = [int(d) for x in CIPHER_3 for d in str(x) if d != "0"]
    m_digits = [int(d) for x in CIPHER_1 if x > 1312 for d in str(x) if d != "0"]

    step_guides = {
        "C2_doi_wordlen": c2_words_len,
        "WARD_DOI_wordlen": doi_words_len,
        "BealeJan4_wordlen": b4_words_len,
        "BealeMay9_wordlen": b9_words_len,
        "C2_digits": c2_digits,
        "C3_digits": c3_digits,
        "Marker_digits": m_digits,
    }
    for sname, st in [("L520", l_520), ("L509", l_509), ("L510", l_510), ("LSTRIP", l_strip)]:
        n = len(st)
        for gname, steps in step_guides.items():
            for start in range(0, 15):
                idx = start
                k = 0
                out = []
                while idx < n and k < 300:
                    out.append(st[idx])
                    idx += steps[k % len(steps)]
                    k += 1
                s_ext = "".join(out)
                rec(s_ext, f"CHAINSKIP|{sname}|{gname}|s={start}")
                rec(s_ext[::-1], f"CHAINSKIP|{sname}|{gname}|s={start}|REV")

        # Self-chain: C1's own number determines the next jump
        src_nums = CIPHER_1 if len(st) == 520 else [x for x in CIPHER_1 if x <= 1320][: len(st)]
        for mod_m in [5, 7, 8, 9, 10, 12, 13, 16]:
            for start in range(0, 15):
                idx = start
                out = []
                while idx < n:
                    out.append(st[idx])
                    idx += (src_nums[idx] % mod_m) + 1
                rec("".join(out), f"SELFCHAIN|{sname}|mod{mod_m}+1|s={start}")

        # Triangular positions k*(k+1)//2
        tri = "".join(st[(k * (k + 1)) // 2] for k in range(40) if (k * (k + 1)) // 2 < n)
        rec(tri, f"TRIANGULAR|{sname}")

    # 1B. Spirals (8 orientations: 4 corner rotations x clockwise/counterclockwise + inside->outside)
    for sname, st, dims in [
        ("L520", l_520, [(8, 65), (10, 52), (13, 40), (20, 26), (26, 20), (40, 13), (52, 10), (65, 8)]),
        ("LSTRIP", l_strip, [(10, 52), (13, 40), (20, 26), (26, 20), (40, 13)]),
        ("L510", l_510, [(10, 51), (15, 34), (17, 30), (30, 17), (34, 15), (51, 10)]),
    ]:
        for rows, cols in dims:
            base_g = [st[r * cols : (r + 1) * cols] for r in range(rows)]
            variants_g = [
                ("TL", base_g),
                ("TR", [row[::-1] for row in base_g]),
                ("BL", base_g[::-1]),
                ("BR", [row[::-1] for row in base_g[::-1]]),
            ]
            for corner, g in variants_g:
                for cw in (True, False):
                    sp = spiral_read(g, clockwise=cw)
                    rec(sp, f"SPIRAL|{sname}|{rows}x{cols}|{corner}|cw={int(cw)}")
                    rec(sp[::-1], f"SPIRAL_INOUT|{sname}|{rows}x{cols}|{corner}|cw={int(cw)}")

    # 1C. Knight's Tour and toroidal vectors (dr, dc)
    knight_vecs = [(1, 2), (2, 1), (-1, 2), (2, -1), (1, 3), (3, 1), (2, 3), (3, 2)]
    for sname, st, dims in [
        ("L520", l_520, [(20, 26), (26, 20), (13, 40), (40, 13)]),
        ("L510", l_510, [(17, 30), (30, 17), (15, 34), (34, 15)]),
    ]:
        for rows, cols in dims:
            g = [st[r * cols : (r + 1) * cols] for r in range(rows)]
            for dr, dc in knight_vecs:
                for c0 in range(min(cols, 13)):
                    visited = set()
                    r, c = 0, c0
                    out = []
                    while (r, c) not in visited and len(out) < rows * cols:
                        visited.add((r, c))
                        out.append(g[r][c])
                        r = (r + dr) % rows
                        c = (c + dc) % cols
                    rec("".join(out), f"KNIGHT|{sname}|{rows}x{cols}|vec=({dr},{dc}),c0={c0}")

    # 1D. The exact 29 lines printed on page 21 of 1885 (CIPHER_1_LINES_1885)
    for map_tag, mapper in [
        ("P21_MOD", lambda x: ward_w[(x - 1) % nw][0].upper()),
        ("P21_STRIP", lambda x: ward_w[strip_first_if_gt1312(x) - 1][0].upper()),
    ]:
        line_strs = ["".join(mapper(x) for x in row) for row in CIPHER_1_LINES_1885]
        # Rectangular crop of the first 16 columns of the 29 lines (29x16 = 464)
        min_c = min(len(r) for r in line_strs)
        rect16 = [r[:min_c] for r in line_strs]
        for corner, g in [
            ("TL", rect16),
            ("TR", [r[::-1] for r in rect16]),
            ("BL", rect16[::-1]),
            ("BR", [r[::-1] for r in rect16[::-1]]),
        ]:
            for cw in (True, False):
                sp = spiral_read(g, clockwise=cw)
                rec(sp, f"P21_SPIRAL|{map_tag}|29x{min_c}|{corner}|cw={int(cw)}")
                rec(sp[::-1], f"P21_SPIRAL_INOUT|{map_tag}|29x{min_c}|{corner}|cw={int(cw)}")
        # Ragged column reading (respecting true length of each printed line) and boustrophedon
        max_c = max(len(r) for r in line_strs)
        cols_rag = "".join(line_strs[r][c] for c in range(max_c) for r in range(len(line_strs)) if c < len(line_strs[r]))
        cols_bou = "".join(
            line_strs[r][c]
            for c in range(max_c)
            for r in (range(len(line_strs)) if c % 2 == 0 else range(len(line_strs) - 1, -1, -1))
            if c < len(line_strs[r])
        )
        rec(cols_rag, f"P21_COLS_RAGGED|{map_tag}")
        rec(cols_bou, f"P21_COLS_BOUSTRO|{map_tag}")
        # Toroidal Knight's Tour over 29x16
        for dr, dc in knight_vecs:
            for c0 in range(min_c):
                visited = set()
                r, c = 0, c0
                out = []
                while (r, c) not in visited and len(out) < 29 * min_c:
                    visited.add((r, c))
                    out.append(rect16[r][c])
                    r = (r + dr) % 29
                    c = (c + dc) % min_c
                rec("".join(out), f"P21_KNIGHT|{map_tag}|29x{min_c}|vec=({dr},{dc}),c0={c0}")

    print(f"  Evaluated {cnt_f1:,} extractions in Front 1 (true finding threshold: z_adj > +10.0).")
    for rk, (z, q, tag, txt) in enumerate(top_f1[:6], 1):
        cov4, w4 = ef.dp_word_segmentation(txt)
        print(f"    #{rk} | len={len(txt):3d} | z_adj={z:+5.2f} | q={q:.4f} | cov4={cov4:5.1f}% | {tag}")
        print(f"         words4={w4[:6]} | sample={txt[:70]}")


def run_front_3(ef: EnglishFitness, ward_w: list[str]):
    print("\n================================================================================")
    print(" FRONT 3: CIVIL WAR CIPHERS (MIXED ALPHABET, BIFID, AND ROUTE)")
    print("================================================================================")
    nw = len(ward_w)
    l_509 = "".join(ward_w[x - 1][0].upper() for x in CIPHER_1 if x <= nw)
    l_strip = "".join(ward_w[strip_first_if_gt1312(x) - 1][0].upper() for x in CIPHER_1)

    alpha_keywords = [
        "PLAIN", "THOMASBEALE", "ROBERTMORRISS", "JAMESBWARD", "VIRGINIA",
        "CONFEDERATE", "RICHMOND", "LYNCHBURG", "BEDFORD", "BUFORDS",
        "JEFFERSON", "WASHINGTON", "MARSHALLLODGE", "INDEPENDENCE", "DECLARATION",
        "SANTAFE", "STLOUIS",
    ]
    vig_keys = [
        "BEALE", "THOMASBEALE", "MORRISS", "WARD", "BUFORD", "BEDFORD",
        "VIRGINIA", "RICHMOND", "LYNCHBURG", "JEFFERSON", "LIBERTY",
        "TREASURE", "VAULT", "CONFEDERATE", "VICTORY", "COMPLETE",
        "MASON", "HIRAM", "SOLOMON", "MARSHALL",
    ]

    top_f3 = []
    cnt_f3 = 0

    def rec3(s: str, tag: str):
        nonlocal cnt_f3
        cnt_f3 += 1
        q = ef.quadgram_per_char(s)
        z = z_score_length_adjusted(q, len(s))
        if len(top_f3) < 10 or z > top_f3[-1][0]:
            top_f3.append((z, q, tag, s))
            top_f3.sort(key=lambda r: r[0], reverse=True)
            if len(top_f3) > 10:
                top_f3.pop()

    # 3A. Keyed-Alphabet Vigenère & Beaufort (Confederate standard)
    for sname, st in [("L509", l_509), ("LSTRIP520", l_strip)]:
        for akw in alpha_keywords:
            k_alpha = ALPHA if akw == "PLAIN" else keyed_alphabet(akw, drop_j=False)
            idx_map = {ch: i for i, ch in enumerate(k_alpha)}
            c_idx = [idx_map[c] for c in st]
            for vkw in vig_keys:
                kv = [idx_map[c] for c in vkw]
                kl = len(kv)
                p_vig = "".join(k_alpha[(c_idx[i] - kv[i % kl]) % 26] for i in range(len(c_idx)))
                p_bea = "".join(k_alpha[(kv[i % kl] - c_idx[i]) % 26] for i in range(len(c_idx)))
                rec3(p_vig, f"KEYED_VIG|{sname}|alpha={akw}|key={vkw}")
                rec3(p_bea, f"KEYED_BEAU|{sname}|alpha={akw}|key={vkw}")

    # 3B. Bifid Cipher (5x5 with mixed key, classical periods)
    for sname, st in [("L509", l_509), ("LSTRIP520", l_strip)]:
        for akw in alpha_keywords:
            poly = keyed_alphabet("" if akw == "PLAIN" else akw, drop_j=True)
            for per in [5, 6, 7, 8, 10, 13, 20, len(st)]:
                rec3(bifid_decrypt(st, poly, per), f"BIFID|{sname}|poly={akw}|per={per}")

    # 3C. Alternating vertical Route Cipher (Union style: top-down / bottom-up columns)
    for sname, st, dims in [
        ("L520_STRIP", l_strip, [(10, 52), (13, 40), (20, 26), (26, 20), (40, 13), (52, 10)]),
    ]:
        for rows, cols in dims:
            # Fill by columns alternating vertical direction and read by rows
            grid = [[""] * cols for _ in range(rows)]
            pos = 0
            for c in range(cols):
                r_iter = range(rows) if c % 2 == 0 else range(rows - 1, -1, -1)
                for r in r_iter:
                    grid[r][c] = st[pos]
                    pos += 1
            by_row = "".join("".join(row) for row in grid)
            rec3(by_row, f"UNION_ROUTE|{rows}x{cols}|snake_cols_read_rows")
            rec3(by_row[::-1], f"UNION_ROUTE|{rows}x{cols}|snake_cols_read_rows_REV")

    print(f"  Evaluated {cnt_f3:,} Civil War / Bifid / Route variants in Front 3.")
    for rk, (z, q, tag, txt) in enumerate(top_f3[:6], 1):
        cov4, w4 = ef.dp_word_segmentation(txt)
        print(f"    #{rk} | len={len(txt):3d} | z_adj={z:+5.2f} | q={q:.4f} | cov4={cov4:5.1f}% | {tag}")
        print(f"         words4={w4[:6]} | sample={txt[:70]}")


def run_front_4(ward_w: list[str]):
    print("\n================================================================================")
    print(" FRONT 4: PHYSICAL TRACKING OF EYE-SCAN PATH ACROSS PAGES 17-20 (1885)")
    print("================================================================================")
    # Exact boundaries verified in TheBealePapers.pdf:
    # p. 17: words 1..306 ("When..." to "...present King of")
    # p. 18: words 307..756 ("Great Britain..." to "...pretended offences ;")
    # p. 19: words 757..1271 ("For abolishing..." to "...levy war, conclude")
    #        -> CRUCIAL NOTE: Printed markers '(10)...(816)' END at word 816 on p. 19!
    #           From word 817 to 1312 there are NO printed numbers in the pamphlet.
    # p. 20: words 1272..1312 ("peace, contract..." to "...sacred honor.")

    def page_of(n: int) -> int:
        if n <= 306:
            return 17
        if n <= 756:
            return 18
        if n <= 1271:
            return 19
        return 20

    rng = random.Random(1885)
    for name, raw_c in [("C1 (<=1312)", [x for x in CIPHER_1 if x <= 1312]), ("C2 (real)", CIPHER_2), ("C3", CIPHER_3)]:
        pages = [page_of(x) for x in raw_c]
        pcnt = Counter(pages)
        same_page = sum(1 for i in range(1, len(pages)) if pages[i] == pages[i - 1])
        same_pct = 100.0 * same_page / (len(pages) - 1)

        # Monte Carlo permutation to measure spatial clustering by page
        shuf = list(pages)
        mc_same = []
        for _ in range(5000):
            rng.shuffle(shuf)
            mc_same.append(100.0 * sum(1 for i in range(1, len(shuf)) if shuf[i] == shuf[i - 1]) / (len(shuf) - 1))
        z_page = (same_pct - statistics.mean(mc_same)) / statistics.stdev(mc_same)

        # Comparison BEFORE vs AFTER word 816 (where Ward's printed markers end!)
        le_816 = sum(1 for x in raw_c if x <= 816)
        gt_816 = sum(1 for x in raw_c if x > 816)

        # Bias relative to parenthesized '(10*k)' in the numbered span 1..816:
        # minimum distance to nearest multiple of 10: min(x % 10, 10 - (x % 10)) -> 0, 1, 2, 3, 4, 5
        in_816 = [x for x in raw_c if x <= 816]
        dist_to_10 = [min(x % 10, (10 - x % 10) % 10) for x in in_816]
        near_marker_pct = 100.0 * sum(1 for d in dist_to_10 if d <= 1) / len(in_816)  # uniform expectation = 30.0% (residues 9, 0, 1)

        print(f"\n  [{name}] (N={len(raw_c)}):")
        print(
            f"    Pamphlet page distribution: "
            f"p.17={100*pcnt[17]/len(raw_c):.1f}%, p.18={100*pcnt[18]/len(raw_c):.1f}%, "
            f"p.19={100*pcnt[19]/len(raw_c):.1f}%, p.20={100*pcnt[20]/len(raw_c):.1f}%"
        )
        print(
            f"    Same-page persistence (page[i]==page[i-1]): {same_pct:.2f}% "
            f"(random expected={statistics.mean(mc_same):.2f}%, z={z_page:+.2f})"
        )
        print(
            f"    Usage of NUMBERED zone (1..816, 62.2% of DOI) vs UNNUMBERED (817..1312, 37.8% of DOI): "
            f"<=816: {le_816} ({100*le_816/len(raw_c):.1f}%) | >816: {gt_816} ({100*gt_816/len(raw_c):.1f}%)"
        )
        print(
            f"    Adjacent to a printed marker '(10*k)' (residues 9, 0, or 1; random=30.0%): {near_marker_pct:.1f}% "
            f"| residues mod 10 in [1..816]: {[sum(1 for x in in_816 if x%10==r) for r in range(10)]}"
        )


if __name__ == "__main__":
    ef = EnglishFitness()
    ward_w = get_ward_doi_words(use_c2_overrides=True)
    run_front_1(ef, ward_w)
    run_front_3(ef, ward_w)
    run_front_4(ward_w)
