"""
Exhaustive Test: The Length L of EACH Block (Without Markers) Acts as the
Dedicated Key for That Same Block.

Evaluates four marker-splitting thresholds:
  - GT1312 : 10 blocks of lengths [3, 4, 24, 119, 16, 218, 50, 11, 40, 24] (509 numbers)
  - GT1320 :  9 blocks of lengths [3, 4, 24, 136, 218, 50, 11, 40, 24]     (510 numbers)
  - GE1000 : 16 blocks of lengths [3, 4, 19, 4, 119, 16, 75, 60, 29, 50, 50, 10, 8, 22, 8, 24] (501 numbers)
  - GT816  : 33 blocks delimited by > 816                                  (469 numbers)

Also evaluates both ALL blocks joined together and ONLY even-length blocks,
across multiple final organizations of the decoded blocks (ORIG, LEN_ASC,
LEN_DESC, REV_BLOCKS, PREV_MARKER_ASC).

Mechanisms where L = len(block) operates as the key of its own block:
  1. Pre-book numerical shifts: x +- L, x +- (L-1), L - x, |x - L|,
     countdown x +- (L - j), progressive x +- (j + 1)*L, and cyclic digits of L,
     over WARD_DOI, DUNLAP_DOI, C2, and 12 historical/masonic/biblical books.
  2. Per-block Caesar / Vigenère / Beaufort / Gronsfeld:
     - Alphabetic shift by L mod 26 and (L - 1) mod 26.
     - Shift by the initial of word #L in the DOI.
     - Vigenère and Beaufort using the FULL WORD #L from the book (DOI[L-1]) as the block key!
     - Gronsfeld using the decimal digits of L.
  3. Internal letter selection: word = DOI[x - 1], letter at position (L - 1) % len(word).
  4. Internal transposition of each block using the exact factors of L (e.g. 119=7x17, 24=4x6,
     16=4x4, 50=5x10, 40=5x8) and columnar transposition guided by the digits of L.
"""

import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from _paths import DATA_DIR, PROJECT_ROOT, setup_paths
setup_paths()

import math
import os
import string
import time

from data_beale import CIPHER_1, CIPHER_2, DECLARATION_OF_INDEPENDENCE_RAW
from english_fitness import EnglishFitness
from test_odd_lengths_key_on_even import columnar_by_key_ranks
from track2_book_ciphers import load_candidate_corpora
from track5_grille_skip_transposition import z_score_length_adjusted
from ward_1885_pamphlet import get_ward_doi_words, tokenize_words

ALPHA = string.ascii_uppercase


def get_blocks(cipher: list[int], threshold: int) -> list[dict]:
    blocks = []
    cur = []
    prev_m = 0
    for x in cipher:
        if x > threshold:
            if cur:
                blocks.append({"nums": cur, "len": len(cur), "prev_m": prev_m, "next_m": x})
                cur = []
            prev_m = x
        else:
            cur.append(x)
    if cur:
        blocks.append({"nums": cur, "len": len(cur), "prev_m": prev_m, "next_m": 9999})
    return blocks


def best_factor_pair(n: int) -> tuple[int, int] | None:
    """Return the factor pair (r, c) closest to sqrt(n) if n is composite."""
    rt = int(math.isqrt(n))
    for r in range(rt, 1, -1):
        if n % r == 0:
            return r, n // r
    return None


def assemble_decoded_blocks(dec_blocks: list[tuple[dict, str]], subset_mode: str) -> dict[str, str]:
    if subset_mode == "EVEN_ONLY":
        items = [(b, s) for b, s in dec_blocks if b["len"] % 2 == 0]
    else:
        items = dec_blocks
    if not items:
        return {}
    return {
        "ORIG": "".join(s for _, s in items),
        "LEN_ASC": "".join(s for _, s in sorted(items, key=lambda r: r[0]["len"])),
        "LEN_DESC": "".join(s for _, s in sorted(items, key=lambda r: r[0]["len"], reverse=True)),
        "REV_BLOCKS": "".join(s for _, s in reversed(items)),
        "PREV_M_ASC": "".join(s for _, s in sorted(items, key=lambda r: r[0]["prev_m"])),
    }


