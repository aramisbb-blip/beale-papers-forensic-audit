"""
Track 8: Final Blind-Spot Audit.
1. Sliding-window scan across additional texts (Patrick Henry, Franklin, Shakespeare).
2. Keyed Columnar Transposition (Simulated Annealing optimization of column permutations
   for widths W = 6, 8, 10, 13, 16, 20, 26) on the 1st, 2nd, 3rd, last, and cyclic-letter
   streams of WARD_DOI, consistently benchmarked against a shuffled null control of the same inventory.
3. Realistic Human Homophonic Cipher Simulation on WARD_DOI (calibrated with C2's selection law)
   versus the behavior observed in C1 (singleton count, IC, and English correlation).
"""

import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from _paths import DATA_DIR, PROJECT_ROOT, setup_paths
setup_paths()

import math
import os
import random
import statistics
from collections import Counter

from data_beale import CIPHER_1, CIPHER_2
from english_fitness import EnglishFitness
from nlp_scorer import ENGLISH_FREQ
from track2b_sliding_window_books import fast_unigram_filter
from ward_1885_pamphlet import BEALE_LETTER_JAN_4_1822, get_ward_doi_words, tokenize_words

HIST_DIR = str(DATA_DIR / "corpora/historical_texts")


def columnar_read(text: str, col_order: list[int]) -> str:
    w = len(col_order)
    n = len(text)
    rows = (n + w - 1) // w
    out = []
    for c in col_order:
        for r in range(rows):
            idx = r * w + c
            if idx < n:
                out.append(text[idx])
    return "".join(out)


def sa_columnar_solve(stream: str, width: int, ef: EnglishFitness, steps: int = 1200, seed: int = 42) -> tuple[float, list[int], str]:
    rng = random.Random(seed + width)
    order = list(range(width))
    cur_s = columnar_read(stream, order)
    cur_q = ef.quadgram_per_char(cur_s)
    best_q, best_ord, best_s = cur_q, list(order), cur_s

    for step in range(steps):
        i, j = rng.sample(range(width), 2)
        order[i], order[j] = order[j], order[i]
        cand_s = columnar_read(stream, order)
        cand_q = ef.quadgram_per_char(cand_s)
        temp = max(0.0005, 0.02 * (1.0 - step / steps))
        if cand_q > cur_q or rng.random() < math.exp((cand_q - cur_q) / temp):
            cur_q = cand_q
            cur_s = cand_s
            if cur_q > best_q:
                best_q, best_ord, best_s = cur_q, list(order), cur_s
        else:
            order[i], order[j] = order[j], order[i]
    return best_q, best_ord, best_s


