"""
Track 5: Manual Steganography, Skip/Null Ciphers, Printed Line Layout (1885),
Exact Grids (520 = 20x26, 13x40, 10x52, 8x65...), Marker Extraction, and Francis Bacon's
Biliteral Cipher (520 / 5 = 104 letters).

Evaluates both full sequences and regular sub-extractions (capable of isolating a real
short message hidden among null padding such as AAABBCDEFFI / ABCDEFGHIIJKLMMNO), adjusting
the z-score by exact length to avoid false positives on short strings.
"""

import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from _paths import DATA_DIR, PROJECT_ROOT, setup_paths
setup_paths()

import math
import statistics
import string

from data_beale import CIPHER_1
from english_fitness import EnglishFitness
from ward_1885_pamphlet import CIPHER_1_LINES_1885, get_ward_doi_words

ALPHA26 = string.ascii_uppercase
# Classical 24-letter Francis Bacon alphabet (I=J, U=V) and full 26-letter variant
BACON_24 = [
    "A", "B", "C", "D", "E", "F", "G", "H", "I", "K", "L", "M",
    "N", "O", "P", "Q", "R", "S", "T", "U", "W", "X", "Y", "Z",
]


def z_score_length_adjusted(q: float, length: int, q_mean: float = -6.3100, q_sd_509: float = 0.0661) -> float:
    if length < 15:
        return -99.0
    sd_len = q_sd_509 * math.sqrt(506.0 / max(1, length - 3))
    return (q - q_mean) / sd_len


def rail_fence_decrypt(cipher: str, rails: int) -> str:
    n = len(cipher)
    fence = [[None] * n for _ in range(rails)]
    rail = 0
    direction = 1
    for i in range(n):
        fence[rail][i] = "*"
        rail += direction
        if rail == 0 or rail == rails - 1:
            direction = -direction
    idx = 0
    for r in range(rails):
        for c in range(n):
            if fence[r][c] == "*" and idx < n:
                fence[r][c] = cipher[idx]
                idx += 1
    out = []
    rail = 0
    direction = 1
    for i in range(n):
        out.append(fence[rail][i])
        rail += direction
        if rail == 0 or rail == rails - 1:
            direction = -direction
    return "".join(out)


