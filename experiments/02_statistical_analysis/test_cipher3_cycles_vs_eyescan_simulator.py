"""
Final Test 1: Tabular Extraction over the 240 Runs and 31 Cycles of CIPHER_3
vs. a Stochastic Page Eye-Scan Simulator on WARD_DOI (1885).

Contrasts two mutually exclusive hypotheses about CIPHER_3 (618 integers):
  Hypothesis H1 (Compact table of initials and counties):
    By filtering ascending padding and retaining only the endpoints of the 240 strictly
    increasing runs or the 31 major page cycles (start, peak, length,
    reset jump, singletons), English lexical structure or real abbreviations of
    Virginia surnames/counties (Richmond, Lynchburg, Bedford, Botetourt, etc.) emerge.
  Hypothesis H0 (Mechanical generation by eye-scanning pages 17-19 of 1885):
    A forward visual scanning process with page resets (bounded to [1..631]
    in the first half pos 0..335 and extended to [1..975] after writing the length 618)
    simultaneously reproduces: IC ~ 0.092, quadgram ~ -6.29, ~61% ascending steps,
    ascending chains of length 10, ~21% 'T' initials, and ~31 major cycles (>247),
    while containing no underlying plaintext.
"""

import math
import pathlib
import random
import statistics
import sys
from collections import Counter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from _paths import setup_paths

setup_paths()

from data_beale import CIPHER_3
from english_fitness import EnglishFitness
from ward_1885_pamphlet import get_ward_doi_words


VA_MARKERS = [
    "RICH", "LYNC", "BEDF", "BOTE", "ROCK", "AUGU", "ALBE", "CAMP", "LOUDO", "FAUQ",
    "STLO", "VIRG", "BEAL", "MORR", "WARD", "BUFO", "CLAY", "CALL", "WITC", "MITC",
]


def ascending_runs(seq: list[int]) -> list[tuple[int, list[int]]]:
    runs = []
    start = 0
    cur = [seq[0]]
    for i in range(1, len(seq)):
        if seq[i] > seq[i - 1]:
            cur.append(seq[i])
        else:
            runs.append((start, cur))
            start = i
            cur = [seq[i]]
    runs.append((start, cur))
    return runs


def major_cycles(seq: list[int], thr: int = 247) -> list[tuple[int, list[int]]]:
    cycs = []
    start = 0
    cur = [seq[0]]
    for i in range(1, len(seq)):
        if seq[i] < seq[i - 1] - thr:
            cycs.append((start, cur))
            start = i
            cur = [seq[i]]
        else:
            cur.append(seq[i])
    cycs.append((start, cur))
    return cycs


def calc_ic(s: str) -> float:
    n = len(s)
    if n < 2:
        return 0.0
    return sum(v * (v - 1) for v in Counter(s).values()) / (n * (n - 1))


def count_va_hits(s: str) -> int:
    return sum(s.count(tok) for tok in VA_MARKERS)


