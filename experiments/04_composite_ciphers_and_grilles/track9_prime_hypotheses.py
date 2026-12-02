"""
Track 9: Manual Hypotheses Based on Prime Numbers over Cipher 1 and WARD_DOI.
Comprehensively and rigorously evaluates:
1. Extraction of PRIME POSITIONS (1-based and 0-based; global and resetting per block).
2. Filtering of PRIME VALUES (the 90 primes of C1) and COMPOSITE VALUES (the remaining 430).
3. Prime ordinal index pi(p) (2->1, 3->2, 5->3...):
   - Over the 90 primes of C1 -> word k in WARD_DOI and letter (k-1) mod 26.
   - Prime-counting function pi(n) over all 520 numbers -> word pi(n) in WARD_DOI.
   - N-th prime p_n for each number in C1 -> mod 1312 in WARD_DOI.
   - Least prime factor, greatest prime factor, and sum of prime factors -> WARD_DOI / mod 26.
4. Sequence of prime numbers (2, 3, 5, 7, 11...) as KEY (addition/subtraction):
   - In numeric space before WARD_DOI (continuous, resetting at markers >1312 and >=1000,
     and short cycles of the first 4, 5, 7, 10, 13, 26 primes).
   - In alphabetic space after WARD_DOI ((L +- prime[i]) mod 26, continuous and resetting).
"""

import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from _paths import DATA_DIR, PROJECT_ROOT, setup_paths
setup_paths()

import string
from data_beale import CIPHER_1
from english_fitness import EnglishFitness
from track5_grille_skip_transposition import z_score_length_adjusted
from ward_1885_pamphlet import get_ward_doi_words

ALPHA = string.ascii_uppercase


def sieve_primes(limit: int) -> tuple[list[int], set[int], dict[int, int]]:
    is_p = [True] * (limit + 1)
    is_p[0] = is_p[1] = False
    for i in range(2, int(limit**0.5) + 1):
        if is_p[i]:
            for j in range(i * i, limit + 1, i):
                is_p[j] = False
    primes = [i for i, v in enumerate(is_p) if v]
    pset = set(primes)
    p_ord = {p: idx + 1 for idx, p in enumerate(primes)}  # 2->1, 3->2, 5->3...
    return primes, pset, p_ord


def prime_factors(n: int) -> list[int]:
    if n < 2:
        return [1]
    facs = []
    d = 2
    x = n
    while d * d <= x:
        while x % d == 0:
            facs.append(d)
            x //= d
        d += 1
    if x > 1:
        facs.append(x)
    return facs


def segment_blocks(nums: list[int], threshold: int) -> list[list[int]]:
    blocks = []
    cur = []
    for x in nums:
        if x >= threshold:
            if cur:
                blocks.append(cur)
                cur = []
        else:
            cur.append(x)
    if cur:
        blocks.append(cur)
    return blocks


