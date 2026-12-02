"""
Track 7: Comprehensive Forensic and Stylometric Audit on C1 and the 1885 Pamphlet.
Executes three objective, reproducible tests:
1. Dependency test on J.B. Ward's (1885) 5 numbering errors across C1's alphabetical
   runs + 50,000-permutation Monte Carlo simulation.
2. Comparative analysis of sequential jumps (|C[i] - C[i-1]|) across C1, C2, and C3.
3. Authorship attribution via Burrows's Delta (40 function words) and detection of
   shared lexical traits / anachronisms between Ward (1885), Morriss, and Beale (1822)
   against real historical controls (Washington, Jefferson, Madison, Monroe).
"""

import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from _paths import DATA_DIR, PROJECT_ROOT, setup_paths
setup_paths()

import math
import os
import random
import re
import statistics
from collections import Counter

from data_beale import CIPHER_1, CIPHER_2, CIPHER_3, get_declaration_words
from ward_1885_pamphlet import (
    BEALE_LETTER_JAN_4_1822,
    BEALE_LETTER_JAN_5_1822,
    BEALE_LETTER_MAY_9_1822,
    MORRISS_STATEMENT_1885,
    WARD_NARRATIVE_1885,
    get_ward_doi_words,
)

HIST_DIR = str(DATA_DIR / "corpora/historical_texts")


def alpha_run_stats(s: str) -> tuple[int, int, list[tuple[int, int, str]]]:
    """Return (max_run, sum_runs_ge_10, list_runs_ge_6)."""
    runs = []
    i = 0
    n = len(s)
    max_r = 0
    sum_ge10 = 0
    while i < n:
        if s[i] == "?":
            i += 1
            continue
        j = i + 1
        while j < n and s[j] != "?" and s[j] >= s[j - 1]:
            j += 1
        l = j - i
        if l > max_r:
            max_r = l
        if l >= 10:
            sum_ge10 += l
        if l >= 6:
            runs.append((i, j - 1, s[i:j]))
        i = j
    return max_r, sum_ge10, runs


def test_ward_numbering_dependency():
    print("=== 1. DEPENDENCY OF C1 ON WARD'S (1885) NUMBERING ERRORS ===")
    ward_w = get_ward_doi_words(use_c2_overrides=True)
    dunlap_w = get_declaration_words()

    critical_positions = [
        (44, 251, "Segment [43:53] AAABBCDEFFI", "-1 offset at (240..250)"),
        (50, 486, "Segment [43:53] AAABBCDEFFI", "-10 shift from duplicate '(480)' p. 18"),
        (84, 485, "Segment [83:93] ABBBCCCCDDE", "-10 shift from duplicate '(480)' p. 18"),
        (89, 200, "Segment [83:93] ABBBCCCCDDE", "+1 insertion ('institute a new') at 155"),
        (115, 246, "Segment [112:117] BCDDEL", "-1 offset at (240..250)"),
        (116, 486, "Segment [112:117] BCDDEL", "-10 shift from duplicate '(480)' p. 18"),
        (117, 682, "Segment [112:117] BCDDEL", "Cumulative -12 (-10 at 480, -1 at 640, -1 at 680)"),
        (189, 195, "Segment [187:203] ABCDEFGHIIJKLMMNO", "+1 insertion ('institute a new') at 155"),
    ]
    print("  Critical positions where 1885 counting errors repair alphabetical order:")
    for pos, num, ctx, cause in critical_positions:
        dw = dunlap_w[num - 1]
        ww = ward_w[num - 1]
        print(
            f"    pos={pos:3d} | num={num:3d} | Standard DOI: '{dw}' ({dw[0].upper()}) -> "
            f"WARD 1885: '{ww}' ({ww[0].upper()}) | {ctx} [{cause}]"
        )

    c1_ward = "".join(ward_w[x - 1][0].upper() if x <= len(ward_w) else "?" for x in CIPHER_1)
    max_r, sum_ge10, runs = alpha_run_stats(c1_ward)
    print(f"\n  C1 under WARD_DOI: max_run={max_r}, total letters in runs >=10 = {sum_ge10}")
    for s, e, txt in runs:
        print(f"    [{s:3d}:{e:3d}] (len={len(txt):2d}): {txt}")

    # Monte Carlo: 50,000 permutations of the same C1 characters
    rng = random.Random(2026)
    valid_chars = [c for c in c1_ward if c != "?"]
    trials = 50000
    ge_max = 0
    ge_sum10 = 0
    mc_maxes = []
    for _ in range(trials):
        rng.shuffle(valid_chars)
        mr, s10, _ = alpha_run_stats("".join(valid_chars))
        mc_maxes.append(mr)
        if mr >= max_r:
            ge_max += 1
        if s10 >= sum_ge10:
            ge_sum10 += 1

    print(
        f"  Monte Carlo ({trials:,} permutations): mean max_run={statistics.mean(mc_maxes):.2f}, "
        f"max observed in {trials:,} random={max(mc_maxes)} | "
        f"cases with max_run>={max_r}: {ge_max}/{trials} | cases with sum_ge10>={sum_ge10}: {ge_sum10}/{trials}"
    )


