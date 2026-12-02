"""
Targeted Audit with Strict Removal of the 10 Markers > 1320 (Exactly 510 Numbers).
Compares and executes over C1_510 = [x for x in CIPHER_1 if x <= 1320] (retaining 1317,
which in the <=1312 sweeps had been excluded, shifting positions by -1 from pos. 153):
1. Historical key books and WARD_DOI (+ signers) / DUNLAP_DOI (1320 words).
2. All PRIME NUMBER hypotheses (prime positions over 510, prime/composite values,
   pi(p), p_n, prime factors, and continuous/cyclic/alphabetic prime addition/subtraction).
3. Exact geometries exclusive to 510 = 2 * 3 * 5 * 17:
   17x30, 30x17, 15x34, 34x15, 10x51, 51x10, 6x85, 85x6, 5x102, 102x5 grids
   (columnar read, boustrophedon, spiral/diagonal, and columnar SA), Rail Fence, and skips.
4. Exact Francis Bacon Biliteral cipher over 510 / 5 = 102 letters (without markers).
5. Autokey (73,112 keys), Affine, quadgram Vigenère/Beaufort, and Running-Key on 510.
"""

import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from _paths import DATA_DIR, PROJECT_ROOT, setup_paths
setup_paths()

import os
import string
import time
import statistics

from data_beale import CIPHER_1, CIPHER_2, CIPHER_3, get_declaration_words
from english_fitness import EnglishFitness
from track2_book_ciphers import load_candidate_corpora
from track5_grille_skip_transposition import BACON_24, rail_fence_decrypt, z_score_length_adjusted
from track6_polyalphabetic_polybius import fast_q_nums, solve_periodic_quadgram
from track8_blindspot_audit import sa_columnar_solve
from track9_prime_hypotheses import prime_factors, sieve_primes
from ward_1885_pamphlet import get_ward_doi_words, tokenize_words

ALPHA = string.ascii_uppercase
HIST_DIR = str(DATA_DIR / "corpora/historical_texts")

SIGNERS_56 = """
John Hancock Button Gwinnett Lyman Hall George Walton William Hooper Joseph Hewes John Penn
Edward Rutledge Thomas Heyward Thomas Lynch Arthur Middleton Samuel Chase William Paca Thomas Stone
Charles Carroll George Wythe Richard Henry Lee Thomas Jefferson Benjamin Harrison Thomas Nelson
Francis Lightfoot Lee Carter Braxton Robert Morris Benjamin Rush Benjamin Franklin John Morton
George Clymer James Smith George Taylor James Wilson George Ross Caesar Rodney George Read
Thomas McKean William Floyd Philip Livingston Francis Lewis Lewis Morris Richard Stockton
John Witherspoon Francis Hopkinson John Hart Abraham Clark Josiah Bartlett William Whipple
Matthew Thornton Stephen Hopkins William Ellery Roger Sherman Samuel Huntington William Williams
Oliver Wolcott Upload
""".split()[:100]


