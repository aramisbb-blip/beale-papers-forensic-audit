"""
Forensic Statistical Analysis of the Beale Papers (C1, C2, and C3).
Evaluates distributions, digit biases, index of coincidence,
cross-cipher collisions, positional decay relative to the DOI,
block homogeneity, and Gillogly-style alphabetical runs.
"""

import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from _paths import DATA_DIR, PROJECT_ROOT, setup_paths
setup_paths()

import math
import random
import statistics
from collections import Counter

from data_beale import CIPHER_1, CIPHER_2, CIPHER_3, get_declaration_words


def pearson_corr(xs: list[float], ys: list[float]) -> float:
    n = len(xs)
    if n < 2:
        return 0.0
    mx = sum(xs) / n
    my = sum(ys) / n
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    denx = math.sqrt(sum((x - mx) ** 2 for x in xs))
    deny = math.sqrt(sum((y - my) ** 2 for y in ys))
    if denx == 0 or deny == 0:
        return 0.0
    return num / (denx * deny)


def chi2_uniform(counts: list[int]) -> float:
    total = sum(counts)
    k = len(counts)
    if total == 0 or k == 0:
        return 0.0
    expected = total / k
    return sum(((c - expected) ** 2) / expected for c in counts)


def numeric_ic(nums: list[int]) -> float:
    n = len(nums)
    if n < 2:
        return 0.0
    freq = Counter(nums)
    return sum(c * (c - 1) for c in freq.values()) / (n * (n - 1))


def quantile(sorted_vals: list[int], q: float) -> float:
    pos = q * (len(sorted_vals) - 1)
    lo = int(math.floor(pos))
    hi = int(math.ceil(pos))
    if lo == hi:
        return float(sorted_vals[lo])
    return sorted_vals[lo] + (sorted_vals[hi] - sorted_vals[lo]) * (pos - lo)


def describe_cipher(name: str, nums: list[int], doi_len: int) -> dict:
    s = sorted(nums)
    freq = Counter(nums)
    gt_doi = [x for x in nums if x > doi_len]
    ge_1000 = [x for x in nums if x >= 1000]
    le_100 = sum(1 for x in nums if x <= 100)
    le_300 = sum(1 for x in nums if x <= 300)
    ic = numeric_ic(nums)
    return {
        "name": name,
        "N": len(nums),
        "unique": len(freq),
        "diversity": len(freq) / len(nums),
        "min": s[0],
        "q25": quantile(s, 0.25),
        "median": statistics.median(s),
        "mean": statistics.mean(nums),
        "q75": quantile(s, 0.75),
        "max": s[-1],
        "stdev": statistics.stdev(nums),
        "ic": ic,
        "le_100_pct": 100.0 * le_100 / len(nums),
        "le_300_pct": 100.0 * le_300 / len(nums),
        "ge_1000": len(ge_1000),
        "gt_doi": len(gt_doi),
        "gt_doi_vals": gt_doi,
    }


def longest_nondecreasing_alpha_runs(letters: str) -> list[tuple[int, int, str]]:
    """Find all maximal non-decreasing runs (A<=B<=C...) of length >= 5."""
    runs = []
    start = 0
    for i in range(1, len(letters) + 1):
        if i == len(letters) or letters[i] < letters[i - 1] or letters[i] == "?" or letters[i - 1] == "?":
            if i - start >= 5 and "?" not in letters[start:i]:
                runs.append((start, i - 1, letters[start:i]))
            start = i
    return runs


def max_nondecreasing_alpha_run(letters: str) -> int:
    best = 0
    cur = 0
    prev = None
    for ch in letters:
        if ch == "?":
            cur = 0
            prev = None
            continue
        if prev is None or ch >= prev:
            cur += 1
        else:
            cur = 1
        prev = ch
        if cur > best:
            best = cur
    return best


def decode_initials(nums: list[int], words: list[str]) -> str:
    out = []
    n_words = len(words)
    for x in nums:
        if 1 <= x <= n_words:
            out.append(words[x - 1][0].upper())
        else:
            out.append("?")
    return "".join(out)


def analyze_digits(name: str, nums: list[int]):
    last_digits = [x % 10 for x in nums]
    first_digits = [int(str(x)[0]) for x in nums]
    ld_counts = [last_digits.count(d) for d in range(10)]
    fd_counts = [first_digits.count(d) for d in range(1, 10)]
    chi_ld = chi2_uniform(ld_counts)
    evens = sum(1 for x in nums if x % 2 == 0)
    mult5 = sum(1 for x in nums if x % 5 == 0)
    mult10 = sum(1 for x in nums if x % 10 == 0)
    print(f"  {name}:")
    print(f"    Last digit (0..9) : {ld_counts} | Chi2_unif={chi_ld:.2f} (critical p=0.05 -> 16.92, p=0.01 -> 21.67)")
    print(f"    First digit (1..9): {fd_counts}")
    print(f"    Evens={100*evens/len(nums):.1f}%, Mult5={100*mult5/len(nums):.1f}%, Mult10={100*mult10/len(nums):.1f}%")


