"""
Letter-Layer Test on C1 (decoded with the 1,320-word DOI).
Evaluates whether L_C1 is compatible with:
1. English frequencies vs. DOI initial-letter frequencies (transposition and monoalphabetic test).
2. Index of Coincidence by period p = 1..30 (Vigenère / polyalphabetic test).
3. Automatic Vigenère / Beaufort attack (periods 1..20) on full C1 and Central Block.
4. Monoalphabetic substitution attack via Simulated Annealing on English bigrams.
"""

import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from _paths import DATA_DIR, PROJECT_ROOT, setup_paths
setup_paths()

import math
import random
import string
from collections import Counter

from data_beale import CIPHER_1, CIPHER_2, CIPHER_3, get_declaration_words
from nlp_scorer import ENGLISH_FREQ, evaluate_plaintext
from analyze_gillogly_window import COMMON_BIGRAMS, bigram_score


ALPHA = string.ascii_uppercase


def letter_ic(text: str) -> float:
    n = len(text)
    if n < 2:
        return 0.0
    c = Counter(text)
    return sum(v * (v - 1) for v in c.values()) / (n * (n - 1))


def pearson(xs: list[float], ys: list[float]) -> float:
    n = len(xs)
    mx = sum(xs) / n
    my = sum(ys) / n
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    dx = math.sqrt(sum((x - mx) ** 2 for x in xs))
    dy = math.sqrt(sum((y - my) ** 2 for y in ys))
    return num / (dx * dy) if dx > 0 and dy > 0 else 0.0


def decode_letters_clean(nums: list[int], words: list[str], mod=False) -> str:
    n_w = len(words)
    out = []
    for x in nums:
        if 1 <= x <= n_w:
            out.append(words[x - 1][0].upper())
        elif mod and x > 0:
            out.append(words[(x - 1) % n_w][0].upper())
    return "".join(out)


def freq_vector(text: str) -> list[float]:
    n = max(1, len(text))
    c = Counter(text)
    return [100.0 * c.get(ch, 0) / n for ch in ALPHA]


def test_frequency_fingerprints(words: list[str]):
    doi_initials = "".join(w[0].upper() for w in words)
    doi_vec = freq_vector(doi_initials)
    eng_vec = [ENGLISH_FREQ[ch.lower()] for ch in ALPHA]

    # Also frequency vector of the first 300 DOI indices (highest-usage zone)
    doi_300_vec = freq_vector(doi_initials[:300])

    print("=== 1. LETTER FREQUENCY FINGERPRINT (ENGLISH vs DOI INITIALS) ===")
    for name, nums in [("C1 (no markers)", CIPHER_1), ("C1 (mod 1320)", CIPHER_1), ("C2", CIPHER_2), ("C3", CIPHER_3)]:
        mod = "mod" in name
        txt = decode_letters_clean(nums, words, mod=mod)
        vec = freq_vector(txt)
        ic = letter_ic(txt)
        r_eng = pearson(vec, eng_vec)
        r_doi = pearson(vec, doi_vec)
        r_doi300 = pearson(vec, doi_300_vec)
        top5 = Counter(txt).most_common(5)
        e_pct = 100.0 * txt.count("E") / len(txt)
        t_pct = 100.0 * txt.count("T") / len(txt)
        a_pct = 100.0 * txt.count("A") / len(txt)
        print(
            f"  {name:22s}: len={len(txt):3d}, IC={ic:.5f} | "
            f"r(English)={r_eng:+.3f}, r(DOI)={r_doi:+.3f}, r(DOI_300)={r_doi300:+.3f}"
        )
        print(f"      E={e_pct:.1f}%, T={t_pct:.1f}%, A={a_pct:.1f}% | Top5={top5}")

    print(f"  Real English ref.    : IC~0.0667 | E=12.7%, T=9.1%, A=8.2%")
    print(f"  Full DOI ref.        : IC={letter_ic(doi_initials):.5f} | E={doi_vec[4]:.1f}%, T={doi_vec[19]:.1f}%, A={doi_vec[0]:.1f}% | Top5={Counter(doi_initials).most_common(5)}")
    print(f"  DOI[:300] ref.       : IC={letter_ic(doi_initials[:300]):.5f} | E={doi_300_vec[4]:.1f}%, T={doi_300_vec[19]:.1f}%, A={doi_300_vec[0]:.1f}%")


def best_caesar_shift(col: str, beaufort=False) -> tuple[int, float, str]:
    best_chi = 1e18
    best_k = 0
    best_dec = ""
    n = len(col)
    if n == 0:
        return 0, 0.0, ""
    for k in range(26):
        if not beaufort:
            dec = [ALPHA[(ord(ch) - 65 - k) % 26] for ch in col]
        else:
            dec = [ALPHA[(k - (ord(ch) - 65)) % 26] for ch in col]
        cnt = Counter(dec)
        chi = 0.0
        for ch in ALPHA:
            exp = (ENGLISH_FREQ[ch.lower()] / 100.0) * n
            obs = cnt.get(ch, 0)
            chi += ((obs - exp) ** 2) / exp
        if chi < best_chi:
            best_chi = chi
            best_k = k
            best_dec = "".join(dec)
    return best_k, best_chi, best_dec