def test_sequential_jump_habits():
    print("\n=== 2. PATTERN OF CONSECUTIVE NUMERICAL JUMPS |C[i] - C[i-1]| ===")
    for name, c in [("C1 (<=1312)", [x for x in CIPHER_1 if x <= 1312]), ("C2", CIPHER_2), ("C3", CIPHER_3)]:
        diffs = [abs(c[i] - c[i - 1]) for i in range(1, len(c))]
        le_10 = 100.0 * sum(1 for d in diffs if d <= 10) / len(diffs)
        le_30 = 100.0 * sum(1 for d in diffs if d <= 30) / len(diffs)
        med_d = statistics.median(diffs)
        # Strictly ascending number pairs C[i] > C[i-1]
        inc_pct = 100.0 * sum(1 for i in range(1, len(c)) if c[i] > c[i - 1]) / len(diffs)
        print(
            f"  {name:14s}: median |jump|={med_d:5.1f} | <=10: {le_10:5.1f}% | "
            f"<=30: {le_30:5.1f}% | ascending C[i]>C[i-1]: {inc_pct:5.1f}%"
        )


def burrows_delta_stylometry():
    print("\n=== 3. FORENSIC STYLOMETRY (BURROWS'S DELTA) AND LEXICAL MARKERS IN THE 1885 PAMPHLET ===")
    beale_all = "\n".join([BEALE_LETTER_JAN_4_1822, BEALE_LETTER_JAN_5_1822, BEALE_LETTER_MAY_9_1822])
    docs = {
        "Ward_1885": WARD_NARRATIVE_1885,
        "Beale_1822": beale_all,
        "Morriss_1885": MORRISS_STATEMENT_1885,
    }
    for label, fn in [
        ("Washington_1796", "washington_farewell_avalon.txt"),
        ("Jefferson_1801_05", "jefferson_second_inaugural_1805.txt"),
        ("Madison_Fed10", "federalist_10_avalon.txt"),
        ("Monroe_1823", "monroe_doctrine_avalon.txt"),
    ]:
        p = os.path.join(HIST_DIR, fn)
        if os.path.exists(p):
            docs[label] = open(p, "r", errors="ignore").read()

    tokenized = {k: re.findall(r"[a-z]+", v.lower()) for k, v in docs.items()}

    # Top 40 global function words across the corpus
    global_counts = Counter()
    for ws in tokenized.values():
        global_counts.update(ws)
    func_words = [w for w, _ in global_counts.most_common(40)]

    # Relative frequencies per 1,000 words
    rel_freqs = {}
    for k, ws in tokenized.items():
        n = len(ws)
        c = Counter(ws)
        rel_freqs[k] = [1000.0 * c[w] / n for w in func_words]

    # Z-scores per function word across documents
    z_vecs = {k: [] for k in docs}
    for j in range(len(func_words)):
        col = [rel_freqs[k][j] for k in docs]
        mu = statistics.mean(col)
        sd = statistics.stdev(col) or 1.0
        for k in docs:
            z_vecs[k].append((rel_freqs[k][j] - mu) / sd)

    def delta(k1: str, k2: str) -> float:
        return sum(abs(a - b) for a, b in zip(z_vecs[k1], z_vecs[k2])) / len(func_words)

    names = list(docs.keys())
    print("  Burrows's Delta distances from 'Beale_1822' (lower = closer style / same author):")
    pairs_from_beale = sorted((delta("Beale_1822", other), other) for other in names if other != "Beale_1822")
    for d_val, other in pairs_from_beale:
        print(f"    Beale_1822 <-> {other:18s}: Delta = {d_val:.4f} (N_words={len(tokenized[other])})")

    print("\n  Burrows's Delta distances from 'Ward_1885':")
    pairs_from_ward = sorted((delta("Ward_1885", other), other) for other in names if other != "Ward_1885")
    for d_val, other in pairs_from_ward:
        print(f"    Ward_1885  <-> {other:18s}: Delta = {d_val:.4f}")

    # Check shared lexical markers and stylistic expressions across Ward, Morriss, and Beale
    print("\n  Vocabulary and stylistic expression check across pamphlet texts:")
    checks = [
        ("stampeding (anachronism in 1822; 1st OED/Merriam record ~1834-1843)", r"\bstampeding\b"),
        ("meantime (favorite transitional adverb)", r"\bmeantime\b"),
        ("doubtless (recurrent epistemic marker)", r"\bdoubtless\b"),
        ("ere (literary archaism)", r"\bere\b"),
        ("hereafter", r"\bhereafter\b"),
        ("depository / depositary", r"\bdeposit[oa]ry\b"),
        ("unintelligible", r"\bunintelligible\b"),
    ]
    for desc, pat in checks:
        c_w = len(re.findall(pat, WARD_NARRATIVE_1885.lower()))
        c_b = len(re.findall(pat, beale_all.lower()))
        c_m = len(re.findall(pat, MORRISS_STATEMENT_1885.lower()))
        print(f"    {desc:66s} -> Ward:{c_w}, Beale:{c_b}, Morriss:{c_m}")


if __name__ == "__main__":
    test_ward_numbering_dependency()
    test_sequential_jump_habits()
    burrows_delta_stylometry()