def analyze_histogram_buckets(name: str, nums: list[int]):
    buckets = [
        ("001-100", 1, 100),
        ("101-200", 101, 200),
        ("201-300", 201, 300),
        ("301-500", 301, 500),
        ("501-800", 501, 800),
        ("801-1320", 801, 1320),
        (">1320", 1321, 10**9),
    ]
    parts = []
    for label, lo, hi in buckets:
        c = sum(1 for x in nums if lo <= x <= hi)
        parts.append(f"{label}:{c}({100*c/len(nums):.1f}%)")
    print(f"  {name}: " + " | ".join(parts))


def analyze_top_numbers(name: str, nums: list[int], words: list[str], top_k=12):
    freq = Counter(nums)
    items = []
    for val, cnt in freq.most_common(top_k):
        w = words[val - 1] if 1 <= val <= len(words) else "OUT_OF_DOI"
        items.append(f"{val}({cnt}x->{w})")
    print(f"  {name} top {top_k}: " + ", ".join(items))


def analyze_adjacent_repeats(name: str, nums: list[int]):
    adj = [(i, nums[i]) for i in range(len(nums) - 1) if nums[i] == nums[i + 1]]
    near5 = sum(
        1
        for i in range(len(nums))
        if any(nums[i] == nums[j] for j in range(i + 1, min(len(nums), i + 6)))
    )
    print(f"  {name}: adjacent equals={len(adj)} {adj[:5]} | repeat within window <=5={near5} ({100*near5/len(nums):.2f}%)")


def analyze_cross_collisions(words: list[str]):
    ciphers = {"C1": CIPHER_1, "C2": CIPHER_2, "C3": CIPHER_3}
    sets = {k: set(v) for k, v in ciphers.items()}
    freqs = {k: Counter(v) for k, v in ciphers.items()}

    print("\n--- 5. COLLISIONS AND CROSS-CORRELATION BETWEEN C1, C2, AND C3 ---")
    pairs = [("C1", "C2"), ("C1", "C3"), ("C2", "C3")]
    for a, b in pairs:
        inter = sets[a] & sets[b]
        union = sets[a] | sets[b]
        jacc = len(inter) / len(union)
        # Expected intersection under uniform sampling over [1..max_common]
        # More informative: over numbers <= 1320 using actual support sizes
        # Compare against uniform random sampling over [1..1320] without replacement:
        sa_1320 = {x for x in sets[a] if x <= 1320}
        sb_1320 = {x for x in sets[b] if x <= 1320}
        inter_1320 = sa_1320 & sb_1320
        exp_uniform = len(sa_1320) * len(sb_1320) / 1320.0

        # Frequency correlation over the union of values <= 1320
        all_vals = sorted(sa_1320 | sb_1320)
        fa = [freqs[a][x] for x in all_vals]
        fb = [freqs[b][x] for x in all_vals]
        corr_union = pearson_corr(fa, fb)

        # Correlation restricted to the intersection
        inter_sorted = sorted(inter_1320)
        fa_i = [freqs[a][x] for x in inter_sorted]
        fb_i = [freqs[b][x] for x in inter_sorted]
        corr_inter = pearson_corr(fa_i, fb_i)

        # Exact positional matches at the same index
        min_len = min(len(ciphers[a]), len(ciphers[b]))
        pos_matches = [(i, ciphers[a][i]) for i in range(min_len) if ciphers[a][i] == ciphers[b][i]]

        print(f"  {a} vs {b}:")
        print(f"    Unique: |{a}|={len(sets[a])}, |{b}|={len(sets[b])} | Total intersection={len(inter)} (Jaccard={jacc:.3f})")
        print(f"    In DOI range (<=1320): intersection={len(inter_1320)} vs uniform expected={exp_uniform:.1f}")
        print(f"    Frequency correlation (union <=1320): r={corr_union:.4f} | (intersection): r={corr_inter:.4f}")
        print(f"    Exact positional collisions ({a}[i]=={b}[i]): {len(pos_matches)} {pos_matches}")

        # Show the most repeated shared numbers across both
        shared_score = sorted(inter, key=lambda x: freqs[a][x] + freqs[b][x], reverse=True)[:10]
        shared_desc = [
            f"{x}({a}:{freqs[a][x]},{b}:{freqs[b][x]}->{words[x-1] if x <= len(words) else 'OUT'})"
            for x in shared_score
        ]
        print("    Top collisions by combined frequency: " + ", ".join(shared_desc))

    triple = sets["C1"] & sets["C2"] & sets["C3"]
    print(f"  Triple intersection |C1 & C2 & C3| = {len(triple)} numbers")