def main():
    ef = EnglishFitness()
    words = get_ward_doi_words(use_c2_overrides=True)
    nw = len(words)

    # Base streams over WARD_DOI:
    # A) 520 letters (modulo 1312 on the 11 markers)
    l_520 = "".join(words[(x - 1) % nw][0].upper() for x in CIPHER_1)
    # B) 509 letters (omitting the 11 numbers > 1312)
    l_509 = "".join(words[x - 1][0].upper() for x in CIPHER_1 if x <= nw)
    # C) 501 letters (omitting the 19 numbers >= 1000)
    l_501 = "".join(words[x - 1][0].upper() for x in CIPHER_1 if x < 1000)

    candidates = []
    total = 0

    def check(s: str, tag: str):
        nonlocal total
        if len(s) < 18:
            return
        total += 1
        q = ef.quadgram_per_char(s)
        z = z_score_length_adjusted(q, len(s))
        if len(candidates) < 30 or z > candidates[-1][0]:
            candidates.append((z, q, tag, s))
            candidates.sort(key=lambda r: r[0], reverse=True)
            if len(candidates) > 30:
                candidates.pop()
        # Also test reversal of the extracted string
        sr = s[::-1]
        total += 1
        qr = ef.quadgram_per_char(sr)
        zr = z_score_length_adjusted(qr, len(sr))
        if len(candidates) < 30 or zr > candidates[-1][0]:
            candidates.append((zr, qr, tag + "|REV", sr))
            candidates.sort(key=lambda r: r[0], reverse=True)
            if len(candidates) > 30:
                candidates.pop()

    # 1. Skip / Decimation ciphers (Skip / Null cipher): every k-th letter (k=2..26)
    for sname, stream in [("L520", l_520), ("L509", l_509), ("L501", l_501)]:
        for k in range(2, 27):
            for off in range(k):
                sub = stream[off::k]
                if len(sub) >= 20:
                    check(sub, f"SKIP|{sname}|step={k},off={off}")

    # 2. Exact printed layout on Page 21 of 1885 (29 lines)
    lines_let = [
        [words[(x - 1) % nw][0].upper() for x in row]
        for row in CIPHER_1_LINES_1885
    ]
    for col_idx in range(19):
        col_str = "".join(row[col_idx] for row in lines_let if col_idx < len(row))
        check(col_str, f"PAGE21_1885|col={col_idx}")
    last_of_line = "".join(row[-1] for row in lines_let)
    diag_p21 = "".join(row[i % len(row)] for i, row in enumerate(lines_let))
    anti_p21 = "".join(row[-(i % len(row)) - 1] for i, row in enumerate(lines_let))
    boustro_p21 = "".join("".join(row if i % 2 == 0 else reversed(row)) for i, row in enumerate(lines_let))
    check(last_of_line, "PAGE21_1885|last_of_each_line")
    check(diag_p21, "PAGE21_1885|main_diagonal")
    check(anti_p21, "PAGE21_1885|anti_diagonal")
    check(boustro_p21, "PAGE21_1885|boustrophedon_full")

    # 3. Exact 520 grids (divisors of 520) and Rail Fence
    grid_dims_520 = [(4, 130), (5, 104), (8, 65), (10, 52), (13, 40), (20, 26), (26, 20), (40, 13), (52, 10), (65, 8), (104, 5), (130, 4)]
    for rows, cols in grid_dims_520:
        grid = [l_520[r * cols : (r + 1) * cols] for r in range(rows)]
        # Normal and boustrophedon column reading
        by_col = "".join(grid[r][c] for c in range(cols) for r in range(rows))
        check(by_col, f"GRID_{rows}x{cols}|read_cols")

        grid_boustro = [row if r % 2 == 0 else row[::-1] for r, row in enumerate(grid)]
        by_col_b = "".join(grid_boustro[r][c] for c in range(cols) for r in range(rows))
        check(by_col_b, f"GRID_{rows}x{cols}|boustro_then_cols")

        # Individual rows and columns (>= 20 chars) in case a single row/column carries the message
        if cols >= 20:
            for r in range(rows):
                check(grid[r], f"GRID_{rows}x{cols}|only_row={r}")
        if rows >= 20:
            for c in range(cols):
                col_s = "".join(grid[r][c] for r in range(rows))
                check(col_s, f"GRID_{rows}x{cols}|only_col={c}")
        # Cyclic main diagonals
        if rows >= 20 or cols >= 20:
            diag1 = "".join(grid[i % rows][i % cols] for i in range(max(rows, cols)))
            check(diag1, f"GRID_{rows}x{cols}|diag_wrap")

    for sname, stream in [("L520", l_520), ("L509", l_509)]:
        for rails in range(2, 21):
            check(rail_fence_decrypt(stream, rails), f"RAILFENCE|{sname}|rails={rails}")

    # 4. Francis Bacon's Biliteral Cipher (520 / 5 = 104 letters)
    med = statistics.median(CIPHER_1)
    binary_rules = {
        "parity_even1": [x % 2 == 0 for x in CIPHER_1],
        "ge_median": [x >= med for x in CIPHER_1],
        "ge_100": [x >= 100 for x in CIPHER_1],
        "rising_step": [CIPHER_1[i] >= CIPHER_1[i - 1] if i > 0 else False for i in range(520)],
        "initial_vowel": [l_520[i] in "AEIOU" for i in range(520)],
        "word_len_even": [len(words[(x - 1) % nw]) % 2 == 0 for x in CIPHER_1],
        "first_digit_odd": [int(str(x)[0]) % 2 == 1 for x in CIPHER_1],
    }
    for bname, bits in binary_rules.items():
        for invert in (False, True):
            bvec = [not b if invert else b for b in bits]
            for msb_first in (True, False):
                vals = []
                for i in range(0, 520, 5):
                    chunk = bvec[i : i + 5]
                    if not msb_first:
                        chunk = chunk[::-1]
                    v = (chunk[0] << 4) | (chunk[1] << 3) | (chunk[2] << 2) | (chunk[3] << 1) | chunk[4]
                    vals.append(v)
                s26 = "".join(ALPHA26[v] for v in vals if v < 26)
                s24 = "".join(BACON_24[v] for v in vals if v < 24)
                s26_mod = "".join(ALPHA26[v % 26] for v in vals)
                tag_b = f"BACON|{bname}|inv={int(invert)}|msb={int(msb_first)}"
                check(s26, tag_b + "|strict26")
                check(s24, tag_b + "|bacon24")
                check(s26_mod, tag_b + "|mod26")

    # 5. Sliding 50-letter windows over L509 (to detect any hidden 'island' in forward or reverse text)
    for start in range(0, len(l_509) - 50 + 1, 5):
        check(l_509[start : start + 50], f"WINDOW50|L509|pos={start}..{start+50}")

    print(f"Evaluated {total:,} Grid / Skip / Page-21 / Bacon extractions in Track 5.")
    print("True finding threshold: z_adj > +10.0 with continuous grammatical reading (C2 120 chars yields z_adj = +14.0, full C2 yields z = +30.0).\n")
    print("TOP 15 CANDIDATES BY LENGTH-ADJUSTED Z-SCORE (TRACK 5):")
    for rank, (z, q, desc, cand) in enumerate(candidates[:15], 1):
        cov4, w4 = ef.dp_word_segmentation(cand)
        print(f"  #{rank:02d} | len={len(cand):3d} | z_adj={z:+5.2f} | q={q:.4f} | cov4={cov4:5.2f}% | {desc}")
        print(f"       words4={w4[:10]}")
        print(f"       sample={cand[:85]}")


if __name__ == "__main__":
    main()
