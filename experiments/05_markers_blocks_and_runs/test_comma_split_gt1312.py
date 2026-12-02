"""
Exhaustive Test of the Omitted-Comma Hypothesis on 4-Digit Numbers (> 1312 and > 1320).
Proposed rule:
- If the 3rd digit != '0' (1629, 2018, 1317, 2160, 1780, 1496, 1817, 1431): split in the middle -> (AB, CD).
- If the 3rd digit == '0' (1701, 1706, 2906): comma before the last digit -> (ABC, D).

Evaluates both:
- Variant A (> 1312, 11 numbers split -> 531 total numbers, all within 1..1300 in WARD_DOI).
- Variant B (> 1320, the 10 cited numbers -> 530 total numbers = 10x53 = 5x106).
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
from test_strict_no_markers_1320 import SIGNERS_56
from track2_book_ciphers import load_candidate_corpora
from track3_doi_concordance import build_concordance_ranks
from track5_grille_skip_transposition import BACON_24, rail_fence_decrypt, z_score_length_adjusted
from track6_polyalphabetic_polybius import fast_q_nums, solve_periodic_quadgram
from track8_blindspot_audit import sa_columnar_solve
from track9_prime_hypotheses import sieve_primes
from ward_1885_pamphlet import get_ward_doi_words, tokenize_words

ALPHA = string.ascii_uppercase


def split_4digit_comma(x: int) -> tuple[int, int]:
    s = str(x)
    assert len(s) == 4
    if s[2] == "0":
        return int(s[:3]), int(s[3:])
    return int(s[:2]), int(s[2:])


def build_split_sequence(threshold: int) -> tuple[list[int], list[tuple[int, int, tuple[int, int]]]]:
    out = []
    splits_log = []
    for idx, x in enumerate(CIPHER_1):
        if x > threshold:
            p1, p2 = split_4digit_comma(x)
            out.extend([p1, p2])
            splits_log.append((idx, x, (p1, p2)))
        else:
            out.append(x)
    return out, splits_log


def main():
    t0 = time.time()
    ef = EnglishFitness()
    qt = ef.q_table

    ward_1312 = get_ward_doi_words(use_c2_overrides=True)
    ward_ext = ward_1312 + SIGNERS_56
    dunlap_1320 = get_declaration_words()
    primes, pset, _ = sieve_primes(5000)

    seq_531, log_531 = build_split_sequence(1312)
    seq_530, log_530 = build_split_sequence(1320)
    assert len(seq_531) == 531 and len(seq_530) == 530

    print("=== 1. COMMA SPLITTING OF NUMBERS > 1312 ===")
    for orig_pos, orig_val, (p1, p2) in log_531:
        w1, w2 = ward_1312[p1 - 1], ward_1312[p2 - 1]
        note = " (only in >1312)" if orig_val == 1317 else ""
        print(f"  pos={orig_pos:3d} | {orig_val} -> {p1:3d}, {p2:2d} | '{w1}' ({w1[0].upper()}), '{w2}' ({w2[0].upper()}){note}")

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

    variants = [
        ("V531_GT1312", seq_531, ward_1312),
        ("V530_GT1320", seq_530, ward_ext),
        ("V530_DUNLAP", seq_530, dunlap_1320),
    ]

    print("\n=== 2. DIRECT LINEAR READING AFTER INSERTING COMMAS ===")
    for vtag, seq, dw in variants[:2]:
        l_1st = "".join(dw[x - 1][0].upper() for x in seq)
        rep = ef.full_report(l_1st)
        z = z_score_length_adjusted(rep["q_per_char"], len(l_1st))
        print(f"  [{vtag}] len={len(l_1st)} | z_adj={z:+.2f} | q={rep['q_per_char']:.4f} | cov4={rep['cov4_pct']:.2f}% | vowels={rep['vowels_pct']:.1f}%")
        print(f"    sample[0..130]: {l_1st[:130]}")

    for vtag, seq, dw in variants:
        n_seq = len(seq)
        dn = len(dw)
        l_1st = "".join(dw[x - 1][0].upper() for x in seq)
        l_last = "".join(dw[x - 1][-1].upper() for x in seq)
        record(l_1st, f"DIRECT|{vtag}|1st")
        record(l_last, f"DIRECT|{vtag}|last")
        record("".join(dw[x - 1][1] if len(dw[x - 1]) > 1 else dw[x - 1][0] for x in seq), f"DIRECT|{vtag}|2nd")
        record("".join(dw[x - 1][i % len(dw[x - 1])] for i, x in enumerate(seq)), f"DIRECT|{vtag}|cyc_pos")
        record("".join(dw[dn - x][0] for x in seq if x <= dn), f"DIRECT|{vtag}|mirror")

        for d in range(-20, 21):
            if d != 0:
                record("".join(dw[(x - 1 + d) % dn][0] for x in seq), f"OFFSET|{vtag}|d={d}")

        if vtag == "V531_GT1312":
            rfwd, _ = build_concordance_ranks(ward_1312)
            record("".join(ALPHA[(rfwd[x][1] - 1) % 26] for x in seq), f"CONC|{vtag}|rank_az")
            record("".join(ALPHA[(rfwd[x][0] + rfwd[x][1]) % 26] for x in seq), f"CONC|{vtag}|L+r")

        # Exact grids by length (531 = 3*177 = 9*59; 530 = 2*265 = 5*106 = 10*53)
        dims = [(3, 177), (9, 59), (59, 9), (177, 3)] if n_seq == 531 else [(5, 106), (10, 53), (53, 10), (106, 5)]
        for rows, cols in dims:
            grid = [l_1st[r * cols : (r + 1) * cols] for r in range(rows)]
            by_col = "".join(grid[r][c] for c in range(cols) for r in range(rows))
            record(by_col, f"GRID|{vtag}|{rows}x{cols}|cols")
            record(by_col[::-1], f"GRID|{vtag}|{rows}x{cols}|cols_REV")
            gb = [row if r % 2 == 0 else row[::-1] for r, row in enumerate(grid)]
            record("".join(gb[r][c] for c in range(cols) for r in range(rows)), f"GRID|{vtag}|{rows}x{cols}|boustro_cols")

        # Columnar SA over general widths (6, 8, 9, 10, 13, 15, 18, 20, 26)
        if vtag in ("V531_GT1312", "V530_GT1320"):
            for w in [6, 9, 10, 13, 18, 20]:
                _, _, s_sa1 = sa_columnar_solve(l_1st, w, ef, steps=900, seed=531)
                _, _, s_sal = sa_columnar_solve(l_last, w, ef, steps=900, seed=531)
                record(s_sa1, f"COL_SA|{vtag}|1st|W={w}")
                record(s_sal, f"COL_SA|{vtag}|last|W={w}")

            # Skips / Decimation, Rail Fence, and Primes (with the newly shifted alignment!)
            for k in range(2, 26):
                for off in range(k):
                    sub = l_1st[off::k]
                    if len(sub) >= 20:
                        record(sub, f"SKIP|{vtag}|step={k},off={off}")
                        record(sub[::-1], f"SKIP|{vtag}|step={k},off={off}|REV")
            for rails in range(2, 20):
                record(rail_fence_decrypt(l_1st, rails), f"RAILFENCE|{vtag}|rails={rails}")

            record("".join(l_1st[i - 1] for i in range(1, n_seq + 1) if i in pset), f"PRIMES|{vtag}|prime_pos_1b")
            record("".join(dw[x - 1][0].upper() for x in seq if x in pset), f"PRIMES|{vtag}|prime_values")
            record("".join(dw[(seq[i] - primes[i] - 1) % 1312][0].upper() for i in range(n_seq)), f"PRIMES|{vtag}|seq-primes")
            record("".join(dw[(seq[i] + primes[i] - 1) % 1312][0].upper() for i in range(n_seq)), f"PRIMES|{vtag}|seq+primes")

            # Baconian (530 / 5 = 106 exact; first 530 of 531)
            n_bac = (n_seq // 5) * 5
            med = statistics.median(seq[:n_bac])
            for bname, bits in [
                ("even", [x % 2 == 0 for x in seq[:n_bac]]),
                ("ge_med", [x >= med for x in seq[:n_bac]]),
                ("rising", [seq[i] >= seq[i - 1] if i > 0 else False for i in range(n_bac)]),
                ("vowel", [l_1st[i] in "AEIOU" for i in range(n_bac)]),
            ]:
                for inv in (False, True):
                    bv = [not b if inv else b for b in bits]
                    vals = [(bv[i] << 4) | (bv[i + 1] << 3) | (bv[i + 2] << 2) | (bv[i + 3] << 1) | bv[i + 4] for i in range(0, n_bac, 5)]
                    record("".join(ALPHA[v % 26] for v in vals), f"BACON|{vtag}|{bname}|inv={int(inv)}")

            # Numerical differences and cross-operations with C2 / C3 (where +1 from comma changes pairing!)
            record("".join(ward_1312[(seq[i] - seq[i - 1] - 1) % 1312][0] for i in range(1, n_seq)), f"NUM2|{vtag}|diff")
            record("".join(ward_1312[(seq[i] + seq[i - 1] - 1) % 1312][0] for i in range(1, n_seq)), f"NUM2|{vtag}|sum")
            for oname, other in [("C2", CIPHER_2), ("C3", CIPHER_3)]:
                for sh in range(-15, 16):
                    record("".join(ward_1312[(seq[i] - other[(i + sh) % len(other)] - 1) % 1312][0] for i in range(n_seq)), f"CROSS|{vtag}-{oname}|sh={sh}")
                    record("".join(ward_1312[(seq[i] + other[(i + sh) % len(other)] - 1) % 1312][0] for i in range(n_seq)), f"CROSS|{vtag}+{oname}|sh={sh}")

    # Polyalphabetics, Autokey, Key Books, and Running-Key over V531_GT1312 (and V530_GT1320 for Autokey/Books)
    corpora = load_candidate_corpora()
    for vtag, seq, dw in [("V531", seq_531, ward_1312), ("V530", seq_530, ward_ext)]:
        n_s = len(seq)
        c_nums = [ord(dw[x - 1][0].upper()) - 65 for x in seq]
        c80 = c_nums[:80]

        for a in [1, 3, 5, 7, 9, 11, 15, 17, 19, 21, 23, 25]:
            for b in range(26):
                record("".join(ALPHA[(a * x + b) % 26] for x in c_nums), f"AFFINE|{vtag}|a={a},b={b}")

        if vtag == "V531":
            for p in range(2, 16):
                for beau in (False, True):
                    _, k1, s1 = solve_periodic_quadgram(c_nums, p, qt, beaufort=beau, restarts=2)
                    record(s1, f"VIG_QUAD|{vtag}|{'Beau' if beau else 'Vig'}|p={p}|k={k1}")

        # Autokey primers 1..3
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
                pf = [0] * n_s
                for i, cv in enumerate(c_nums):
                    kv = pr[i] if i < plen else pf[i - plen]
                    pf[i] = (cv - kv) % 26
                record("".join(ALPHA[x] for x in pf), f"AUTOKEY|{vtag}|PT_VIG|pr={''.join(ALPHA[x] for x in pr)}")

            for i in range(80):
                kv = pr[i] if i < plen else c80[i - plen]
                p80[i] = (c80[i] - kv) % 26
            total_evals += 1
            if fast_q_nums(p80, qt) > -5.55:
                pf = [(c_nums[i] - (pr[i] if i < plen else c_nums[i - plen])) % 26 for i in range(n_s)]
                record("".join(ALPHA[x] for x in pf), f"AUTOKEY|{vtag}|CT_VIG|pr={''.join(ALPHA[x] for x in pr)}")

        max_req = max(seq)
        for bname, raw in corpora.items():
            bw = tokenize_words(raw)
            if len(bw) >= max_req:
                for rname, fn in [("1st", lambda w: w[0]), ("last", lambda w: w[-1])]:
                    for off in range(0, min(15, len(bw) - max_req + 1)):
                        record("".join(fn(bw[x - 1 + off]).upper() for x in seq), f"BOOK|{vtag}|{bname}|{rname}|off={off}")

            if vtag == "V531":
                k_stream = [ord(c) - 65 for c in raw.upper() if "A" <= c <= "Z"][:30000]
                if len(k_stream) >= n_s:
                    for off in range(0, len(k_stream) - n_s + 1):
                        pv80 = [(c80[i] - k_stream[off + i]) % 26 for i in range(80)]
                        pb80 = [(k_stream[off + i] - c80[i]) % 26 for i in range(80)]
                        total_evals += 2
                        if fast_q_nums(pv80, qt) > -5.50:
                            pf = [(c_nums[i] - k_stream[off + i]) % 26 for i in range(n_s)]
                            record("".join(ALPHA[x] for x in pf), f"RUNKEY_VIG|{vtag}|{bname}|off={off}")
                        if fast_q_nums(pb80, qt) > -5.50:
                            pf = [(k_stream[off + i] - c_nums[i]) % 26 for i in range(n_s)]
                            record("".join(ALPHA[x] for x in pf), f"RUNKEY_BEAU|{vtag}|{bname}|off={off}")

    dt = time.time() - t0
    print(f"\n=== 3. SWEEP SUMMARY ({total_evals:,} TESTS IN {dt:.2f}s) ===")
    print("Real English reference (C2): z = +30.0, q = -4.3268, cov4 = 75.30% | Real discovery threshold: z_adj > +10.0\n")
    print("TOP 12 GLOBAL CANDIDATES WITH INSERTED COMMAS:")
    for rank, (z, q, tag, txt) in enumerate(top_all[:12], 1):
        cov4, w4 = ef.dp_word_segmentation(txt)
        print(f"  #{rank:02d} | len={len(txt):3d} | z_adj={z:+5.2f} | q={q:.4f} | cov4={cov4:5.2f}% | {tag}")
        print(f"       words4={w4[:8]} | sample={txt[:78]}")


if __name__ == "__main__":
    main()