def main():
    t0 = time.time()
    ef = EnglishFitness()
    ward_w = get_ward_doi_words(use_c2_overrides=True)
    dunlap_w = tokenize_words(DECLARATION_OF_INDEPENDENCE_RAW)
    nw = len(ward_w)

    raw_corpora = load_candidate_corpora()
    books = {
        "WARD_DOI": ward_w,
        "DUNLAP_DOI": dunlap_w,
        "C2_WORDS": [ward_w[x - 1] for x in CIPHER_2],
    }
    for k in [
        "03_WARD_DOI_plus_AllBealeLetters",
        "07_Pamphlet_1885_Full",
        "H_us_constitution_archives",
        "H_articles_of_confederation_avalon",
        "H_virginia_declaration_of_rights_1776",
        "H_washington_farewell_avalon",
        "H_kjv_genesis",
        "H_kjv_psalms",
        "H_kjv_proverbs",
        "H_kjv_john",
    ]:
        if k in raw_corpora:
            books[k] = tokenize_words(raw_corpora[k])

    mason_p = str(DATA_DIR / "corpora/masonic_bcp_texts/masonic_webb_monitor.txt")
    if os.path.exists(mason_p):
        books["M_webb_monitor"] = tokenize_words(open(mason_p, encoding="utf-8", errors="ignore").read())

    thresholds = [("GT1312", 1312), ("GT1320", 1320), ("GE1000", 999), ("GT816", 816)]

    print("================================================================================")
    print(" 1. BLOCKS AND THEIR DEDICATED KEYS (L = LENGTH OF EACH BLOCK)")
    print("================================================================================")
    for tname, th in thresholds:
        blks = get_blocks(CIPHER_1, th)
        lens = [b["len"] for b in blks]
        kw_sample = [ward_w[(ln - 1) % nw].upper() for ln in lens[:10]]
        print(f"  [{tname:6s}] {len(blks):2d} blocks | L = {lens[:12]}{'...' if len(lens)>12 else ''}")
        print(f"           Word #L in WARD_DOI (first 10): {kw_sample}")

    top_hits = []
    total_tests = 0

    def record(s: str, tag: str):
        nonlocal total_tests
        if len(s) < 30:
            return
        total_tests += 1
        q = ef.quadgram_per_char(s)
        z = z_score_length_adjusted(q, len(s))
        if len(top_hits) < 15 or z > top_hits[-1][0]:
            top_hits.append((z, q, len(s), tag, s))
            top_hits.sort(key=lambda r: r[0], reverse=True)
            if len(top_hits) > 15:
                top_hits.pop()

    for tname, th in thresholds:
        blks = get_blocks(CIPHER_1, th)

        # =====================================================================
        # MECHANISM 1: Per-block numerical shift by L before book lookup
        # =====================================================================
        num_ops = [
            ("x+L", lambda x, ln, j, digs: x + ln),
            ("x-L", lambda x, ln, j, digs: x - ln),
            ("x+(L-1)", lambda x, ln, j, digs: x + ln - 1),
            ("x-(L-1)", lambda x, ln, j, digs: x - (ln - 1)),
            ("L-x", lambda x, ln, j, digs: ln - x),
            ("|x-L|", lambda x, ln, j, digs: abs(x - ln) or 1),
            ("x+(L-j)", lambda x, ln, j, digs: x + (ln - j)),
            ("x-(L-j)", lambda x, ln, j, digs: x - (ln - j)),
            ("x+dig(L)", lambda x, ln, j, digs: x + digs[j % len(digs)]),
            ("x-dig(L)", lambda x, ln, j, digs: x - digs[j % len(digs)]),
            ("x*L", lambda x, ln, j, digs: x * ln),
        ]

        for bname, bwords in books.items():
            nb = len(bwords)
            for op_lbl, fn in num_ops:
                # For secondary books test the 5 primary operations for optimal speed
                if bname not in ("WARD_DOI", "DUNLAP_DOI", "C2_WORDS", "H_us_constitution_archives") and op_lbl not in (
                    "x+L", "x-L", "x+(L-1)", "x-(L-1)", "|x-L|"
                ):
                    continue
                dec_blks = []
                for b in blks:
                    ln = b["len"]
                    digs = [int(d) for d in str(ln)]
                    chars = [bwords[(fn(x, ln, j, digs) - 1) % nb][0].upper() for j, x in enumerate(b["nums"])]
                    dec_blks.append((b, "".join(chars)))

                for sub_mode in ("ALL", "EVEN_ONLY"):
                    if sub_mode == "EVEN_ONLY" and bname not in ("WARD_DOI", "DUNLAP_DOI", "C2_WORDS"):
                        continue
                    for org_lbl, joined in assemble_decoded_blocks(dec_blks, sub_mode).items():
                        if org_lbl != "ORIG" and bname not in ("WARD_DOI", "DUNLAP_DOI"):
                            continue
                        record(joined, f"M1_NUM|{tname}|{sub_mode}|{org_lbl}|{op_lbl}|{bname}")

        # =====================================================================
        # MECHANISM 2: Caesar / Vigenère with word #L / Gronsfeld with digits of L
        # =====================================================================
        for bname in ("WARD_DOI", "DUNLAP_DOI", "H_us_constitution_archives"):
            bwords = books[bname]
            nb = len(bwords)

            modes_m2 = [
                "CAESAR_SUB_L", "CAESAR_ADD_L", "BEAUFORT_L",
                "CAESAR_SUB_L1", "SHIFT_DOI_INIT_L",
                "VIG_WORD_L_SUB", "VIG_WORD_L_ADD", "BEAU_WORD_L",
                "GRONSFELD_SUB_DIGL", "GRONSFELD_ADD_DIGL",
            ]
            for m2 in modes_m2:
                dec_blks = []
                for b in blks:
                    ln = b["len"]
                    digs = [int(d) for d in str(ln)]
                    kw_clean = "".join(c for c in bwords[(ln - 1) % nb] if c.isalpha()).upper() or "A"
                    init_sh = ord(kw_clean[0]) - 65
                    base_chars = [bwords[(x - 1) % nb][0].upper() for x in b["nums"]]
                    out_c = []
                    for j, ch in enumerate(base_chars):
                        cv = ord(ch) - 65
                        if m2 == "CAESAR_SUB_L":
                            pv = (cv - ln) % 26
                        elif m2 == "CAESAR_ADD_L":
                            pv = (cv + ln) % 26
                        elif m2 == "BEAUFORT_L":
                            pv = (ln - cv) % 26
                        elif m2 == "CAESAR_SUB_L1":
                            pv = (cv - (ln - 1)) % 26
                        elif m2 == "SHIFT_DOI_INIT_L":
                            pv = (cv - init_sh) % 26
                        elif m2 == "VIG_WORD_L_SUB":
                            kv = ord(kw_clean[j % len(kw_clean)]) - 65
                            pv = (cv - kv) % 26
                        elif m2 == "VIG_WORD_L_ADD":
                            kv = ord(kw_clean[j % len(kw_clean)]) - 65
                            pv = (cv + kv) % 26
                        elif m2 == "BEAU_WORD_L":
                            kv = ord(kw_clean[j % len(kw_clean)]) - 65
                            pv = (kv - cv) % 26
                        elif m2 == "GRONSFELD_SUB_DIGL":
                            pv = (cv - digs[j % len(digs)]) % 26
                        else:  # GRONSFELD_ADD_DIGL
                            pv = (cv + digs[j % len(digs)]) % 26
                        out_c.append(ALPHA[pv])
                    dec_blks.append((b, "".join(out_c)))

                for sub_mode in ("ALL", "EVEN_ONLY"):
                    for org_lbl, joined in assemble_decoded_blocks(dec_blks, sub_mode).items():
                        record(joined, f"M2_ALPHA|{tname}|{sub_mode}|{org_lbl}|{m2}|{bname}")

        # =====================================================================
        # MECHANISM 3: Selection of the L-th letter inside each word of the block
        # =====================================================================
        for bname, bwords in books.items():
            nb = len(bwords)
            dec_lth = []
            dec_lth_prog = []
            for b in blks:
                ln = b["len"]
                c1, c2 = [], []
                for j, x in enumerate(b["nums"]):
                    wc = "".join(c for c in bwords[(x - 1) % nb] if c.isalpha()).upper() or "A"
                    c1.append(wc[(ln - 1) % len(wc)])
                    c2.append(wc[(ln + j - 1) % len(wc)])
                dec_lth.append((b, "".join(c1)))
                dec_lth_prog.append((b, "".join(c2)))
            for sub_mode in ("ALL", "EVEN_ONLY"):
                for org_lbl, joined in assemble_decoded_blocks(dec_lth, sub_mode).items():
                    if org_lbl != "ORIG" and bname != "WARD_DOI":
                        continue
                    record(joined, f"M3_LTH_LETTER|{tname}|{sub_mode}|{org_lbl}|{bname}")
                record(assemble_decoded_blocks(dec_lth_prog, sub_mode)["ORIG"], f"M3_LTH+J_LETTER|{tname}|{sub_mode}|ORIG|{bname}")

        # =====================================================================
        # MECHANISM 4: Internal block transposition by factors/digits of L
        # =====================================================================
        dec_f_rc, dec_f_cr, dec_dig_col = [], [], []
        for b in blks:
            ln = b["len"]
            s_blk = "".join(ward_w[(x - 1) % nw][0].upper() for x in b["nums"])
            fp = best_factor_pair(ln)
            if fp:
                r, c = fp
                # Read by columns of (r x c) and (c x r)
                s_rc = "".join(s_blk[row * c + col] for col in range(c) for row in range(r))
                s_cr = "".join(s_blk[row * r + col] for col in range(r) for row in range(c))
            else:
                s_rc = s_blk[::-1]
                s_cr = s_blk
            dec_f_rc.append((b, s_rc))
            dec_f_cr.append((b, s_cr))

            digs = [int(d) for d in str(ln)]
            if len(digs) >= 2 and ln >= len(digs) * 2:
                s_dc = columnar_by_key_ranks(s_blk, digs, fill_by_rows=False)
            else:
                s_dc = s_blk
            dec_dig_col.append((b, s_dc))

        for sub_mode in ("ALL", "EVEN_ONLY"):
            for org_lbl, joined in assemble_decoded_blocks(dec_f_rc, sub_mode).items():
                record(joined, f"M4_FACTOR_RC|{tname}|{sub_mode}|{org_lbl}")
            for org_lbl, joined in assemble_decoded_blocks(dec_f_cr, sub_mode).items():
                record(joined, f"M4_FACTOR_CR|{tname}|{sub_mode}|{org_lbl}")
            for org_lbl, joined in assemble_decoded_blocks(dec_dig_col, sub_mode).items():
                record(joined, f"M4_DIGITS_COL|{tname}|{sub_mode}|{org_lbl}")

    dt = time.time() - t0
    print(f"\n================================================================================")
    print(f" RESULTS: BLOCK OWN LENGTH AS ITS KEY ({total_tests:,} TESTS IN {dt:.2f}s)")
    print("================================================================================")
    print("  (Real English reference C2: z_adj = +30.0, q = -4.3268, cov4 = 75.3% | Real threshold: z_adj > +10.0)\n")
    for rk, (z, q, ln, tag, txt) in enumerate(top_hits[:12], 1):
        cov4, w4 = ef.dp_word_segmentation(txt)
        print(f"    #{rk:02d} | len={ln:3d} | z_adj={z:+5.2f} | q={q:.4f} | cov4={cov4:5.1f}% | {tag}")
        print(f"          words4={w4[:7]} | sample={txt[:74]}")


if __name__ == "__main__":
    main()