def analyze_gillogly_and_monte_carlo(words: list[str], trials=5000):
    print("\n--- 6. ALPHABETICAL SEQUENCE ANALYSIS (GILLOGLY STYLE) ---")
    random.seed(42)
    for name, nums in [("C1", CIPHER_1), ("C2", CIPHER_2), ("C3", CIPHER_3)]:
        letters = decode_initials(nums, words)
        runs = longest_nondecreasing_alpha_runs(letters)
        max_run = max_nondecreasing_alpha_run(letters)

        # Monte Carlo: shuffle cipher positions while preserving the exact same multiset of numbers
        ge_count = 0
        max_runs_mc = []
        shuffled = list(nums)
        for _ in range(trials):
            random.shuffle(shuffled)
            r = max_nondecreasing_alpha_run(decode_initials(shuffled, words))
            max_runs_mc.append(r)
            if r >= max_run:
                ge_count += 1
        p_val = ge_count / trials
        mc_mean = statistics.mean(max_runs_mc)

        # Also count consecutive non-decreasing pairs (L[i] >= L[i-1])
        valid_pairs = [(letters[i - 1], letters[i]) for i in range(1, len(letters)) if letters[i - 1] != "?" and letters[i] != "?"]
        non_dec_pairs = sum(1 for a, b in valid_pairs if b >= a)
        non_dec_pct = 100.0 * non_dec_pairs / max(1, len(valid_pairs))

        print(f"  {name}: max alphabetical run={max_run} (Monte Carlo mean={mc_mean:.2f}, p={p_val:.4f} over {trials} perm.)")
        print(f"    Consecutive pairs L[i]>=L[i-1]: {non_dec_pairs}/{len(valid_pairs)} ({non_dec_pct:.2f}%, random expected ~52-55%)")
        for s, e, txt in runs:
            print(f"    Run len={len(txt):2d} at pos [{s}:{e}] -> '{txt}' | nums={nums[s:e+1]}")


def analyze_c1_zones(words: list[str]):
    print("\n--- 7. INTERNAL HOMOGENEITY OF C1 ('BIRD' ZONES AND PREAMBLE) ---")
    zones = [
        ("Left Wing (0..169)", CIPHER_1[0:170]),
        ("Central markers (170..171)", CIPHER_1[170:172]),
        ("Central Block (172..389)", CIPHER_1[172:390]),
        ("Closing markers (390..391)", CIPHER_1[390:392]),
        ("Right Wing (392..519)", CIPHER_1[392:520]),
    ]
    for label, seg in zones:
        if len(seg) < 5:
            print(f"  {label}: {seg}")
            continue
        d = describe_cipher(label, seg, len(words))
        print(
            f"  {label:28s}: N={d['N']:3d}, uniq={d['unique']:3d} ({d['diversity']:.2f}), "
            f"med={d['median']:.1f}, mean={d['mean']:.1f}, max={d['max']}, "
            f"<=100:{d['le_100_pct']:.1f}%, IC={d['ic']:.5f}"
        )


def main():
    words = get_declaration_words()
    doi_len = len(words)
    print("=" * 80)
    print(" COMPARATIVE AND FORENSIC STATISTICAL ANALYSIS: C1, C2, AND C3 (CANONICAL CORPUS)")
    print("=" * 80)
    print(f"Aligned DOI (no apostrophes): {doi_len} words")

    print("\n--- 1. DESCRIPTIVE STATISTICS AND INDEX OF COINCIDENCE ---")
    for name, nums in [("C1", CIPHER_1), ("C2", CIPHER_2), ("C3", CIPHER_3)]:
        d = describe_cipher(name, nums, doi_len)
        print(
            f"  {d['name']}: N={d['N']}, Unique={d['unique']} (div={d['diversity']:.3f}), "
            f"min={d['min']}, Q25={d['q25']:.1f}, med={d['median']:.1f}, mean={d['mean']:.1f}, "
            f"Q75={d['q75']:.1f}, max={d['max']}, sd={d['stdev']:.1f}"
        )
        print(
            f"      Numeric IC={d['ic']:.5f} | <=100: {d['le_100_pct']:.1f}% | <=300: {d['le_300_pct']:.1f}% | "
            f">=1000: {d['ge_1000']} | >{doi_len}: {d['gt_doi']} -> {d['gt_doi_vals']}"
        )

    print("\n--- 2. INDEX-RANGE DISTRIBUTION (DECAY ACROSS THE DOI) ---")
    for name, nums in [("C1", CIPHER_1), ("C2", CIPHER_2), ("C3", CIPHER_3)]:
        analyze_histogram_buckets(name, nums)

    print("\n--- 3. DIGIT ANALYSIS (HUMAN BIAS / UNIFORMITY) ---")
    for name, nums in [("C1", CIPHER_1), ("C2", CIPHER_2), ("C3", CIPHER_3)]:
        analyze_digits(name, nums)

    print("\n--- 4. MOST REPEATED NUMBERS AND NEARBY REPETITIONS ---")
    for name, nums in [("C1", CIPHER_1), ("C2", CIPHER_2), ("C3", CIPHER_3)]:
        analyze_top_numbers(name, nums, words)
        analyze_adjacent_repeats(name, nums)

    analyze_cross_collisions(words)
    analyze_gillogly_and_monte_carlo(words, trials=5000)
    analyze_c1_zones(words)


if __name__ == "__main__":
    main()
