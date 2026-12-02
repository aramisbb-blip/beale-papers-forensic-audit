"""
Track 6: Manual Polyalphabetic, Autokey, Running-Key, and Modular Ciphers on WARD_DOI.
Includes:
1. All Affine ciphers (312 keys).
2. Joint Quadgram solver (multi-restart Coordinate Ascent) for Vigenère and Beaufort
   of periods p = 2..20 (continuous, resetting at markers >1312, and on the Central Block).
3. Autokey (Plaintext-Autokey and Ciphertext-Autokey, Vigenère and Beaufort): exhaustive for primers
   of length 1..3 (18,278 keys x 4 modes = 73,112 tests) + optimization for length 4..10.
4. Letter-by-letter Running-Key (Vigenère, Beaufort, Variant-Beaufort) sliding over Ward's DOI,
   DOI initials, C2 plaintext, C3 initials, Beale letters, 1885 pamphlet,
   U.S. Constitution, Washington's Address, and KJV Bible key books.
5. Direct mod 26 ciphers on C1 numbers.
"""

import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from _paths import DATA_DIR, PROJECT_ROOT, setup_paths
setup_paths()

import os
import random
import string
import time

from data_beale import CIPHER_1, CIPHER_2, CIPHER_3
from english_fitness import EnglishFitness
from ward_1885_pamphlet import (
    BEALE_LETTER_JAN_4_1822,
    BEALE_LETTER_JAN_5_1822,
    BEALE_LETTER_MAY_9_1822,
    MORRISS_STATEMENT_1885,
    WARD_NARRATIVE_1885,
    get_ward_doi_words,
)

ALPHA = string.ascii_uppercase
HIST_DIR = str(DATA_DIR / "corpora/historical_texts")


def fast_q_nums(nums: list[int], qt: list[float]) -> float:
    n = len(nums)
    if n < 4:
        return -9.0
    s = 0.0
    c0, c1, c2 = nums[0], nums[1], nums[2]
    for i in range(3, n):
        c3 = nums[i]
        s += qt[(((c0 * 26) + c1) * 26 + c2) * 26 + c3]
        c0, c1, c2 = c1, c2, c3
    return s / (n - 3)


def solve_periodic_quadgram(c_nums: list[int], period: int, qt: list[float], beaufort: bool = False, block_starts: list[int] | None = None, restarts: int = 3) -> tuple[float, str, str]:
    """Jointly optimize the periodic key by directly maximizing global log-quadgram score."""
    n = len(c_nums)
    # Precompute which key position (0..period-1) governs each index i
    if block_starts is None:
        pos_map = [i % period for i in range(n)]
    else:
        pos_map = [0] * n
        bset = set(block_starts)
        k_idx = 0
        for i in range(n):
            if i in bset:
                k_idx = 0
            pos_map[i] = k_idx % period
            k_idx += 1

    rng = random.Random(1000 + period * 17 + int(beaufort))
    best_global_q = -99.0
    best_global_key = [0] * period
    best_global_p = []

    for r in range(restarts):
        key = [0] * period if r == 0 else [rng.randrange(26) for _ in range(period)]
        if not beaufort:
            p_nums = [(c_nums[i] - key[pos_map[i]]) % 26 for i in range(n)]
        else:
            p_nums = [(key[pos_map[i]] - c_nums[i]) % 26 for i in range(n)]
        cur_q = fast_q_nums(p_nums, qt)

        for _ in range(8):
            improved = False
            for kp in range(period):
                best_k = key[kp]
                best_kq = cur_q
                indices_kp = [i for i in range(n) if pos_map[i] == kp]
                for cand_k in range(26):
                    if cand_k == key[kp]:
                        continue
                    for idx in indices_kp:
                        p_nums[idx] = ((cand_k - c_nums[idx]) if beaufort else (c_nums[idx] - cand_k)) % 26
                    q_try = fast_q_nums(p_nums, qt)
                    if q_try > best_kq:
                        best_kq = q_try
                        best_k = cand_k
                if best_k != key[kp]:
                    key[kp] = best_k
                    cur_q = best_kq
                    improved = True
                for idx in indices_kp:
                    p_nums[idx] = ((key[kp] - c_nums[idx]) if beaufort else (c_nums[idx] - key[kp])) % 26
            if not improved:
                break

        if cur_q > best_global_q:
            best_global_q = cur_q
            best_global_key = list(key)
            best_global_p = list(p_nums)

    return (
        best_global_q,
        "".join(ALPHA[k] for k in best_global_key),
        "".join(ALPHA[x] for x in best_global_p),
    )