def simulate_eyescan_c3(rng: random.Random, n_part1: int = 336, n_part2: int = 282) -> list[int]:
    """
    Mechanistic simulator of forward eye-scanning over the numbered Declaration:
      - Part 1 (336 integers, pp. 17-18, words 1..397 with rare jumps up to 631):
        starts near column/block top (1..95), advances by summing positive steps
        typical of oblique reading (median ~22) for k steps and resets backward.
      - Part 2 (282 integers, pp. 17-19, words 1..975):
        extends the scan ceiling to the middle of p. 19 (~975), allowing longer
        runs (up to 8-11 steps) before jumping back up.
    """
    out = []
    for part_len, hi_cap, reset_zone in [(n_part1, 397, 308), (n_part2, 975, 340)]:
        cur = rng.randint(1, 45)
        target_total = n_part1 if hi_cap == 397 else n_part1 + n_part2
        while len(out) < target_total:
            out.append(cur)
            # The author scans p. 17 (1..306), peeks into the top of p. 18 (307..397)
            # --or jumps in Part 2 to the upper half of p. 19 (815..975)-- and then returns to the top:
            reached_end = (cur >= reset_zone and rng.random() < 0.62) or (cur >= hi_cap - 15)
            if reached_end:
                cur = rng.randint(1, 45)
            elif rng.random() < 0.31 and cur > 20:
                cur = max(1, cur - rng.randint(1, 42))
                if cur == 91:
                    cur = 92
            else:
                if hi_cap > 400 and cur > 290 and rng.random() < 0.48:
                    step = rng.randint(120, 520)
                else:
                    step = int(rng.expovariate(1.0 / 38.0)) + 1
                nxt = cur + step
                if nxt == 91:
                    nxt = 92
                if 500 <= nxt <= 599:
                    nxt = rng.randint(815, 955) if hi_cap > 400 else 318
                if nxt > hi_cap:
                    cur = rng.randint(1, 45)
                else:
                    cur = nxt
    return out[: n_part1 + n_part2]


