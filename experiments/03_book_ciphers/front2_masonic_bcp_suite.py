"""
Exhaustive Execution of Front 2:
 Virginia Masonic Texts (Webb's Freemason's Monitor, Anderson's Constitutions),
 U.S. Episcopal Book of Common Prayer (1789), and remaining KJV Biblical Books
 (Exodus, Ecclesiastes, Isaiah, Acts, Romans), plus hybrids with WARD_DOI.

Includes:
 - 2A: Direct multi-rule word extraction (1st, 2nd, 3rd, last, cyc_pos, cyc_num, len_az)
       with multiple tokenization modes and offsets (0..25), plus letter-by-letter counting,
       evaluated on both CIPHER_1 (520) and CIPHER_3 (618).
 - 2B: Exhaustive word-by-word sliding-window scan (every possible starting position
       across the ~216,000 terms of the Masonic / Liturgical / Biblical corpus, for 1st and last letter)
       on CIPHER_1 and CIPHER_3.
"""

import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from _paths import DATA_DIR, PROJECT_ROOT, setup_paths
setup_paths()

import glob
import os
import re
import time

from data_beale import CIPHER_1, CIPHER_3
from english_fitness import EnglishFitness
from track2b_sliding_window_books import fast_unigram_filter
from track5_grille_skip_transposition import z_score_length_adjusted
from ward_1885_pamphlet import get_ward_doi_words, tokenize_words

MASONIC_BCP_DIR = str(DATA_DIR / "corpora/masonic_bcp_texts")


def load_front2_corpora() -> tuple[dict[str, str], dict[str, str]]:
    ward_doi_str = " ".join(get_ward_doi_words(use_c2_overrides=True))
    raw_files = {}
    for path in sorted(glob.glob(os.path.join(MASONIC_BCP_DIR, "*.txt"))):
        name = os.path.splitext(os.path.basename(path))[0]
        with open(path, "r", encoding="utf-8", errors="ignore") as fh:
            raw_files[name] = fh.read()

    all_corpora = dict(raw_files)
    if "masonic_webb_monitor" in raw_files:
        all_corpora["HYB_WARD_DOI_plus_WebbMonitor"] = ward_doi_str + "\n" + raw_files["masonic_webb_monitor"]
    if "masonic_anderson_constitutions" in raw_files:
        all_corpora["HYB_WARD_DOI_plus_AndersonConst"] = (
            ward_doi_str + "\n" + raw_files["masonic_anderson_constitutions"]
        )
    if "bcp_1789_full_services" in raw_files:
        all_corpora["HYB_WARD_DOI_plus_BCP1789"] = ward_doi_str + "\n" + raw_files["bcp_1789_full_services"]

    return raw_files, all_corpora


def extract_word_stream(cipher: list[int], words: list[str], rule: str, offset: int, use_mod: bool) -> str:
    nw = len(words)
    if nw == 0:
        return ""
    out = []
    for pos_idx, val in enumerate(cipher):
        idx = val - 1 + offset
        if idx < 0:
            continue
        if idx >= nw:
            if not use_mod:
                continue
            idx %= nw
        w = words[idx].upper()
        if not w:
            continue
        if rule == "1st":
            out.append(w[0])
        elif rule == "2nd":
            out.append(w[1] if len(w) > 1 else w[0])
        elif rule == "3rd":
            out.append(w[2] if len(w) > 2 else w[-1])
        elif rule == "last":
            out.append(w[-1])
        elif rule == "cyc_pos":
            out.append(w[pos_idx % len(w)])
        elif rule == "cyc_num":
            out.append(w[(val - 1) % len(w)])
        elif rule == "len_az":
            out.append(chr(65 + (len(w) - 1) % 26))
    return "".join(out)


