"""
Exhaustive Test on EVEN-Length Blocks of CIPHER_1:
Evaluates the three natural marker criteria:
  - EVEN_GT1312 : 7 even blocks [4, 24, 16, 218, 50, 40, 24] -> 376 numbers (8 x 47)
  - EVEN_GT1320 : 7 even blocks [4, 24, 136, 218, 50, 40, 24] -> 496 numbers (16 x 31)
  - EVEN_GE1000 : 11 even blocks [4, 4, 16, 60, 50, 50, 10, 8, 22, 8, 24] -> 256 numbers (16 x 16!)

Executes 5 major decoding and organization families:
  1. Block organizations: original order, reversed, ascending/descending by length,
     sorted by preceding/following marker, internal reversal of each block, and EXACT
     BRUTE FORCE of all 7! = 5,040 full permutations (for >1312 and >1320) + SA on 11! (>=1000).
  2. Even-parity (2m) exclusive operations: halving riffle interleave (L/R), extraction
     of even vs. odd positions, adjacent pair swapping (b, a), pair decoding
     (word=a + letter=b, sum a+b, difference |a-b|, average, 5x5 Polybius), and digraphic
     PLAYFAIR 5x5 decryption (which requires exact even length) with 20 historical keys.
  3. Exact geometric grids (highlighting the perfect 16x16 = 256 square, 8x32, 16x31, 8x47):
     columns, spirals in 8 orientations, boustrophedon, and Rail Fence.
  4. Sweep against historical, masonic, and biblical key books (1st, 2nd, 3rd, cyclic, and last letter).
  5. Polyalphabetics (optimized Vigenère/Beaufort with shuffled null control and Autokey).
"""

import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from _paths import DATA_DIR, PROJECT_ROOT, setup_paths
setup_paths()

import itertools
import os
import random
import string
import time

from data_beale import CIPHER_1, CIPHER_2, DECLARATION_OF_INDEPENDENCE_RAW
from english_fitness import EnglishFitness
from front1_3_4_suite import keyed_alphabet, spiral_read
from track2_book_ciphers import load_candidate_corpora
from track5_grille_skip_transposition import rail_fence_decrypt, z_score_length_adjusted
from track6_polyalphabetic_polybius import fast_q_nums, solve_periodic_quadgram
from ward_1885_pamphlet import get_ward_doi_words, tokenize_words

ALPHA = string.ascii_uppercase


def extract_even_blocks(cipher: list[int], threshold: int) -> list[dict]:
    """Return the list of non-empty EVEN-length blocks with their adjacent markers."""
    blocks = []
    cur = []
    prev_m = 0
    for x in cipher:
        if x > threshold:
            if len(cur) > 0 and len(cur) % 2 == 0:
                blocks.append({"nums": cur, "len": len(cur), "prev_m": prev_m, "next_m": x})
            cur = []
            prev_m = x
        else:
            cur.append(x)
    if len(cur) > 0 and len(cur) % 2 == 0:
        blocks.append({"nums": cur, "len": len(cur), "prev_m": prev_m, "next_m": 9999})
    return blocks