def main():
    rng = random.Random(20261129)
    words = get_ward_doi_words(use_c2_overrides=True)
    ef = EnglishFitness()

    runs = ascending_runs(CIPHER_3)
    cycs = major_cycles(CIPHER_3, thr=247)

    print("================================================================================")
    print(" 1. EXHAUSTIVE TABULAR EXTRACTION OVER THE 240 RUNS AND 31 CYCLES OF C3")
    print("================================================================================")
    extractions = {
        "A. Start of each of the 240 runs (1st DOI letter)": "".join(words[r[0] - 1][0].upper() for _, r in runs),
        "B. End (peak) of each of the 240 runs (1st letter)": "".join(words[r[-1] - 1][0].upper() for _, r in runs),
        "C. Singleton runs len==1 only (89 tokens, 1st letter)": "".join(words[r[0] - 1][0].upper() for _, r in runs if len(r) == 1),
        "D. Lengths of the 240 runs mapped 1..26 -> A..Z": "".join(chr(64 + ((len(r) - 1) % 26) + 1) for _, r in runs),
        "E. Start of the 31 major cycles (>247, 1st letter)": "".join(words[c[0] - 1][0].upper() for _, c in cycs),
        "F. Maximum peak of the 31 major cycles (1st letter)": "".join(words[max(c) - 1][0].upper() for _, c in cycs),
        "G. Last token of the 31 major cycles (1st letter)": "".join(words[c[-1] - 1][0].upper() for _, c in cycs),
        "H. (Start, end) pairs of the 31 cycles (62 letters)": "".join(words[c[0] - 1][0].upper() + words[c[-1] - 1][0].upper() for _, c in cycs),
        "I. Lengths of the 31 cycles mod 26 -> A..Z": "".join(chr(65 + (len(c) % 26)) for _, c in cycs),
    }

    for label, s in extractions.items():
        q = ef.quadgram_per_char(s) if len(s) >= 4 else -9.9
        ic = calc_ic(s)
        va = count_va_hits(s)
        # Null control by shuffling the same letters 1,000 times
        shuf_qs = []
        shuf_vas = []
        arr = list(s)
        for _ in range(1000):
            rng.shuffle(arr)
            ss = "".join(arr)
            shuf_qs.append(ef.quadgram_per_char(ss))
            shuf_vas.append(count_va_hits(ss))
        z_q = (q - statistics.mean(shuf_qs)) / max(statistics.stdev(shuf_qs), 1e-6)
        print(
            f"  * {label} (len={len(s):3d}):\n"
            f"      q={q:.3f} (rand={statistics.mean(shuf_qs):.3f}, Z={z_q:+.2f}) | IC={ic:.4f} | VA_hits={va} (rand={statistics.mean(shuf_vas):.2f})\n"
            f"      Sample: '{s[:68]}'"
        )

    print("\n  Full breakdown of the 31 major scan cycles (threshold > 247) in CIPHER_3:")
    cyc_lens = [len(c) for _, c in cycs]
    cyc_peaks = [max(c) for _, c in cycs]
    print(f"    Lengths (31)  : {cyc_lens} (sum={sum(cyc_lens)}, min={min(cyc_lens)}, median={statistics.median(cyc_lens):.1f}, max={max(cyc_lens)})")
    print(f"    Max peaks (31): {cyc_peaks}")

    print("\n================================================================================")
    print(" 2. STOCHASTIC PAGE EYE-SCAN SIMULATOR (1,000 SYNTHETIC REPLICAS)")
    print("    COMPARED AGAINST THE 7 OBSERVED METRICS IN CIPHER_3")
    print("================================================================================")
    obs_letters = "".join(words[x - 1][0].upper() for x in CIPHER_3)
    obs_ic = calc_ic(obs_letters)
    obs_q = ef.quadgram_per_char(obs_letters)
    obs_t_pct = 100.0 * obs_letters.count("T") / len(obs_letters)
    obs_asc_pct = 100.0 * sum(1 for i in range(1, len(CIPHER_3)) if CIPHER_3[i] > CIPHER_3[i - 1]) / (len(CIPHER_3) - 1)
    obs_max_run = max(len(r) for _, r in runs)
    obs_ge7 = sum(1 for _, r in runs if len(r) >= 7)
    obs_cycs31 = len(cycs)

    sim_metrics = {k: [] for k in ("ic", "q", "t_pct", "asc_pct", "max_run", "ge7", "cycs")}
    for _ in range(1000):
        sim = simulate_eyescan_c3(rng)
        sl = "".join(words[x - 1][0].upper() for x in sim)
        s_runs = ascending_runs(sim)
        s_cycs = major_cycles(sim, thr=247)
        sim_metrics["ic"].append(calc_ic(sl))
        sim_metrics["q"].append(ef.quadgram_per_char(sl))
        sim_metrics["t_pct"].append(100.0 * sl.count("T") / len(sl))
        sim_metrics["asc_pct"].append(100.0 * sum(1 for i in range(1, len(sim)) if sim[i] > sim[i - 1]) / (len(sim) - 1))
        sim_metrics["max_run"].append(max(len(r) for _, r in s_runs))
        sim_metrics["ge7"].append(sum(1 for _, r in s_runs if len(r) >= 7))
        sim_metrics["cycs"].append(len(s_cycs))

    rows_cmp = [
        ("IC on WARD_DOI initials", obs_ic, sim_metrics["ic"]),
        ("Quadgram/char (English ~ -4.25)", obs_q, sim_metrics["q"]),
        ("Percentage of letter 'T' (%)", obs_t_pct, sim_metrics["t_pct"]),
        ("Ascending steps x[i]>x[i-1] (%)", obs_asc_pct, sim_metrics["asc_pct"]),
        ("Maximum ascending run", float(obs_max_run), sim_metrics["max_run"]),
        ("No. of ascending runs len>=7", float(obs_ge7), sim_metrics["ge7"]),
        ("No. of major cycles (drop>247)", float(obs_cycs31), sim_metrics["cycs"]),
    ]
    print(f"  {'Structural Metric':36s} | {'Real CIPHER_3':>13s} | {'Simulator Mean +- SD':>23s} | {'Range P5..P95':>16s}")
    print("  " + "-" * 96)
    for m_name, obs_v, arr_v in rows_cmp:
        arr_s = sorted(arr_v)
        p5 = arr_s[int(0.05 * len(arr_s))]
        p95 = arr_s[int(0.95 * len(arr_s))]
        print(
            f"  {m_name:36s} | {obs_v:13.4f} | {statistics.mean(arr_v):10.4f} +- {statistics.stdev(arr_v):8.4f} | [{p5:6.2f}..{p95:6.2f}]"
        )


if __name__ == "__main__":
    main()
