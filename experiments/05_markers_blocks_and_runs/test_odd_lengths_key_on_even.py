"""
Exhaustive Test: Arrays of Odd-Block Lengths Used as a KEY Applied to the
Concatenated Content of the Even-Length Blocks (Without Markers).

Covers the four natural marker thresholds (> 1312, > 1320, >= 1000, > 816):
  - > 1312 : K_odd_len = [3, 119, 11]          -> over 376 concatenated even numbers (and 509 total)
  - > 1320 : K_odd_len = [3, 11]               -> over 496 concatenated even numbers (and 510 total)
  - >= 1000: K_odd_len = [3, 19, 119, 75, 29]  -> over 256 concatenated even numbers (and 501 total)
  - > 816  : K_odd_len from editorial cutoff 816 -> over concatenated even blocks <= 816

Also includes an additional verification using the actual NUMBERS contained inside
the odd blocks as a cyclic key over the concatenated even blocks.

Evaluated key mechanisms:
  1. Cyclic numerical addition / subtraction / difference (continuous and with per-block reset)
     before extracting initials in WARD_DOI, DUNLAP_DOI, and 15 historical/masonic/biblical books.
  2. Alphabetic Vigenère, Beaufort, and Gronsfeld (using K mod 26, A1Z26, digits of K, and DOI
     initials of K) over the various organizations of the concatenated even blocks.
  3. Columnar and group-based transposition governed by the rank order of K (and its digits).
  4. Variable-step skipping (linear and circular Chain-Skip) using odd lengths as step sizes.
  5. Internal letter selection within each word: word E[i], K[i % m]-th letter.
"""

import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from _paths import DATA_DIR, PROJECT_ROOT, setup_paths
setup_paths()

import os
import string
import time

from data_beale import CIPHER_1, CIPHER_2, DECLARATION_OF_INDEPENDENCE_RAW
from english_fitness import EnglishFitness
from test_even_length_blocks import build_block_organizations, extract_even_blocks
from track2_book_ciphers import load_candidate_corpora
from track5_grille_skip_transposition import z_score_length_adjusted
from ward_1885_pamphlet import get_ward_doi_words, tokenize_words

ALPHA = string.ascii_uppercase


def split_odd_and_even(cipher: list[int], threshold: int):
    even_blocks = extract_even_blocks(cipher, threshold)
    odd_blocks = []
    cur = []
    for x in cipher:
        if x > threshold:
            if len(cur) > 0 and len(cur) % 2 == 1:
                odd_blocks.append(cur)
            cur = []
        else:
            cur.append(x)
    if len(cur) > 0 and len(cur) % 2 == 1:
        odd_blocks.append(cur)

    odd_lens = [len(b) for b in odd_blocks]
    odd_nums = [x for b in odd_blocks for x in b]
    all_clean = [x for x in cipher if x <= threshold]
    return odd_lens, odd_nums, even_blocks, all_clean


def columnar_by_key_ranks(text: str, key_vals: list[int], fill_by_rows: bool = True) -> str:
    w = len(key_vals)
    if w < 2 or len(text) < w * 2:
        return ""
    # Column order by magnitude of key_vals (tie-break by index)
    order = [idx for idx, _ in sorted(enumerate(key_vals), key=lambda r: (r[1], r[0]))]
    n = len(text)
    rows = n // w
    rem = n % w

    if fill_by_rows:
        # Fill row by row and read columns in 'order'
        cols = []
        for c in order:
            col_len = rows + (1 if c < rem else 0)
            cols.append("".join(text[r * w + c] for r in range(col_len)))
        return "".join(cols)
    else:
        # Reverse process (standard columnar decryption): split 'text' across columns by 'order' and read by rows
        col_data = [""] * w
        pos = 0
        for c in order:
            col_len = rows + (1 if c < rem else 0)
            col_data[c] = text[pos : pos + col_len]
            pos += col_len
        out = []
        for r in range(rows + (1 if rem > 0 else 0)):
            for c in range(w):
                if r < len(col_data[c]):
                    out.append(col_data[c][r])
        return "".join(out)


