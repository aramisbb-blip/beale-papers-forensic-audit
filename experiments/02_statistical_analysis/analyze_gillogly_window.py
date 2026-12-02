"""
Forensic Analysis of Alphabetical Windows (Gillogly Style) and Runs in C1.
Examines:
1. Word-by-word breakdown of [185:212] and runs AABBCC / AABBHL / AMTTTTTT.
2. Letter rarity (e.g., J, K) and occurrence rank within the DOI.
3. Distribution of consecutive identical letters (equal-letter runs) in C1 vs C2 vs C3 vs Monte Carlo.
4. Sweep of constant shifts, positional drift (a*i + b), and short Vigenère keys.
"""

import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from _paths import DATA_DIR, PROJECT_ROOT, setup_paths
setup_paths()

import random
import statistics
from collections import Counter

from data_beale import CIPHER_1, CIPHER_2, CIPHER_3, get_declaration_words
from nlp_scorer import evaluate_plaintext


COMMON_BIGRAMS = {
    "th": 3.56, "he": 3.07, "in": 2.43, "er": 2.05, "an": 1.99,
    "re": 1.85, "on": 1.76, "at": 1.49, "en": 1.45, "nd": 1.35,
    "ti": 1.34, "es": 1.34, "or": 1.28, "te": 1.20, "of": 1.17,
    "ed": 1.17, "is": 1.13, "it": 1.12, "al": 1.09, "ar": 1.07,
    "st": 1.05, "to": 1.04, "nt": 1.04, "ng": 0.95, "se": 0.93,
    "ha": 0.93, "as": 0.87, "ou": 0.87, "io": 0.83, "le": 0.83,
}


def bigram_score(text: str) -> float:
    t = text.lower()
    return sum(COMMON_BIGRAMS.get(t[i : i + 2], 0.0) for i in range(len(t) - 1)) / max(1, len(t) - 1)


def decode_letters(nums: list[int], words: list[str], mod=False) -> str:
    n_w = len(words)
    out = []
    for x in nums:
        if 1 <= x <= n_w:
            out.append(words[x - 1][0].upper())
        elif mod and x > 0:
            out.append(words[(x - 1) % n_w][0].upper())
        else:
            out.append("?")
    return "".join(out)


def inspect_window(words: list[str], start: int, end: int, title: str):
    print(f"\n=== {title} [{start}:{end}] ===")
    # Precompute occurrences of each initial in the DOI
    occ = {}
    for idx, w in enumerate(words, 1):
        ch = w[0].upper()
        occ.setdefault(ch, []).append(idx)

    for i in range(start, min(end, len(CIPHER_1))):
        val = CIPHER_1[i]
        if 1 <= val <= len(words):
            w = words[val - 1]
            ch = w[0].upper()
            rank = occ[ch].index(val) + 1
            total_ch = len(occ[ch])
            print(f"  pos={i:3d} | num={val:4d} | {ch} | word='{w:<15s}' (occurrence {rank}/{total_ch} of '{ch}' in DOI)")
        else:
            print(f"  pos={i:3d} | num={val:4d} | ? | OUT OF DOI")


def analyze_consecutive_equal_runs(words: list[str], trials=5000):
    print("\n=== ANALYSIS OF CONSECUTIVE REPETITIONS OF THE SAME INITIAL (e.g., TTTTTT, AABBCC) ===")
    random.seed(123)
    for name, nums in [("C1", CIPHER_1), ("C2", CIPHER_2), ("C3", CIPHER_3)]:
        letters = decode_letters(nums, words)
        eq_pairs = sum(
            1
            for i in range(1, len(letters))
            if letters[i] == letters[i - 1] and letters[i] != "?"
        )
        # Lengths of identical-letter runs >= 2
        runs = []
        i = 0
        while i < len(letters):
            if letters[i] == "?":
                i += 1
                continue
            j = i + 1
            while j < len(letters) and letters[j] == letters[i]:
                j += 1
            if j - i >= 2:
                runs.append((i, j - i, letters[i] * (j - i)))
            i = j
        max_eq = max((r[1] for r in runs), default=1)
        run_len_dist = Counter(r[1] for r in runs)

        # Monte Carlo with the same numbers shuffled
        mc_eq_pairs = []
        mc_max_eq = []
        shuf = list(nums)
        for _ in range(trials):
            random.shuffle(shuf)
            lt = decode_letters(shuf, words)
            ep = sum(1 for k in range(1, len(lt)) if lt[k] == lt[k - 1] and lt[k] != "?")
            mc_eq_pairs.append(ep)
            best_r = 1
            cur = 1
            for k in range(1, len(lt)):
                if lt[k] == lt[k - 1] and lt[k] != "?":
                    cur += 1
                    if cur > best_r:
                        best_r = cur
                else:
                    cur = 1
            mc_max_eq.append(best_r)

        p_pairs = sum(1 for x in mc_eq_pairs if x >= eq_pairs) / trials
        p_max = sum(1 for x in mc_max_eq if x >= max_eq) / trials
        print(f"  {name}: consecutive equal pairs={eq_pairs} (MC mean={statistics.mean(mc_eq_pairs):.1f}, p={p_pairs:.4f})")
        print(f"      max identical-letter run={max_eq} (MC mean={statistics.mean(mc_max_eq):.2f}, p={p_max:.4f}) | dist={dict(sorted(run_len_dist.items()))}")
        top_runs = sorted(runs, key=lambda r: r[1], reverse=True)[:8]
        print(f"      longest runs: {top_runs}")