def main():
    ef = EnglishFitness()
    words = get_ward_doi_words(use_c2_overrides=True)
    nw = len(words)

    # 1. Scan of the newly added historical texts
    print("=== 1. SLIDING-WINDOW SCAN ON ADDITIONAL TEXTS (PATRICK HENRY, FRANKLIN, SHAKESPEARE) ===")
    c1_le = [x - 1 for x in CIPHER_1 if x <= 1312]
    c1_all = [x - 1 for x in CIPHER_1]
    best_extra = []
    extra_windows = 0
    for fn in ["patrick_henry_liberty_avalon.txt", "franklin_albany_plan_avalon.txt", "shakespeare_julius_caesar_mit.txt", "shakespeare_tempest_mit.txt"]:
        p = os.path.join(HIST_DIR, fn)
        if not os.path.exists(p):
            continue
        bw = tokenize_words(open(p).read())
        if len(bw) < 1312:
            continue
        for rtag, stream in [("1st", "".join(w[0].upper() for w in bw)), ("last", "".join(w[-1].upper() for w in bw))]:
            for start in range(0, len(bw) - 1312 + 1):
                extra_windows += 1
                idxs = c1_all if start + 2906 <= len(bw) else c1_le
                cand = "".join(stream[start + idx] for idx in idxs)
                if not fast_unigram_filter(cand):
                    continue
                q = ef.quadgram_per_char(cand)
                if len(best_extra) < 5 or q > best_extra[-1][0]:
                    best_extra.append((q, f"{fn}|{rtag}|start={start}", cand))
                    best_extra.sort(key=lambda r: r[0], reverse=True)
                    if len(best_extra) > 5:
                        best_extra.pop()
    print(f"  Additional windows evaluated: {extra_windows:,}")
    for q, desc, cand in best_extra:
        cov4, _ = ef.dp_word_segmentation(cand)
        print(f"    q={q:.4f} | cov4={cov4:5.2f}% | {desc} | '{cand[:65]}'")

    # 2. Keyed Columnar Transposition across the 5 WARD_DOI streams
    print("\n=== 2. KEYED COLUMNAR TRANSPOSITION (SA) ON WARD_DOI STREAMS (520 LETTERS) ===")
    streams = {
        "1st_letter": "".join(words[(x - 1) % nw][0].upper() for x in CIPHER_1),
        "2nd_letter": "".join((words[(x - 1) % nw][1] if len(words[(x - 1) % nw]) > 1 else words[(x - 1) % nw][0]).upper() for x in CIPHER_1),
        "3rd_letter": "".join((words[(x - 1) % nw][2] if len(words[(x - 1) % nw]) > 2 else words[(x - 1) % nw][-1]).upper() for x in CIPHER_1),
        "last_letter": "".join(words[(x - 1) % nw][-1].upper() for x in CIPHER_1),
        "cyclic_pos": "".join(words[(x - 1) % nw][i % len(words[(x - 1) % nw])].upper() for i, x in enumerate(CIPHER_1)),
    }
    for sname, st in streams.items():
        e_pct = 100.0 * st.count("E") / len(st)
        v_pct = 100.0 * sum(1 for c in st if c in "AEIOU") / len(st)
        best_w = (-99.0, 0, "")
        for w in [6, 8, 10, 13, 16, 20, 26]:
            q_sa, _, s_sa = sa_columnar_solve(st, w, ef, steps=1000, seed=55)
            if q_sa > best_w[0]:
                best_w = (q_sa, w, s_sa)
        # Null control obtained by shuffling the exact same letters
        st_shuf = list(st)
        random.Random(999).shuffle(st_shuf)
        q_null, _, _ = sa_columnar_solve("".join(st_shuf), best_w[1], ef, steps=1000, seed=55)
        cov4, w4 = ef.dp_word_segmentation(best_w[2])
        print(
            f"  {sname:12s} (E={e_pct:4.1f}%, Vow={v_pct:4.1f}%): best W={best_w[1]:2d} -> "
            f"q={best_w[0]:.4f} (shuffled null control q={q_null:.4f}) | cov4={cov4:5.2f}% | sample='{best_w[2][:55]}'"
        )

    # 3. Realistic Human Homophonic Cipher Simulation vs. C1
    print("\n=== 3. REALISTIC HOMOPHONIC CIPHER SIMULATION ON WARD_DOI (CALIBRATED TO C2) vs C1 ===")
    # Extract how C2 chooses indices per letter (empirically from C2)
    c2_choices_by_letter = {}
    for num in CIPHER_2:
        ch = words[num - 1][0].upper()
        c2_choices_by_letter.setdefault(ch, []).append(num)
    # Fallback for rare letters (Q, Z) not present in C2
    for idx, w in enumerate(words, 1):
        ch = w[0].upper()
        if ch not in c2_choices_by_letter:
            c2_choices_by_letter[ch] = [idx]

    # Take an actual 509-letter passage from Beale's letter (location of Buford's cave)
    passage = "".join(c.upper() for c in BEALE_LETTER_JAN_4_1822[4500:5300] if "A" <= c.upper() <= "Z")[:509]
    rng = random.Random(1822)
    sim_uniques = []
    sim_singletons = []
    sim_ics = []
    for _ in range(200):
        enc = [rng.choice(c2_choices_by_letter.get(ch, [1])) for ch in passage]
        cnt = Counter(enc)
        sim_uniques.append(len(cnt))
        sim_singletons.append(sum(1 for v in cnt.values() if v == 1))
        n = len(enc)
        sim_ics.append(sum(v * (v - 1) for v in cnt.values()) / (n * (n - 1)))

    c1_509 = [x for x in CIPHER_1 if x <= nw]
    cnt_c1 = Counter(c1_509)
    uniq_c1 = len(cnt_c1)
    sing_c1 = sum(1 for v in cnt_c1.values() if v == 1)
    ic_c1 = sum(v * (v - 1) for v in cnt_c1.values()) / (len(c1_509) * (len(c1_509) - 1))

    cnt_c2_509 = Counter(CIPHER_2[:509])
    uniq_c2 = len(cnt_c2_509)
    sing_c2 = sum(1 for v in cnt_c2_509.values() if v == 1)
    ic_c2 = sum(v * (v - 1) for v in cnt_c2_509.values()) / (509 * 508)

    print(f"  Actual C2 truncated to 509 nums : Unique={uniq_c2:3d}, Singletons={sing_c2:3d} ({100*sing_c2/509:.1f}% of text), IC={ic_c2:.5f}")
    print(f"  English->C2 simulation (200x)   : Unique={statistics.mean(sim_uniques):.1f}, Singletons={statistics.mean(sim_singletons):.1f} ({100*statistics.mean(sim_singletons)/509:.1f}% of text), IC={statistics.mean(sim_ics):.5f}")
    print(f"  Observed C1 (509 nums <=DOI)    : Unique={uniq_c1:3d}, Singletons={sing_c1:3d} ({100*sing_c1/509:.1f}% of text), IC={ic_c1:.5f}")


if __name__ == "__main__":
    main()