def main():
    t0 = time.time()
    ef = EnglishFitness()
    ward_w = get_ward_doi_words(use_c2_overrides=True)
    dunlap_w = tokenize_words(DECLARATION_OF_INDEPENDENCE_RAW)
    nw = len(ward_w)

    # Prepare curated key corpora for numerical cross-tests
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

    configs = [
        ("GT1312", 1312),
        ("GT1320", 1320),
        ("GE1000", 999),
        ("GT816", 816),
    ]

    print("================================================================================")
    print(" 1. KEYS EXTRACTED FROM ODD BLOCK LENGTHS AND CONCATENATED EVEN SEQUENCES")
    print("================================================================================")
    parsed = {}
    for cname, th in configs:
        odd_lens, odd_nums, ev_blks, all_clean = split_odd_and_even(CIPHER_1, th)
        ev_orgs = build_block_organizations(ev_blks)
        parsed[cname] = (odd_lens, odd_nums, ev_blks, ev_orgs, all_clean)
        doi_inits = "".join(ward_w[(x - 1) % nw][0].upper() for x in odd_lens)
        print(
            f"  [{cname:6s}] K_odd_len = {str(odd_lens):24s} (DOI='{doi_inits}') "
            f"| Joined even = {len(ev_orgs['ORIG']):3d} nums ({len(ev_blks)} blocks) | Odd content = {len(odd_nums):3d} nums"
        )

    top_hits = []
    total_tests = 0

    def record(s: str, tag: str):
        nonlocal total_tests
        if len(s) < 25:
            return
        total_tests += 1
        q = ef.quadgram_per_char(s)
        z = z_score_length_adjusted(q, len(s))
        if len(top_hits) < 15 or z > top_hits[-1][0]:
            top_hits.append((z, q, len(s), tag, s))
            top_hits.sort(key=lambda r: r[0], reverse=True)
            if len(top_hits) > 15:
                top_hits.pop()

    for cname, (odd_lens, odd_nums, ev_blks, ev_orgs, all_clean) in parsed.items():
        if not odd_lens:
            continue

        # Variants of key array K:
        odd_digits = [int(d) for x in odd_lens for d in str(x)]
        odd_digits_nz = [d for d in odd_digits if d > 0]
        key_variants = {
            "K_LEN_ORIG": odd_lens,
            "K_LEN_REV": list(reversed(odd_lens)),
            "K_LEN_SORT": sorted(odd_lens),
            "K_LEN_DIGITS": odd_digits_nz,
            "K_ODD_CONTENT": odd_nums,
        }

        # Target sequences: different concatenations of even blocks + full clean sequence
        target_seqs = {
            "EVEN_ORIG": ev_orgs["ORIG"],
            "EVEN_LEN_ASC": ev_orgs["LEN_ASC"],
            "EVEN_LEN_DESC": ev_orgs["LEN_DESC"],
            "EVEN_REV_BLOCKS": ev_orgs["REV_BLOCKS"],
            "EVEN_PREV_M_ASC": ev_orgs["PREV_MARKER_ASC"],
            "EVEN_RIFFLE_LR": ev_orgs["RIFFLE_HALVES_LR"],
            "ALL_CLEAN": all_clean,
        }

        for kname, kval in key_variants.items():
            if not kval:
                continue
            m = len(kval)

            for tname, tseq in target_seqs.items():
                # -------------------------------------------------------------
                # MECHANISM 1: Pre-book numerical addition / subtraction / difference
                # -------------------------------------------------------------
                n_add = [tseq[i] + kval[i % m] for i in range(len(tseq))]
                n_sub = [tseq[i] - kval[i % m] for i in range(len(tseq))]
                n_rsub = [kval[i % m] - tseq[i] for i in range(len(tseq))]
                n_abs = [abs(tseq[i] - kval[i % m]) or 1 for i in range(len(tseq))]

                for bname, bwords in books.items():
                    # For K_ODD_CONTENT restrict to primary books for speed
                    if kname == "K_ODD_CONTENT" and bname not in ("WARD_DOI", "DUNLAP_DOI", "H_us_constitution_archives"):
                        continue
                    nb = len(bwords)
                    for op_lbl, n_arr in [("E+K", n_add), ("E-K", n_sub), ("K-E", n_rsub), ("|E-K|", n_abs)]:
                        s1 = "".join(bwords[(v - 1) % nb][0].upper() for v in n_arr)
                        record(s1, f"M1_NUM|{cname}|{kname}|{tname}|{op_lbl}|{bname}")

                # Also with key K reset at the start of each even block (in original order)
                if tname == "EVEN_ORIG":
                    n_add_rst, n_sub_rst = [], []
                    for blk in ev_blks:
                        for j, val in enumerate(blk["nums"]):
                            n_add_rst.append(val + kval[j % m])
                            n_sub_rst.append(val - kval[j % m])
                    record("".join(ward_w[(v - 1) % nw][0].upper() for v in n_add_rst), f"M1_NUM_RESET|{cname}|{kname}|E+K|WARD")
                    record("".join(ward_w[(v - 1) % nw][0].upper() for v in n_sub_rst), f"M1_NUM_RESET|{cname}|{kname}|E-K|WARD")

                # -------------------------------------------------------------
                # MECHANISM 2: Vigenère / Beaufort / Gronsfeld over DOI initials
                # -------------------------------------------------------------
                s_base = "".join(ward_w[(x - 1) % nw][0].upper() for x in tseq)
                c_idx = [ord(c) - 65 for c in s_base]

                # 2A: Direct shift by value of K (mod 26 and K-1 mod 26)
                for shift_lbl, k_shifts in [
                    ("Kmod26", [v % 26 for v in kval]),
                    ("K-1mod26", [(v - 1) % 26 for v in kval]),
                    ("K_DOI_INIT", [ord(ward_w[(v - 1) % nw][0].upper()) - 65 for v in kval]),
                ]:
                    p_vig = "".join(ALPHA[(c_idx[i] - k_shifts[i % m]) % 26] for i in range(len(c_idx)))
                    p_add = "".join(ALPHA[(c_idx[i] + k_shifts[i % m]) % 26] for i in range(len(c_idx)))
                    p_bea = "".join(ALPHA[(k_shifts[i % m] - c_idx[i]) % 26] for i in range(len(c_idx)))
                    record(p_vig, f"M2_VIG_SUB|{cname}|{kname}|{tname}|{shift_lbl}")
                    record(p_add, f"M2_VIG_ADD|{cname}|{kname}|{tname}|{shift_lbl}")
                    record(p_bea, f"M2_BEAU|{cname}|{kname}|{tname}|{shift_lbl}")

                # -------------------------------------------------------------
                # MECHANISM 3: Columnar and group-based transposition using K rank order
                # -------------------------------------------------------------
                if 2 <= m <= 20:
                    col_f = columnar_by_key_ranks(s_base, kval, fill_by_rows=True)
                    col_i = columnar_by_key_ranks(s_base, kval, fill_by_rows=False)
                    record(col_f, f"M3_COL_READ|{cname}|{kname}|{tname}")
                    record(col_i, f"M3_COL_DEC|{cname}|{kname}|{tname}")
                    record(col_i[::-1], f"M3_COL_DEC_REV|{cname}|{kname}|{tname}")

                    # Local permutation of each block of length m
                    order = [idx for idx, _ in sorted(enumerate(kval), key=lambda r: (r[1], r[0]))]
                    grp_perm = []
                    for st in range(0, len(s_base) - m + 1, m):
                        chunk = s_base[st : st + m]
                        grp_perm.append("".join(chunk[idx] for idx in order))
                    record("".join(grp_perm), f"M3_GRP_PERM|{cname}|{kname}|{tname}")

                # -------------------------------------------------------------
                # MECHANISM 4: Chain-Skip (step sizes dictated by K over joined even blocks)
                # -------------------------------------------------------------
                for start_off in range(min(5, len(s_base))):
                    # Linear without wrap-around
                    pos = start_off
                    step_i = 0
                    lin_out = []
                    while pos < len(s_base):
                        lin_out.append(s_base[pos])
                        pos += max(1, kval[step_i % m])
                        step_i += 1
                    record("".join(lin_out), f"M4_SKIP_LIN|{cname}|{kname}|{tname}|off={start_off}")

                    # Circular wrap-around mod len(s_base) up to len(s_base) steps
                    pos = start_off
                    cyc_out = []
                    for step_j in range(min(180, len(s_base))):
                        cyc_out.append(s_base[pos])
                        pos = (pos + max(1, kval[step_j % m])) % len(s_base)
                    record("".join(cyc_out), f"M4_SKIP_CYC|{cname}|{kname}|{tname}|off={start_off}")

                # -------------------------------------------------------------
                # MECHANISM 5: Word = E[i], Internal letter = K[i % m]-th
                # -------------------------------------------------------------
                nth_let = []
                for i, val in enumerate(tseq):
                    w_clean = "".join(c for c in ward_w[(val - 1) % nw] if c.isalpha()).upper()
                    nth_let.append(w_clean[(kval[i % m] - 1) % len(w_clean)])
                record("".join(nth_let), f"M5_WORD_E_CHAR_K|{cname}|{kname}|{tname}")

    dt = time.time() - t0
    print(f"\n================================================================================")
    print(f" RESULTS: ODD LENGTHS AS KEY ON JOINED EVEN BLOCKS ({total_tests:,} TESTS IN {dt:.2f}s)")
    print("================================================================================")
    print("  (Real English reference C2: z_adj = +30.0, q = -4.3268, cov4 = 75.3% | Real threshold: z_adj > +10.0)\n")
    for rk, (z, q, ln, tag, txt) in enumerate(top_hits[:12], 1):
        cov4, w4 = ef.dp_word_segmentation(txt)
        print(f"    #{rk:02d} | len={ln:3d} | z_adj={z:+5.2f} | q={q:.4f} | cov4={cov4:5.1f}% | {tag}")
        print(f"          words4={w4[:7]} | sample={txt[:74]}")


if __name__ == "__main__":
    main()