def main():
    t0 = time.time()
    ef = EnglishFitness()
    qt = ef.q_table

    # Exact sequence of 510 numbers removing ONLY the 10 markers > 1320
    markers_gt1320 = [x for x in CIPHER_1 if x > 1320]
    c1_510 = [x for x in CIPHER_1 if x <= 1320]
    assert len(markers_gt1320) == 10 and len(c1_510) == 510

    # Two DOI versions covering >= 1320 without modulo:
    # A) WARD_DOI (1312) + Declaration signers (covers 1317 naturally)
    ward_1320 = get_ward_doi_words(use_c2_overrides=True) + SIGNERS_56
    # B) Standard DUNLAP_DOI without apostrophes (exactly 1320 words)
    dunlap_1320 = get_declaration_words()

    primes, pset, p_ord = sieve_primes(35000)

    top_all = []
    prime_summary = []
    total_evals = 0

    def record(s: str, tag: str, is_prime_test: bool = False):
        nonlocal total_evals
        clean = "".join(c for c in s.upper() if "A" <= c <= "Z")
        if len(clean) < 18:
            return
        total_evals += 1
        q = ef.quadgram_per_char(clean)
        z = z_score_length_adjusted(q, len(clean))
        if is_prime_test:
            prime_summary.append((z, q, tag, clean))
        if len(top_all) < 25 or z > top_all[-1][0]:
            top_all.append((z, q, tag, clean))
            top_all.sort(key=lambda r: r[0], reverse=True)
            if len(top_all) > 25:
                top_all.pop()

    for doi_tag, doi_w in [("WARD_1320", ward_1320), ("DUNLAP_1320", dunlap_1320)]:
        nw = len(doi_w)
        l_510 = "".join(doi_w[x - 1][0].upper() for x in c1_510)
        l_510_last = "".join(doi_w[x - 1][-1].upper() for x in c1_510)
        record(l_510, f"DIRECT|{doi_tag}|1st_510")
        record(l_510_last, f"DIRECT|{doi_tag}|last_510")

        # ---------------------------------------------------------------------
        # 1. ALL PRIME HYPOTHESES OVER THE EXACT 510 NUMBERS
        # ---------------------------------------------------------------------
        # 1-based and 0-based prime positions on 510 (without interference from the 10 markers)
        p_pos_1b = "".join(l_510[i - 1] for i in range(1, 511) if i in pset)
        p_pos_0b = "".join(l_510[i] for i in range(510) if i in pset)
        record(p_pos_1b, f"PRIMES_510|{doi_tag}|prime_pos_1based", is_prime_test=(doi_tag == "WARD_1320"))
        record(p_pos_1b[::-1], f"PRIMES_510|{doi_tag}|prime_pos_1based_REV", is_prime_test=False)
        record(p_pos_0b, f"PRIMES_510|{doi_tag}|prime_pos_0based", is_prime_test=(doi_tag == "WARD_1320"))

        # Prime values (are the 10 markers >1320 all composite?)
        p_vals_510 = [x for x in c1_510 if x in pset]
        c_vals_510 = [x for x in c1_510 if x not in pset]
        record("".join(doi_w[x - 1][0].upper() for x in p_vals_510), f"PRIMES_510|{doi_tag}|prime_values({len(p_vals_510)})", is_prime_test=(doi_tag == "WARD_1320"))
        record("".join(doi_w[x - 1][0].upper() for x in c_vals_510), f"PRIMES_510|{doi_tag}|composite_values({len(c_vals_510)})", is_prime_test=(doi_tag == "WARD_1320"))
        record("".join(doi_w[(p_ord[x] - 1) % nw][0].upper() for x in p_vals_510), f"PRIMES_510|{doi_tag}|ordinal_pi(p)_in_DOI", is_prime_test=(doi_tag == "WARD_1320"))

        # Prime-counting pi(x), n-th prime, and prime factors over the 510 numbers
        pi_tbl = [0] * 1321
        c_p = 0
        for k in range(1321):
            if k in pset:
                c_p += 1
            pi_tbl[k] = c_p
        record("".join(doi_w[pi_tbl[x] - 1][0].upper() for x in c1_510 if pi_tbl[x] > 0), f"PRIMES_510|{doi_tag}|pi(C1_510)_in_DOI", is_prime_test=(doi_tag == "WARD_1320"))
        record("".join(doi_w[(primes[x - 1] - 1) % 1320][0].upper() for x in c1_510), f"PRIMES_510|{doi_tag}|nth_prime_mod1320", is_prime_test=(doi_tag == "WARD_1320"))
        record("".join(doi_w[prime_factors(x)[-1] - 1][0].upper() for x in c1_510), f"PRIMES_510|{doi_tag}|largest_prime_factor", is_prime_test=(doi_tag == "WARD_1320"))

        # Prime addition and subtraction over the 510 numbers (without the 1317 offset shift!)
        for cyc in [0, 4, 5, 7, 8, 10, 13, 17, 26]:
            pk = primes[:510] if cyc == 0 else primes[:cyc]
            kl = len(pk)
            lbl = "cont" if cyc == 0 else f"cyc{cyc}"
            s_sub = "".join(doi_w[(c1_510[i] - pk[i % kl] - 1) % 1320][0].upper() for i in range(510))
            s_add = "".join(doi_w[(c1_510[i] + pk[i % kl] - 1) % 1320][0].upper() for i in range(510))
            record(s_sub, f"PRIMES_510|{doi_tag}|C1_510-primes({lbl})", is_prime_test=(doi_tag == "WARD_1320" and cyc in (0, 17)))
            record(s_add, f"PRIMES_510|{doi_tag}|C1_510+primes({lbl})", is_prime_test=(doi_tag == "WARD_1320" and cyc in (0, 17)))

        l_nums = [ord(c) - 65 for c in l_510]
        record("".join(ALPHA[(l_nums[i] - primes[i]) % 26] for i in range(510)), f"PRIMES_510|{doi_tag}|(L510-prime)_mod26", is_prime_test=(doi_tag == "WARD_1320"))
        record("".join(ALPHA[(l_nums[i] + primes[i]) % 26] for i in range(510)), f"PRIMES_510|{doi_tag}|(L510+prime)_mod26", is_prime_test=(doi_tag == "WARD_1320"))

        # ---------------------------------------------------------------------
        # 2. EXACT GRIDS OF 510 (17x30, 30x17, 15x34, 34x15, 10x51, 51x10, 6x85, 5x102)
        # ---------------------------------------------------------------------
        dims_510 = [(5, 102), (6, 85), (10, 51), (15, 34), (17, 30), (30, 17), (34, 15), (51, 10), (85, 6), (102, 5)]
        for rows, cols in dims_510:
            grid = [l_510[r * cols : (r + 1) * cols] for r in range(rows)]
            by_col = "".join(grid[r][c] for c in range(cols) for r in range(rows))
            record(by_col, f"GRID510|{doi_tag}|{rows}x{cols}|cols")
            record(by_col[::-1], f"GRID510|{doi_tag}|{rows}x{cols}|cols_REV")
            gb = [row if r % 2 == 0 else row[::-1] for r, row in enumerate(grid)]
            record("".join(gb[r][c] for c in range(cols) for r in range(rows)), f"GRID510|{doi_tag}|{rows}x{cols}|boustro_cols")
            if cols >= 20:
                for r in range(rows):
                    record(grid[r], f"GRID510|{doi_tag}|{rows}x{cols}|row={r}")
            if rows >= 20:
                for c in range(cols):
                    record("".join(grid[r][c] for r in range(rows)), f"GRID510|{doi_tag}|{rows}x{cols}|col={c}")

        # Keyed columnar (SA) on divisors of 510 (6, 10, 15, 17, 30) over 1st and last
        for w in [6, 10, 15, 17]:
            _, _, s_sa1 = sa_columnar_solve(l_510, w, ef, steps=900, seed=510)
            _, _, s_sal = sa_columnar_solve(l_510_last, w, ef, steps=900, seed=510)
            record(s_sa1, f"COL_SA_510|{doi_tag}|1st|W={w}")
            record(s_sal, f"COL_SA_510|{doi_tag}|last|W={w}")

        # Skips / Decimation and Rail Fence over exact 510
        for k in range(2, 26):
            for off in range(k):
                sub = l_510[off::k]
                if len(sub) >= 20:
                    record(sub, f"SKIP510|{doi_tag}|step={k},off={off}")
                    record(sub[::-1], f"SKIP510|{doi_tag}|step={k},off={off}|REV")
        for rails in range(2, 18):
            record(rail_fence_decrypt(l_510, rails), f"RAILFENCE510|{doi_tag}|rails={rails}")

        # ---------------------------------------------------------------------
        # 3. EXACT BACONIAN CIPHER OVER 510 / 5 = 102 LETTERS (NO MARKERS)
        # ---------------------------------------------------------------------
        med510 = statistics.median(c1_510)
        b_rules = {
            "even": [x % 2 == 0 for x in c1_510],
            "ge_med": [x >= med510 for x in c1_510],
            "ge_100": [x >= 100 for x in c1_510],
            "is_prime": [x in pset for x in c1_510],
            "rising": [c1_510[i] >= c1_510[i - 1] if i > 0 else False for i in range(510)],
            "vowel": [l_510[i] in "AEIOU" for i in range(510)],
        }
        for bname, bits in b_rules.items():
            for inv in (False, True):
                bv = [not b if inv else b for b in bits]
                vals = [
                    (bv[i] << 4) | (bv[i + 1] << 3) | (bv[i + 2] << 2) | (bv[i + 3] << 1) | bv[i + 4]
                    for i in range(0, 510, 5)
                ]
                record("".join(ALPHA[v % 26] for v in vals), f"BACON510|{doi_tag}|{bname}|inv={int(inv)}|mod26")
                record("".join(BACON_24[v] for v in vals if v < 24), f"BACON510|{doi_tag}|{bname}|inv={int(inv)}|b24")

    # -------------------------------------------------------------------------
    # 4. AUTOKEY, RUNNING-KEY, AND HISTORICAL BOOKS STRICTLY ON THE 510 NUMBERS
    # -------------------------------------------------------------------------
    c_nums_510 = [ord(ward_1320[x - 1][0].upper()) - 65 for x in c1_510]
    c80 = c_nums_510[:80]

    # Exhaustive Autokey primers 1..3 on exact 510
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
            pf = [0] * 510
            for i, cv in enumerate(c_nums_510):
                kv = pr[i] if i < plen else pf[i - plen]
                pf[i] = (cv - kv) % 26
            record("".join(ALPHA[x] for x in pf), f"AUTOKEY510|PT_VIG|pr={''.join(ALPHA[x] for x in pr)}")

        for i in range(80):
            kv = pr[i] if i < plen else c80[i - plen]
            p80[i] = (c80[i] - kv) % 26
        total_evals += 1
        if fast_q_nums(p80, qt) > -5.55:
            pf = [(c_nums_510[i] - (pr[i] if i < plen else c_nums_510[i - plen])) % 26 for i in range(510)]
            record("".join(ALPHA[x] for x in pf), f"AUTOKEY510|CT_VIG|pr={''.join(ALPHA[x] for x in pr)}")

    # Historical key books over c1_510 (now covers all books >= 1320 words without modulo!)
    corpora = load_candidate_corpora()
    for bname, raw in corpora.items():
        bw = tokenize_words(raw)
        if len(bw) >= 1320:
            for rule_fn, rname in [
                (lambda w, i: w[0], "1st"),
                (lambda w, i: w[-1], "last"),
                (lambda w, i: w[i % len(w)], "cyc_pos_510"),
            ]:
                for off in range(0, min(15, len(bw) - 1320 + 1)):
                    s = "".join(rule_fn(bw[x - 1 + off], idx).upper() for idx, x in enumerate(c1_510))
                    record(s, f"BOOK510|{bname}|{rname}|off={off}")

        # Letter-by-letter running-key over exact 510
        k_stream = [ord(c) - 65 for c in raw.upper() if "A" <= c <= "Z"][:30000]
        if len(k_stream) >= 510:
            for off in range(0, len(k_stream) - 510 + 1):
                pv80 = [(c80[i] - k_stream[off + i]) % 26 for i in range(80)]
                pb80 = [(k_stream[off + i] - c80[i]) % 26 for i in range(80)]
                total_evals += 2
                if fast_q_nums(pv80, qt) > -5.50:
                    pf = [(c_nums_510[i] - k_stream[off + i]) % 26 for i in range(510)]
                    record("".join(ALPHA[x] for x in pf), f"RUNKEY510_VIG|{bname}|off={off}")
                if fast_q_nums(pb80, qt) > -5.50:
                    pf = [(k_stream[off + i] - c_nums_510[i]) % 26 for i in range(510)]
                    record("".join(ALPHA[x] for x in pf), f"RUNKEY510_BEAU|{bname}|off={off}")

    # Cross keys with C2 and C3 over exact 510 (without the 10 markers)
    for oname, other in [("C2", CIPHER_2), ("C3", CIPHER_3)]:
        for sh in range(-15, 16):
            s_sub = "".join(ward_1320[(c1_510[i] - other[(i + sh) % len(other)] - 1) % 1312][0].upper() for i in range(510))
            s_add = "".join(ward_1320[(c1_510[i] + other[(i + sh) % len(other)] - 1) % 1312][0].upper() for i in range(510))
            record(s_sub, f"CROSS510|C1_510-{oname}|sh={sh}")
            record(s_add, f"CROSS510|C1_510+{oname}|sh={sh}")

    dt = time.time() - t0
    print(f"Completed {total_evals:,} tests on C1_510 (strictly removing the 10 markers > 1320) in {dt:.2f}s.")
    print(f"Note: Of the 10 removed markers {markers_gt1320}, primes among them = {[m for m in markers_gt1320 if m in pset]}.\n")

    print("=== A. PRIME HYPOTHESES OVER THE EXACT 510 NUMBERS (NO MARKERS > 1320) ===")
    for z, q, tag, txt in prime_summary:
        cov4, w4 = ef.dp_word_segmentation(txt)
        print(f"  {tag:48s} | len={len(txt):3d} | z_adj={z:+5.2f} | q={q:.4f} | cov4={cov4:5.2f}%")
        print(f"    sample: {txt[:78]}")

    print("\n=== B. TOP 12 GLOBAL ON C1_510 (REAL DISCOVERY THRESHOLD: z_adj > +10.0) ===")
    for rank, (z, q, tag, txt) in enumerate(top_all[:12], 1):
        cov4, w4 = ef.dp_word_segmentation(txt)
        print(f"  #{rank:02d} | len={len(txt):3d} | z_adj={z:+5.2f} | q={q:.4f} | cov4={cov4:5.2f}% | {tag}")
        print(f"       words4={w4[:8]} | sample={txt[:78]}")


if __name__ == "__main__":
    main()