def scan_numeric_shifts(words: list[str]):
    print("\n=== CONSTANT SHIFT SWEEP (C1[i] + k) mod 1320 ===")
    n_w = len(words)
    c1_in = [x for x in CIPHER_1 if x <= n_w]
    best = []
    for k in range(-n_w + 1, n_w):
        shifted = [((x - 1 + k) % n_w) + 1 for x in c1_in]
        txt = decode_letters(shifted, words)
        bg = bigram_score(txt)
        best.append((bg, k, txt[:70]))
    best.sort(reverse=True)
    print("  Top 5 constant shifts by English bigram density (real English reference ~1.2-1.4):")
    for bg, k, sample in best[:5]:
        ev = evaluate_plaintext(decode_letters([((x - 1 + k) % n_w) + 1 for x in c1_in], words))
        print(f"    k={k:5d} | bigram={bg:.4f} | cov={ev['coverage_pct']:5.2f}% | vowels={ev['vowel_ratio_pct']:5.2f}% | '{sample}'")


def scan_linear_drift(words: list[str]):
    print("\n=== POSITIONAL DRIFT SWEEP (C1[i] + a*i + b) mod 1320 IN CENTRAL BLOCK [172:390] ===")
    n_w = len(words)
    central = CIPHER_1[172:390]
    best = []
    for a in range(-15, 16):
        for b in range(-30, 31):
            shifted = [((x - 1 + a * idx + b) % n_w) + 1 for idx, x in enumerate(central)]
            txt = decode_letters(shifted, words)
            bg = bigram_score(txt)
            best.append((bg, a, b, txt[:70]))
    best.sort(reverse=True)
    print("  Top 5 (a, b) combinations:")
    for bg, a, b, sample in best[:5]:
        print(f"    a={a:3d}, b={b:3d} | bigram={bg:.4f} | '{sample}'")


def scan_doi_editions_on_window():
    print("\n=== COMPARISON OF WINDOW [186:210] ACROSS DIFFERENT DOI EDITIONS IN 0004 ===")
    base = str(DATA_DIR / "corpora/doi_editions")
    files = [
        ("doi_no_apostrophe_without_names.txt", f"{base}/doi_no_apostrophe_without_names.txt"),
        ("declaration_of_independence_without_names.txt", f"{base}/declaration_of_independence_without_names.txt"),
        ("doi_without_names_headed.txt", f"{base}/doi_without_names_headed.txt"),
    ]
    sub = CIPHER_1[186:210]
    for label, path in files:
        w = open(path).read().split()
        txt = decode_letters(sub, w)
        print(f"  {label:46s} (len={len(w)}): {txt}")


def check_c2_plaintext_as_key():
    print("\n=== TEST: DECRYPTED C2 TEXT AS KEY FOR C1 [186:210] ===")
    path = str(DATA_DIR / "corpora/doi_editions/beale_cipher2_deciphered.txt")
    import re
    w = re.findall(r"[A-Za-z0-9]+", open(path).read().replace("'", ""))
    print(f"  Words in decrypted C2: {len(w)}")
    txt = decode_letters(CIPHER_1[186:210], w, mod=True)
    print(f"  C1[186:210] on decrypted C2 (mod {len(w)}): {txt}")
    full_txt = decode_letters([x for x in CIPHER_1 if x <= 1320], w, mod=True)
    ev = evaluate_plaintext(full_txt)
    print(f"  Full C1 on decrypted C2: bigram={bigram_score(full_txt):.4f}, cov={ev['coverage_pct']}%, sample='{full_txt[:80]}'")


def main():
    words = get_declaration_words()
    inspect_window(words, 186, 210, "MAIN GILLOGLY WINDOW")
    inspect_window(words, 82, 95, "WINDOW 'AABBCCACDDE'")
    inspect_window(words, 470, 483, "WINDOW 'AMTTTTTT'")
    analyze_consecutive_equal_runs(words, trials=3000)
    scan_doi_editions_on_window()
    scan_numeric_shifts(words)
    scan_linear_drift(words)
    check_c2_plaintext_as_key()


if __name__ == "__main__":
    main()