def main():
    ef = EnglishFitness()
    words = get_ward_doi_words(use_c2_overrides=True)
    nw = len(words)
    primes, pset, p_ord = sieve_primes(35000)

    c1 = CIPHER_1
    c1_509 = [x for x in c1 if x <= nw]
    l_520 = "".join(words[(x - 1) % nw][0].upper() for x in c1)
    l_509 = "".join(words[x - 1][0].upper() for x in c1_509)

    direct_showcase = []
    all_results = []

    def evaluate(s: str, tag: str, showcase: bool = False):
        clean = "".join(c for c in s.upper() if "A" <= c <= "Z")
        if len(clean) < 18:
            return
        q = ef.quadgram_per_char(clean)
        z = z_score_length_adjusted(q, len(clean))
        cov4, w4 = ef.dp_word_segmentation(clean)
        entry = (z, q, cov4, w4, tag, clean)
        all_results.append(entry)
        if showcase:
            direct_showcase.append(entry)
        # Also test reverse reading
        rev = clean[::-1]
        qr = ef.quadgram_per_char(rev)
        zr = z_score_length_adjusted(qr, len(rev))
        cov4r, w4r = ef.dp_word_segmentation(rev)
        all_results.append((zr, qr, cov4r, w4r, tag + "|REV", rev))

    # =========================================================================
    # FAMILY 1: PRIME POSITIONS (2, 3, 5, 7, 11...)
    # =========================================================================
    pos_1based_520 = "".join(l_520[i - 1] for i in range(1, len(l_520) + 1) if i in pset)
    pos_0based_520 = "".join(l_520[i] for i in range(len(l_520)) if i in pset)
    pos_1based_509 = "".join(l_509[i - 1] for i in range(1, len(l_509) + 1) if i in pset)
    pos_0based_509 = "".join(l_509[i] for i in range(len(l_509)) if i in pset)

    evaluate(pos_1based_520, "1_PRIME_POS|1based_over_520", showcase=True)
    evaluate(pos_0based_520, "1_PRIME_POS|0based_over_520", showcase=True)
    evaluate(pos_1based_509, "1_PRIME_POS|1based_over_509_valid", showcase=True)
    evaluate(pos_0based_509, "1_PRIME_POS|0based_over_509_valid")

    # Prime positions resetting in each block (>1312 and >=1000)
    for th_name, th in [("gt1312", nw + 1), ("ge1000", 1000)]:
        blocks = segment_blocks(c1, th)
        s_blk = "".join(
            words[(b[i - 1] - 1) % nw][0].upper()
            for b in blocks
            for i in range(1, len(b) + 1)
            if i in pset
        )
        evaluate(s_blk, f"1_PRIME_POS|reset_per_block_{th_name}", showcase=True)

    # =========================================================================
    # FAMILY 2: PRIME VALUES vs COMPOSITE VALUES
    # =========================================================================
    prime_vals = [x for x in c1 if x in pset]
    comp_vals = [x for x in c1 if x not in pset and x <= nw]

    s_pvals_doi = "".join(words[(x - 1) % nw][0].upper() for x in prime_vals)
    s_pvals_last = "".join(words[(x - 1) % nw][-1].upper() for x in prime_vals)
    s_cvals_doi = "".join(words[x - 1][0].upper() for x in comp_vals)

    evaluate(s_pvals_doi, f"2_PRIME_VALS|90_primes_1st_WARD_DOI", showcase=True)
    evaluate(s_pvals_last, f"2_PRIME_VALS|90_primes_last_WARD_DOI")
    evaluate(s_cvals_doi, f"2_COMP_VALS|419_nonprimes_1st_WARD_DOI", showcase=True)

    # =========================================================================
    # FAMILY 3: PRIME ORDINAL INDEX pi(p), N-TH PRIME p_n, AND PRIME FACTORS
    # =========================================================================
    # 3A: For the 90 primes in C1, use their prime ordinal index (2->1, 3->2, 5->3...)
    s_pord_doi = "".join(words[(p_ord[x] - 1) % nw][0].upper() for x in prime_vals)
    s_pord_az1 = "".join(ALPHA[(p_ord[x] - 1) % 26] for x in prime_vals)
    s_pord_az0 = "".join(ALPHA[p_ord[x] % 26] for x in prime_vals)
    evaluate(s_pord_doi, "3_PRIME_ORD|90_primes_pi(p)_in_WARD_DOI", showcase=True)
    evaluate(s_pord_az1, "3_PRIME_ORD|90_primes_(pi(p)-1)_mod26", showcase=True)
    evaluate(s_pord_az0, "3_PRIME_ORD|90_primes_pi(p)_mod26")

    # 3B: Prime-counting function pi(n) over ALL 520 numbers in C1 (count of primes <= n)
    pi_counts = []
    # Precompute pi(n) up to 3000
    pi_table = [0] * 3001
    cnt = 0
    for k in range(3001):
        if k in pset:
            cnt += 1
        pi_table[k] = cnt
    s_pi_all_doi = "".join(words[(pi_table[x] - 1) % nw][0].upper() for x in c1 if pi_table[x] > 0)
    s_pi_all_az = "".join(ALPHA[(pi_table[x] - 1) % 26] for x in c1 if pi_table[x] > 0)
    evaluate(s_pi_all_doi, "3_PI_COUNT_ALL|pi(C1[i])_in_WARD_DOI", showcase=True)
    evaluate(s_pi_all_az, "3_PI_COUNT_ALL|(pi(C1[i])-1)_mod26")

    # 3C: N-th prime p_{C1[i]} mod 1312 in WARD_DOI
    s_nth_prime = "".join(words[(primes[x - 1] - 1) % nw][0].upper() for x in c1)
    evaluate(s_nth_prime, "3_NTH_PRIME|prime[C1[i]]_mod1312_WARD_DOI", showcase=True)

    # 3D: Least prime factor, greatest prime factor, and sum of prime factors
    min_fp = [prime_factors(x)[0] for x in c1]
    max_fp = [prime_factors(x)[-1] for x in c1]
    sum_fp = [sum(prime_factors(x)) for x in c1]
    evaluate("".join(words[(v - 1) % nw][0].upper() for v in min_fp), "3_FACTORS|least_prime_factor_WARD_DOI")
    evaluate("".join(words[(v - 1) % nw][0].upper() for v in max_fp), "3_FACTORS|greatest_prime_factor_WARD_DOI", showcase=True)
    evaluate("".join(words[(v - 1) % nw][0].upper() for v in sum_fp), "3_FACTORS|sum_prime_factors_WARD_DOI")
    evaluate("".join(ALPHA[(v - 1) % 26] for v in max_fp), "3_FACTORS|greatest_prime_factor_mod26")

    # 3E: Sub-dictionary formed exclusively by words at prime positions in WARD_DOI
    prime_doi_words = [words[i - 1] for i in range(1, nw + 1) if i in pset]  # 214 words
    evaluate("".join(prime_doi_words[(x - 1) % len(prime_doi_words)][0].upper() for x in c1), "3_SUBDICT|WARD_DOI_prime_words_only")

    # =========================================================================
    # FAMILY 4: PRIME SEQUENCE AS ADDITION/SUBTRACTION KEY (NUMERIC AND ALPHABETIC)
    # =========================================================================
    # 4A: In numeric space before WARD_DOI (continuous and cyclic of length L)
    for cycle_len in [0, 4, 5, 7, 8, 10, 13, 26]:
        p_key = primes[:520] if cycle_len == 0 else primes[:cycle_len]
        kl = len(p_key)
        lbl = "continuous" if cycle_len == 0 else f"cycle_{cycle_len}"

        sub_seq = [((c1_509[i] - p_key[i % kl] - 1) % nw) + 1 for i in range(len(c1_509))]
        add_seq = [((c1_509[i] + p_key[i % kl] - 1) % nw) + 1 for i in range(len(c1_509))]
        abs_seq = [abs(c1_509[i] - p_key[i % kl]) for i in range(len(c1_509)) if abs(c1_509[i] - p_key[i % kl]) > 0]

        evaluate("".join(words[v - 1][0].upper() for v in sub_seq), f"4_NUM_KEY|C1-primes({lbl})_WARD_DOI", showcase=(cycle_len == 0))
        evaluate("".join(words[v - 1][0].upper() for v in add_seq), f"4_NUM_KEY|C1+primes({lbl})_WARD_DOI", showcase=(cycle_len == 0))
        evaluate("".join(words[(v - 1) % nw][0].upper() for v in abs_seq), f"4_NUM_KEY|abs(C1-primes({lbl}))_WARD_DOI")

    # 4B: In numeric space with prime RESET (2, 3, 5, 7...) at each marker (>1312 and >=1000)
    for th_name, th in [("gt1312", nw + 1), ("ge1000", 1000)]:
        blocks = segment_blocks(c1, th)
        sub_res = []
        add_res = []
        for b in blocks:
            for j, x in enumerate(b):
                sub_res.append(words[(x - primes[j] - 1) % nw][0].upper())
                add_res.append(words[(x + primes[j] - 1) % nw][0].upper())
        evaluate("".join(sub_res), f"4_NUM_KEY_RESET|C1-primes_reset_{th_name}", showcase=(th_name == "gt1312"))
        evaluate("".join(add_res), f"4_NUM_KEY_RESET|C1+primes_reset_{th_name}", showcase=(th_name == "gt1312"))

    # 4C: In ALPHABETIC space after extracting WARD_DOI initials ((L +- prime[i]) mod 26)
    l_nums = [ord(c) - 65 for c in l_509]
    evaluate("".join(ALPHA[(l_nums[i] - primes[i]) % 26] for i in range(len(l_nums))), "4_LETTER_KEY|(L_C1-prime[i])_mod26", showcase=True)
    evaluate("".join(ALPHA[(l_nums[i] + primes[i]) % 26] for i in range(len(l_nums))), "4_LETTER_KEY|(L_C1+prime[i])_mod26", showcase=True)
    evaluate("".join(ALPHA[(primes[i] - l_nums[i]) % 26] for i in range(len(l_nums))), "4_LETTER_KEY|(prime[i]-L_C1)_mod26")

    # With alphabetic reset at markers >1312
    blocks_1312 = segment_blocks(c1, nw + 1)
    l_sub_res = []
    l_add_res = []
    for b in blocks_1312:
        for j, x in enumerate(b):
            lv = ord(words[x - 1][0].upper()) - 65
            l_sub_res.append(ALPHA[(lv - primes[j]) % 26])
            l_add_res.append(ALPHA[(lv + primes[j]) % 26])
    evaluate("".join(l_sub_res), "4_LETTER_KEY_RESET|(L_C1-prime[j])_reset_gt1312")
    evaluate("".join(l_add_res), "4_LETTER_KEY_RESET|(L_C1+prime[j])_reset_gt1312")

    # =========================================================================
    # COMPLETE REPORT
    # =========================================================================
    print(f"Evaluated {len(all_results)} prime-number-based variants (including reversals).")
    print("Real English reference (C2): z = +30.0, q = -4.3268, cov4 = 75.30% | True finding threshold: z_adj > +10.0\n")

    print("=== A. DIRECT RESULTS OF EACH PROPOSED EXAMPLE ===")
    for z, q, cov4, w4, tag, txt in direct_showcase:
        print(f"  {tag:46s} | len={len(txt):3d} | z_adj={z:+5.2f} | q={q:.4f} | cov4={cov4:5.2f}%")
        print(f"    sample: {txt[:80]}")
        if w4:
            print(f"    words4: {w4[:8]}")

    all_results.sort(key=lambda r: r[0], reverse=True)
    print("\n=== B. GLOBAL TOP 10 ACROSS ALL PRIME VARIANTS (SORTED BY Z_ADJ) ===")
    for rank, (z, q, cov4, w4, tag, txt) in enumerate(all_results[:10], 1):
        print(f"  #{rank:02d} | len={len(txt):3d} | z_adj={z:+5.2f} | q={q:.4f} | cov4={cov4:5.2f}% | {tag}")
        print(f"       words4={w4[:8]} | sample={txt[:75]}")


if __name__ == "__main__":
    main()