def playfair_decrypt(text: str, poly25: str) -> str:
    """Decrypt an even-length string using classic 5x5 Playfair (J->I)."""
    t = [c for c in text.upper().replace("J", "I") if c in poly25]
    if len(t) % 2 == 1:
        t.pop()
    pos = {ch: (i // 5, i % 5) for i, ch in enumerate(poly25)}
    out = []
    for i in range(0, len(t), 2):
        a, b = t[i], t[i + 1]
        ra, ca = pos[a]
        rb, cb = pos[b]
        if ra == rb:
            out.append(poly25[ra * 5 + (ca - 1) % 5])
            out.append(poly25[rb * 5 + (cb - 1) % 5])
        elif ca == cb:
            out.append(poly25[((ra - 1) % 5) * 5 + ca])
            out.append(poly25[((rb - 1) % 5) * 5 + cb])
        else:
            out.append(poly25[ra * 5 + cb])
            out.append(poly25[rb * 5 + ca])
    return "".join(out)


def build_block_organizations(blocks: list[dict]) -> dict[str, list[int]]:
    orgs = {}
    orgs["ORIG"] = [x for b in blocks for x in b["nums"]]
    orgs["REV_BLOCKS"] = [x for b in reversed(blocks) for x in b["nums"]]
    orgs["REV_INSIDE"] = [x for b in blocks for x in reversed(b["nums"])]
    orgs["REV_BOTH"] = [x for b in reversed(blocks) for x in reversed(b["nums"])]
    orgs["LEN_ASC"] = [x for b in sorted(blocks, key=lambda r: r["len"]) for x in b["nums"]]
    orgs["LEN_DESC"] = [x for b in sorted(blocks, key=lambda r: r["len"], reverse=True) for x in b["nums"]]
    orgs["LEN_ASC_REV_IN"] = [x for b in sorted(blocks, key=lambda r: r["len"]) for x in reversed(b["nums"])]
    orgs["PREV_MARKER_ASC"] = [x for b in sorted(blocks, key=lambda r: r["prev_m"]) for x in b["nums"]]
    orgs["PREV_MARKER_DESC"] = [x for b in sorted(blocks, key=lambda r: r["prev_m"], reverse=True) for x in b["nums"]]
    orgs["NEXT_MARKER_ASC"] = [x for b in sorted(blocks, key=lambda r: r["next_m"]) for x in b["nums"]]

    # Exact halving riffle interleave within each even block
    riffle_lr = []
    riffle_rl = []
    swap_pairs = []
    for b in blocks:
        m = len(b["nums"]) // 2
        left, right = b["nums"][:m], b["nums"][m:]
        for a, c in zip(left, right):
            riffle_lr.extend([a, c])
            riffle_rl.extend([c, a])
        for i in range(0, len(b["nums"]), 2):
            swap_pairs.extend([b["nums"][i + 1], b["nums"][i]])
    orgs["RIFFLE_HALVES_LR"] = riffle_lr
    orgs["RIFFLE_HALVES_RL"] = riffle_rl
    orgs["SWAP_ADJ_PAIRS"] = swap_pairs
    return orgs


def main():
    t0 = time.time()
    ef = EnglishFitness()
    ward_w = get_ward_doi_words(use_c2_overrides=True)
    dunlap_w = tokenize_words(DECLARATION_OF_INDEPENDENCE_RAW)
    nw = len(ward_w)

    datasets = {
        "EVEN_GT1312": extract_even_blocks(CIPHER_1, 1312),
        "EVEN_GT1320": extract_even_blocks(CIPHER_1, 1320),
        "EVEN_GE1000": extract_even_blocks(CIPHER_1, 999),
    }

    print("================================================================================")
    print(" 1. STRUCTURE OF THE EVEN-LENGTH BLOCK SETS")
    print("================================================================================")
    for dname, blks in datasets.items():
        lens = [b["len"] for b in blks]
        tot = sum(lens)
        print(f"  {dname:12s} | {len(blks):2d} even blocks: {lens} | total = {tot} numbers")

    top_clean = []   # Without 'last' letter rule (-e/-s/-d/-t)
    top_last = []    # Only 'last' letter rule
    total_tests = 0

    def record(s: str, tag: str, is_last: bool = False):
        nonlocal total_tests
        if len(s) < 25:
            return
        total_tests += 1
        q = ef.quadgram_per_char(s)
        z = z_score_length_adjusted(q, len(s))
        bucket = top_last if is_last else top_clean
        if len(bucket) < 12 or z > bucket[-1][0]:
            bucket.append((z, q, len(s), tag, s))
            bucket.sort(key=lambda r: r[0], reverse=True)
            if len(bucket) > 12:
                bucket.pop()

    # =========================================================================
    # FAMILY 1: Block organizations + Brute-force 7! = 5,040 permutations
    # =========================================================================
    for dname, blks in datasets.items():
        orgs = build_block_organizations(blks)
        for oname, nseq in orgs.items():
            s_w = "".join(ward_w[(x - 1) % nw][0].upper() for x in nseq)
            s_d = "".join(dunlap_w[(x - 1) % len(dunlap_w)][0].upper() for x in nseq)
            record(s_w, f"F1_ORG|{dname}|{oname}|WARD_1st")
            record(s_w[::-1], f"F1_ORG|{dname}|{oname}|WARD_1st|REV")
            record(s_d, f"F1_ORG|{dname}|{oname}|DUNLAP_1st")

        # When there are 7 blocks (7! = 5,040), evaluate ALL exact permutations on quadgrams!
        b_strs = ["".join(ward_w[(x - 1) % nw][0].upper() for x in b["nums"]) for b in blks]
        if len(blks) == 7:
            best_perm_q = -99.0
            best_perm_s = ""
            best_perm_idx = ()
            for perm in itertools.permutations(range(7)):
                cand = "".join(b_strs[i] for i in perm)
                total_tests += 1
                q = ef.quadgram_per_char(cand)
                if q > best_perm_q:
                    best_perm_q = q
                    best_perm_s = cand
                    best_perm_idx = perm
            record(best_perm_s, f"F1_EXACT_7FACT_BEST|{dname}|perm={best_perm_idx}")
        else:
            # 11 blocks in EVEN_GE1000 -> 8,000-step Simulated Annealing over 11!
            rng = random.Random(1822)
            cur_p = list(range(len(b_strs)))
            cur_s = "".join(b_strs[i] for i in cur_p)
            cur_q = ef.quadgram_per_char(cur_s)
            best_s, best_p, best_q = cur_s, list(cur_p), cur_q
            temp = 0.05
            for _ in range(8000):
                i, j = rng.sample(range(len(cur_p)), 2)
                cur_p[i], cur_p[j] = cur_p[j], cur_p[i]
                cand_s = "".join(b_strs[k] for k in cur_p)
                total_tests += 1
                cand_q = ef.quadgram_per_char(cand_s)
                if cand_q > cur_q or rng.random() < pow(2.71828, (cand_q - cur_q) / max(1e-5, temp)):
                    cur_q = cand_q
                    if cand_q > best_q:
                        best_q, best_s, best_p = cand_q, cand_s, list(cur_p)
                else:
                    cur_p[i], cur_p[j] = cur_p[j], cur_p[i]
                temp *= 0.9993
            record(best_s, f"F1_SA_11BLOCKS|{dname}|perm={best_p}")

    # =========================================================================
    # FAMILY 2: Even-Parity Operations (Pairs (a,b), Halves, 5x5 Playfair)
    # =========================================================================
    playfair_keys = [
        "", "BEALE", "THOMASBEALE", "MORRISS", "ROBERTMORRISS", "WARD", "JAMESBWARD",
        "BEDFORD", "BUFORDS", "VIRGINIA", "LYNCHBURG", "JEFFERSON", "DECLARATION",
        "INDEPENDENCE", "TREASURE", "VAULT", "MONTVALE", "SANTAFE", "STLOUIS", "LIBERTY",
    ]
    for dname, blks in datasets.items():
        orgs = build_block_organizations(blks)
        for oname in ["ORIG", "LEN_ASC", "PREV_MARKER_ASC", "RIFFLE_HALVES_LR"]:
            nseq = orgs[oname]
            # Extract only even-indexed (0, 2, 4...) vs. odd-indexed (1, 3, 5...) elements
            ev_idx = [nseq[i] for i in range(0, len(nseq), 2)]
            od_idx = [nseq[i] for i in range(1, len(nseq), 2)]
            record("".join(ward_w[(x - 1) % nw][0].upper() for x in ev_idx), f"F2_FIRST_OF_PAIR|{dname}|{oname}")
            record("".join(ward_w[(x - 1) % nw][0].upper() for x in od_idx), f"F2_SECOND_OF_PAIR|{dname}|{oname}")

            # Pairs (a, b): word=a & letter=b, word=b & letter=a, sum, difference, average
            w_a_ch_b = []
            w_b_ch_a = []
            p_sum = []
            p_diff = []
            p_avg = []
            for i in range(0, len(nseq), 2):
                a, b = nseq[i], nseq[i + 1]
                wa = "".join(c for c in ward_w[(a - 1) % nw] if c.isalpha()).upper()
                wb = "".join(c for c in ward_w[(b - 1) % nw] if c.isalpha()).upper()
                w_a_ch_b.append(wa[(b - 1) % len(wa)])
                w_b_ch_a.append(wb[(a - 1) % len(wb)])
                p_sum.append(ward_w[(a + b - 1) % nw][0].upper())
                p_diff.append(ward_w[(abs(a - b) - 1) % nw][0].upper() if a != b else "A")
                p_avg.append(ward_w[((a + b) // 2 - 1) % nw][0].upper())

            record("".join(w_a_ch_b), f"F2_PAIR_WORD_A_CHAR_B|{dname}|{oname}")
            record("".join(w_b_ch_a), f"F2_PAIR_WORD_B_CHAR_A|{dname}|{oname}")
            record("".join(p_sum), f"F2_PAIR_SUM|{dname}|{oname}")
            record("".join(p_diff), f"F2_PAIR_DIFF|{dname}|{oname}")
            record("".join(p_avg), f"F2_PAIR_AVG|{dname}|{oname}")

            # 5x5 Playfair over the even-length letter sequence
            s_base = "".join(ward_w[(x - 1) % nw][0].upper() for x in nseq)
            for kw in playfair_keys:
                poly25 = keyed_alphabet(kw, drop_j=True)
                pf = playfair_decrypt(s_base, poly25)
                record(pf, f"F2_PLAYFAIR|{dname}|{oname}|key={kw or 'PLAIN'}")

    # =========================================================================
    # FAMILY 3: Exact Grids (256 = 16x16!, 376 = 8x47, 496 = 16x31)
    # =========================================================================
    grid_dims = {
        "EVEN_GE1000": [(16, 16), (8, 32), (32, 8), (4, 64), (64, 4)],
        "EVEN_GT1312": [(8, 47), (47, 8), (4, 94), (94, 4)],
        "EVEN_GT1320": [(16, 31), (31, 16), (8, 62), (62, 8)],
    }
    for dname, blks in datasets.items():
        orgs = build_block_organizations(blks)
        for oname in ["ORIG", "LEN_ASC", "REV_BLOCKS", "RIFFLE_HALVES_LR"]:
            s_base = "".join(ward_w[(x - 1) % nw][0].upper() for x in orgs[oname])
            for rows, cols in grid_dims[dname]:
                g = [s_base[r * cols : (r + 1) * cols] for r in range(rows)]
                # Column-by-column and boustrophedon reads
                by_col = "".join(g[r][c] for c in range(cols) for r in range(rows))
                bou = "".join(
                    g[r][c]
                    for c in range(cols)
                    for r in (range(rows) if c % 2 == 0 else range(rows - 1, -1, -1))
                )
                record(by_col, f"F3_GRID_COLS|{dname}|{oname}|{rows}x{cols}")
                record(by_col[::-1], f"F3_GRID_COLS_REV|{dname}|{oname}|{rows}x{cols}")
                record(bou, f"F3_GRID_BOUSTRO|{dname}|{oname}|{rows}x{cols}")
                # Spirals across 4 corners x 2 rotation directions
                for corner, gv in [
                    ("TL", g),
                    ("TR", [r[::-1] for r in g]),
                    ("BL", g[::-1]),
                    ("BR", [r[::-1] for r in g[::-1]]),
                ]:
                    for cw in (True, False):
                        sp = spiral_read(gv, clockwise=cw)
                        record(sp, f"F3_SPIRAL|{dname}|{oname}|{rows}x{cols}|{corner}|cw={int(cw)}")
                        record(sp[::-1], f"F3_SPIRAL_INOUT|{dname}|{oname}|{rows}x{cols}|{corner}|cw={int(cw)}")
            for rails in [2, 3, 4, 5, 6, 8, 16]:
                record(rail_fence_decrypt(s_base, rails), f"F3_RAILFENCE|{dname}|{oname}|r={rails}")

    # =========================================================================
    # FAMILY 4: Historical Key Books over Even-Block Sequences
    # =========================================================================
    corpora = load_candidate_corpora()
    mason_dir = str(DATA_DIR / "corpora/masonic_bcp_texts")
    for fn in ["masonic_webb_monitor.txt", "bcp_1789_full_services.txt", "kjv_isaiah.txt", "kjv_exodus.txt"]:
        p = os.path.join(mason_dir, fn)
        if os.path.exists(p):
            corpora[f"M_{fn[:-4]}"] = open(p, encoding="utf-8", errors="ignore").read()

    for bname, raw in corpora.items():
        words = tokenize_words(raw)
        if len(words) < 1000:
            continue
        nbw = len(words)
        for dname, blks in datasets.items():
            orgs = build_block_organizations(blks)
            for oname in ["ORIG", "LEN_ASC", "PREV_MARKER_ASC"]:
                nseq = orgs[oname]
                s_1st = "".join(words[(x - 1) % nbw][0].upper() for x in nseq)
                s_2nd = "".join((words[(x - 1) % nbw][1] if len(words[(x - 1) % nbw]) > 1 else words[(x - 1) % nbw][0]).upper() for x in nseq)
                s_lst = "".join(words[(x - 1) % nbw][-1].upper() for x in nseq)
                record(s_1st, f"F4_BOOK_1ST|{dname}|{oname}|{bname}")
                record(s_2nd, f"F4_BOOK_2ND|{dname}|{oname}|{bname}")
                record(s_lst, f"F4_BOOK_LAST|{dname}|{oname}|{bname}", is_last=True)

    # =========================================================================
    # FAMILY 5: Optimized Vigenère / Beaufort and Short Autokey on Even Blocks
    # =========================================================================
    for dname, blks in datasets.items():
        orgs = build_block_organizations(blks)
        for oname in ["ORIG", "LEN_ASC"]:
            s_base = "".join(ward_w[(x - 1) % nw][0].upper() for x in orgs[oname])
            c_nums = [ord(c) - 65 for c in s_base]
            # 1- and 2-letter Autokey (26 + 676 = 702 keys x 2 modes)
            for klen in (1, 2):
                for kw_tup in itertools.product(range(26), repeat=klen):
                    # Plaintext autokey Vigenère
                    pt = []
                    key_stream = list(kw_tup)
                    for idx_c, c_val in enumerate(c_nums):
                        p_val = (c_val - key_stream[idx_c]) % 26
                        pt.append(ALPHA[p_val])
                        key_stream.append(p_val)
                    record("".join(pt), f"F5_AUTOKEY|{dname}|{oname}|k={''.join(ALPHA[x] for x in kw_tup)}")

            # Periodic Vigenère p = 3, 5, 8 (compared against shuffled control)
            for p in (3, 5, 8):
                q_opt, key_opt, dec_opt = solve_periodic_quadgram(c_nums, p, ef.q_table, beaufort=False, restarts=6)
                record(dec_opt, f"F5_VIG_OPT|{dname}|{oname}|p={p}|key={key_opt}")

    dt = time.time() - t0
    print(f"\n================================================================================")
    print(f" RESULTS ON EVEN-LENGTH BLOCKS ({total_tests:,} TESTS IN {dt:.2f}s)")
    print("================================================================================")
    print("  (Real English reference C2: z_adj = +30.0, q = -4.3268, cov4 = 75.3% | Real threshold: z_adj > +10.0)\n")
    print("  --- TOP 10 OVERALL (WITHOUT '-E/-S/-D/-T' ENDING BIAS) ---")
    for rk, (z, q, ln, tag, txt) in enumerate(top_clean[:10], 1):
        cov4, w4 = ef.dp_word_segmentation(txt)
        print(f"    #{rk:02d} | len={ln:3d} | z_adj={z:+5.2f} | q={q:.4f} | cov4={cov4:5.1f}% | {tag}")
        print(f"          words4={w4[:7]} | sample={txt[:72]}")

    print("\n  --- TOP 3 UNDER LAST-LETTER RULE ('LAST') ---")
    for rk, (z, q, ln, tag, txt) in enumerate(top_last[:3], 1):
        cov4, w4 = ef.dp_word_segmentation(txt)
        print(f"    #{rk:02d} | len={ln:3d} | z_adj={z:+5.2f} | q={q:.4f} | cov4={cov4:5.1f}% | {tag}")
        print(f"          words4={w4[:7]} | sample={txt[:72]}")


if __name__ == "__main__":
    main()