def test_vigenere_periods(words: list[str]):
    print("\n=== 2. INDEX OF COINCIDENCE BY PERIOD (VIGENÈRE / POLYALPHABETIC p=1..26) ===")
    l_c1 = decode_letters_clean(CIPHER_1, words, mod=False)
    l_central = decode_letters_clean(CIPHER_1[172:390], words, mod=False)

    for label, txt in [("Full C1 (510 letters)", l_c1), ("Central Block (218 letters)", l_central)]:
        print(f"\n  [{label}]")
        ic_by_p = []
        for p in range(1, 27):
            cols = [txt[i::p] for i in range(p)]
            mean_ic = sum(letter_ic(c) for c in cols) / p
            ic_by_p.append((mean_ic, p))
        ic_by_p_sorted = sorted(ic_by_p, reverse=True)
        print("    Top 8 periods by mean column IC (English ~0.066, random ~0.0385):")
        for mic, p in ic_by_p_sorted[:8]:
            print(f"      p={p:2d} -> mean_IC={mic:.5f}")

        # Solve Vigenère and Beaufort for p=1..20 and evaluate with bigram_score and nlp_scorer
        best_vig = []
        for beaufort in (False, True):
            mode = "Beaufort" if beaufort else "Vigenere"
            for p in range(1, 21):
                cols = [txt[i::p] for i in range(p)]
                dec_cols = []
                key_chars = []
                for col in cols:
                    k, _, dec = best_caesar_shift(col, beaufort=beaufort)
                    key_chars.append(ALPHA[k])
                    dec_cols.append(dec)
                # Reconstruct
                out = []
                for idx in range(len(txt)):
                    out.append(dec_cols[idx % p][idx // p])
                plain = "".join(out)
                bg = bigram_score(plain)
                ev = evaluate_plaintext(plain)
                best_vig.append((bg, ev["coverage_pct"], mode, "".join(key_chars), plain[:75]))
        best_vig.sort(reverse=True)
        print("    Top 5 Vigenère/Beaufort decryptions (p=1..20) by bigram density (real C2=0.5849):")
        for bg, cov, mode, key, sample in best_vig[:5]:
            print(f"      {mode:8s} p={len(key):2d} key={key:<20s} | bigram={bg:.4f} cov={cov:5.2f}% | '{sample}'")


def test_monoalphabetic_sa(words: list[str], restarts=10, steps=6000):
    print("\n=== 3. MONOALPHABETIC SUBSTITUTION ATTACK (HILL CLIMBING / SA) ON C1 ===")
    l_c1 = decode_letters_clean(CIPHER_1, words, mod=False)
    random.seed(99)

    best_overall = (-1.0, "", "")
    for r in range(restarts):
        perm = list(ALPHA)
        random.shuffle(perm)
        mapping = dict(zip(ALPHA, perm))
        cur_txt = "".join(mapping[c] for c in l_c1)
        cur_bg = bigram_score(cur_txt)

        for step in range(steps):
            a, b = random.sample(ALPHA, 2)
            mapping[a], mapping[b] = mapping[b], mapping[a]
            new_txt = "".join(mapping[c] for c in l_c1)
            new_bg = bigram_score(new_txt)
            temp = max(0.001, 0.05 * (1.0 - step / steps))
            if new_bg > cur_bg or random.random() < math.exp((new_bg - cur_bg) / temp):
                cur_txt = new_txt
                cur_bg = new_bg
                if cur_bg > best_overall[0]:
                    best_overall = (cur_bg, "".join(mapping[k] for k in ALPHA), cur_txt)
            else:
                mapping[a], mapping[b] = mapping[b], mapping[a]

    bg, key_str, plain = best_overall
    ev = evaluate_plaintext(plain)
    print(f"  Best monoalphabetic substitution found ({restarts} restarts):")
    print(f"    bigram={bg:.4f} (real C2=0.5849) | cov={ev['coverage_pct']}% | vowels={ev['vowel_ratio_pct']}%")
    print(f"    words={ev['words_found']}")
    print(f"    sample[0:90]   : '{plain[:90]}'")
    print(f"    sample[180:215] (where DEFGHIIJKLMMNO appeared): '{plain[180:215]}'")


def main():
    words = get_declaration_words()
    test_frequency_fingerprints(words)
    test_vigenere_periods(words)
    test_monoalphabetic_sa(words)


if __name__ == "__main__":
    main()