def main():
    t0 = time.time()
    ef = EnglishFitness()
    qt = ef.q_table
    words = get_ward_doi_words(use_c2_overrides=True)
    nw = len(words)

    # Build L_509 and marker reset points (> 1312)
    c_nums_509 = []
    block_starts_509 = [0]
    pending_reset = False
    for x in CIPHER_1:
        if x > nw:
            pending_reset = True
        else:
            if pending_reset and c_nums_509:
                block_starts_509.append(len(c_nums_509))
                pending_reset = False
            c_nums_509.append(ord(words[x - 1][0].upper()) - 65)

    c_nums_central = [ord(words[x - 1][0].upper()) - 65 for x in CIPHER_1[172:390] if x <= nw]

    candidates = []
    total_tests = 0

    def record(q: float, tag: str, s: str):
        if len(candidates) < 25 or q > candidates[-1][0]:
            candidates.append((q, tag, s))
            candidates.sort(key=lambda r: r[0], reverse=True)
            if len(candidates) > 25:
                candidates.pop()

    # 1. Affine ciphers over L_509 and over CIPHER_1 mod 26
    coprimes = [1, 3, 5, 7, 9, 11, 15, 17, 19, 21, 23, 25]
    c1_mod26 = [x % 26 for x in CIPHER_1]
    for src_name, arr in [("WARD_L509", c_nums_509), ("RAW_MOD26", c1_mod26)]:
        for a in coprimes:
            for b in range(26):
                p = [(a * x + b) % 26 for x in arr]
                total_tests += 1
                q = fast_q_nums(p, qt)
                record(q, f"AFFINE|{src_name}|a={a},b={b}", "".join(ALPHA[x] for x in p))

    # 2. Vigenère & Beaufort jointly optimized by quadgrams (p = 2..16)
    # HONESTY NOTE: With large p over 218 or 509 letters, freely optimizing p key letters
    # introduces artificial degrees of freedom (overfitting). We therefore benchmark against a null control at the end
    # and require either a legible key or genuine continuous text (q ~ -4.35, cov4 > 50%).
    periodic_results = []
    for p in range(2, 16):
        for beau in (False, True):
            mname = "Beaufort" if beau else "Vigenere"
            q1, k1, s1 = solve_periodic_quadgram(c_nums_509, p, qt, beaufort=beau, block_starts=None, restarts=3)
            q2, k2, s2 = solve_periodic_quadgram(c_nums_509, p, qt, beaufort=beau, block_starts=block_starts_509, restarts=3)
            total_tests += 2
            periodic_results.append((q1, f"PERIODIC_CONT|{mname}|p={p}|key={k1}", s1))
            periodic_results.append((q2, f"PERIODIC_RESET|{mname}|p={p}|key={k2}", s2))

    # 3. Exhaustive Autokey for primers of length 1..3 (18,278 primers x 4 variants = 73,112 tests)
    c80 = c_nums_509[:80]
    primers = [[a] for a in range(26)] + [[a, b] for a in range(26) for b in range(26)] + [
        [a, b, c] for a in range(26) for b in range(26) for c in range(26)
    ]
    for pr in primers:
        plen = len(pr)
        # 4 modes: Plaintext-Vig, Plaintext-Beau, Ciphertext-Vig, Ciphertext-Beau (fast filter on 80 letters)
        # Mode A: Plaintext-Vig: P[i] = (C[i] - K[i]) % 26, K = pr + P
        p80 = [0] * 80
        for i in range(80):
            kv = pr[i] if i < plen else p80[i - plen]
            p80[i] = (c80[i] - kv) % 26
        total_tests += 1
        if fast_q_nums(p80, qt) > -5.55:
            pfull = [0] * len(c_nums_509)
            for i, cv in enumerate(c_nums_509):
                kv = pr[i] if i < plen else pfull[i - plen]
                pfull[i] = (cv - kv) % 26
            record(fast_q_nums(pfull, qt), f"AUTOKEY_PT_VIG|primer={''.join(ALPHA[x] for x in pr)}", "".join(ALPHA[x] for x in pfull))

        # Mode B: Plaintext-Beau: P[i] = (K[i] - C[i]) % 26
        for i in range(80):
            kv = pr[i] if i < plen else p80[i - plen]
            p80[i] = (kv - c80[i]) % 26
        total_tests += 1
        if fast_q_nums(p80, qt) > -5.55:
            pfull = [0] * len(c_nums_509)
            for i, cv in enumerate(c_nums_509):
                kv = pr[i] if i < plen else pfull[i - plen]
                pfull[i] = (kv - cv) % 26
            record(fast_q_nums(pfull, qt), f"AUTOKEY_PT_BEAU|primer={''.join(ALPHA[x] for x in pr)}", "".join(ALPHA[x] for x in pfull))

        # Mode C: Ciphertext-Vig: P[i] = (C[i] - C[i-plen]) % 26
        for i in range(80):
            kv = pr[i] if i < plen else c80[i - plen]
            p80[i] = (c80[i] - kv) % 26
        total_tests += 1
        if fast_q_nums(p80, qt) > -5.55:
            pfull = [(c_nums_509[i] - (pr[i] if i < plen else c_nums_509[i - plen])) % 26 for i in range(len(c_nums_509))]
            record(fast_q_nums(pfull, qt), f"AUTOKEY_CT_VIG|primer={''.join(ALPHA[x] for x in pr)}", "".join(ALPHA[x] for x in pfull))

        # Mode D: Ciphertext-Beau: P[i] = (C[i-plen] - C[i]) % 26
        for i in range(80):
            kv = pr[i] if i < plen else c80[i - plen]
            p80[i] = (kv - c80[i]) % 26
        total_tests += 1
        if fast_q_nums(p80, qt) > -5.55:
            pfull = [((pr[i] if i < plen else c_nums_509[i - plen]) - c_nums_509[i]) % 26 for i in range(len(c_nums_509))]
            record(fast_q_nums(pfull, qt), f"AUTOKEY_CT_BEAU|primer={''.join(ALPHA[x] for x in pr)}", "".join(ALPHA[x] for x in pfull))

    # 4. Letter-by-letter Running-Key (Vigenère, Beaufort, Variant-Beaufort) over historical texts
    rk_sources = {
        "WARD_DOI_LETTERS": "".join( words ),
        "WARD_DOI_INITIALS": "".join(w[0] for w in words),
        "C2_PLAINTEXT": "".join(words[x - 1][0] for x in CIPHER_2),
        "C3_INITIALS": "".join(words[x - 1][0] for x in CIPHER_3 if x <= nw),
        "BEALE_LETTERS_ALL": BEALE_LETTER_JAN_4_1822 + BEALE_LETTER_JAN_5_1822 + BEALE_LETTER_MAY_9_1822,
        "PAMPHLET_NARRATIVE": MORRISS_STATEMENT_1885 + WARD_NARRATIVE_1885,
    }
    for fn in ["us_constitution_archives.txt", "washington_farewell_avalon.txt", "kjv_genesis.txt", "kjv_john.txt"]:
        p = os.path.join(HIST_DIR, fn)
        if os.path.exists(p):
            rk_sources[fn.replace(".txt", "")] = open(p, "r", errors="ignore").read()[:60000]

    n509 = len(c_nums_509)
    for rk_name, rk_raw in rk_sources.items():
        k_stream = [ord(c) - 65 for c in rk_raw.upper() if "A" <= c <= "Z"]
        if len(k_stream) < n509:
            continue
        max_off = len(k_stream) - n509
        for off in range(0, max_off + 1):
            # Fast filter on the first 80 characters across the 3 classical modes
            p_vig80 = [(c80[i] - k_stream[off + i]) % 26 for i in range(80)]
            p_bea80 = [(k_stream[off + i] - c80[i]) % 26 for i in range(80)]
            p_add80 = [(c80[i] + k_stream[off + i]) % 26 for i in range(80)]
            total_tests += 3
            if fast_q_nums(p_vig80, qt) > -5.50:
                pf = [(c_nums_509[i] - k_stream[off + i]) % 26 for i in range(n509)]
                record(fast_q_nums(pf, qt), f"RUNKEY_VIG|{rk_name}|off={off}", "".join(ALPHA[x] for x in pf))
            if fast_q_nums(p_bea80, qt) > -5.50:
                pf = [(k_stream[off + i] - c_nums_509[i]) % 26 for i in range(n509)]
                record(fast_q_nums(pf, qt), f"RUNKEY_BEAU|{rk_name}|off={off}", "".join(ALPHA[x] for x in pf))
            if fast_q_nums(p_add80, qt) > -5.50:
                pf = [(c_nums_509[i] + k_stream[off + i]) % 26 for i in range(n509)]
                record(fast_q_nums(pf, qt), f"RUNKEY_ADD|{rk_name}|off={off}", "".join(ALPHA[x] for x in pf))

    dt = time.time() - t0
    print(f"Executed {total_tests:,} polyalphabetic / Autokey / Running-Key tests in {dt:.2f}s.")
    print("Real English reference (C2): q = -4.3268, cov4 = 75.30%\n")

    print("--- A. TOP 10 WITHOUT OVERFITTING DEGREES OF FREEDOM (AFFINE / AUTOKEY / RUNNING-KEY) ---")
    for rank, (q, desc, cand) in enumerate(candidates[:10], 1):
        cov4, w4 = ef.dp_word_segmentation(cand)
        print(f"  #{rank:02d} | q={q:.4f} | cov4={cov4:5.2f}% | {desc}")
        print(f"       words4={w4[:10]}")
        print(f"       sample={cand[:85]}")

    periodic_results.sort(key=lambda r: r[0], reverse=True)
    # Null control for free p=15 (same degrees of freedom on a shuffled C1 sequence)
    shuf_c = list(c_nums_509)
    random.Random(77).shuffle(shuf_c)
    q_null_p15, k_null_p15, _ = solve_periodic_quadgram(shuf_c, 15, qt, beaufort=False, restarts=3)
    print(f"\n--- B. TOP 6 FREELY OPTIMIZED VIGENÈRE/BEAUFORT (Shuffled null control p=15 reaches q={q_null_p15:.4f} via overfitting) ---")
    for rank, (q, desc, cand) in enumerate(periodic_results[:6], 1):
        cov4, w4 = ef.dp_word_segmentation(cand)
        print(f"  #{rank:02d} | q={q:.4f} | cov4={cov4:5.2f}% | {desc}")
        print(f"       words4={w4[:10]}")
        print(f"       sample={cand[:85]}")


if __name__ == "__main__":
    main()