def run_direct_multirule(ef: EnglishFitness, corpora: dict[str, str]):
    print("================================================================================")
    print(" FRONT 2A: DIRECT MULTI-RULE EXTRACTION (MASONIC, BCP 1789, AND KJV)")
    print("================================================================================")
    t0 = time.time()
    tok_modes = [(True, True), (True, False), (False, True)]
    rules_primary = ["1st", "last"]
    rules_extra = ["2nd", "3rd", "cyc_pos", "cyc_num", "len_az"]

    for cname, cipher in [("C1", CIPHER_1), ("C3", CIPHER_3)]:
        top_list = []
        tests = 0

        def record(s: str, tag: str):
            nonlocal tests
            if len(s) < 120:
                return
            tests += 1
            q = ef.quadgram_per_char(s)
            z = z_score_length_adjusted(q, len(s))
            if len(top_list) < 8 or z > top_list[-1][0]:
                top_list.append((z, q, tag, s))
                top_list.sort(key=lambda r: r[0], reverse=True)
                if len(top_list) > 8:
                    top_list.pop()

        for bname, raw in corpora.items():
            for j_ap, s_hy in tok_modes:
                words = tokenize_words(raw, join_apostrophes=j_ap, split_hyphens=s_hy)
                if len(words) < 600:
                    continue
                t_tag = f"ap{int(j_ap)}hy{int(s_hy)}"
                for rule in rules_primary:
                    for off in range(0, 26):
                        s = extract_word_stream(cipher, words, rule, off, use_mod=False)
                        record(s, f"{bname}|{rule}|off={off}|{t_tag}")
                if (j_ap, s_hy) == (True, True):
                    for rule in rules_extra:
                        for off in range(0, 11):
                            s = extract_word_stream(cipher, words, rule, off, use_mod=False)
                            record(s, f"{bname}|{rule}|off={off}")

            # Letter-by-letter count (pure alphabetic characters)
            letters = re.sub(r"[^A-Za-z]", "", raw).upper()
            if len(letters) >= 3000:
                for off in range(0, 26):
                    s_ch = "".join(letters[v - 1 + off] for v in cipher if 0 <= v - 1 + off < len(letters))
                    record(s_ch, f"{bname}|CHAR_IDX|off={off}")

        print(f"\n  [{cname}] Evaluated {tests:,} multi-rule/letter-by-letter extractions (true threshold: z_adj > +10.0):")
        for rk, (z, q, tag, txt) in enumerate(top_list[:5], 1):
            cov4, w4 = ef.dp_word_segmentation(txt)
            print(f"    #{rk} | len={len(txt):3d} | z_adj={z:+5.2f} | q={q:.4f} | cov4={cov4:5.1f}% | {tag}")
            print(f"         words4={w4[:6]} | sample={txt[:72]}")
    print(f"\n  Front 2A elapsed time: {time.time() - t0:.2f}s")


def run_sliding_window(ef: EnglishFitness, primary_files: dict[str, str]):
    print("\n================================================================================")
    print(" FRONT 2B: EXHAUSTIVE WORD-BY-WORD SLIDING WINDOW (C1 AND C3)")
    print("================================================================================")
    t0 = time.time()
    c1_le_1312 = [x - 1 for x in CIPHER_1 if x <= 1312]
    c1_all_0 = [x - 1 for x in CIPHER_1]
    c3_all_0 = [x - 1 for x in CIPHER_3]  # max(CIPHER_3) = 975

    for cname, cipher_0, fallback_0, max_req in [
        ("C1", c1_all_0, c1_le_1312, 2906),
        ("C3", c3_all_0, c3_all_0, 975),
    ]:
        top_win = []
        total_windows = 0
        passed = 0

        for bname, raw in primary_files.items():
            words = tokenize_words(raw, join_apostrophes=True, split_hyphens=True)
            nw = len(words)
            min_span = 1312 if cname == "C1" else 975
            if nw < min_span:
                continue

            firsts = "".join(w[0].upper() for w in words)
            lasts = "".join(w[-1].upper() for w in words)

            for rtag, stream in [("1st", firsts), ("last", lasts)]:
                max_start = nw - min_span
                for start in range(0, max_start + 1):
                    total_windows += 1
                    if start + max_req <= nw:
                        cand = "".join(stream[start + idx] for idx in cipher_0)
                    else:
                        cand = "".join(stream[start + idx] for idx in fallback_0)

                    if not fast_unigram_filter(cand):
                        continue
                    passed += 1
                    q = ef.quadgram_per_char(cand)
                    z = z_score_length_adjusted(q, len(cand))
                    if len(top_win) < 10 or z > top_win[-1][0]:
                        top_win.append((z, q, f"{bname}|{rtag}|start_word={start}", cand))
                        top_win.sort(key=lambda r: r[0], reverse=True)
                        if len(top_win) > 10:
                            top_win.pop()

        print(
            f"\n  [{cname}] Scanned {total_windows:,} starting positions "
            f"({passed:,} passed E/vowel filter):"
        )
        for rk, (z, q, tag, txt) in enumerate(top_win[:6], 1):
            cov4, w4 = ef.dp_word_segmentation(txt)
            print(f"    #{rk} | len={len(txt):3d} | z_adj={z:+5.2f} | q={q:.4f} | cov4={cov4:5.1f}% | {tag}")
            print(f"         words4={w4[:7]} | sample={txt[:72]}")

    print(f"\n  Front 2B elapsed time: {time.time() - t0:.2f}s")


if __name__ == "__main__":
    ef = EnglishFitness()
    raw_files, all_corpora = load_front2_corpora()
    print(f"Loaded {len(raw_files)} primary books and {len(all_corpora)} total corpora in Front 2.")
    for k, v in raw_files.items():
        print(f"  - {k}: {len(tokenize_words(v)):,} words")
    run_direct_multirule(ef, all_corpora)
    run_sliding_window(ef, raw_files)
