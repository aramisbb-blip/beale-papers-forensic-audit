"""
Track 2: Exhaustive Sweep of Historical Key Books (Words and Individual Letters).
Tests 25+ historical 18th-19th century documents and combinations (>= 2,906 words/letters)
under multiple manual extraction rules (1st, 2nd, 3rd, last letter, cyclic, length, and
letter-by-letter counting as described by Ward on p. 10 of the 1885 pamphlet) and starting offsets.
"""

import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from _paths import DATA_DIR, PROJECT_ROOT, setup_paths
setup_paths()

import glob
import os
import re
import time

from data_beale import CIPHER_1
from english_fitness import EnglishFitness
from ward_1885_pamphlet import (
    BEALE_LETTER_JAN_4_1822,
    BEALE_LETTER_JAN_5_1822,
    BEALE_LETTER_MAY_9_1822,
    MORRISS_STATEMENT_1885,
    WARD_NARRATIVE_1885,
    get_ward_doi_words,
    tokenize_words,
)

HIST_DIR = str(DATA_DIR / "corpora/historical_texts")


def load_candidate_corpora() -> dict[str, str]:
    ward_doi_str = " ".join(get_ward_doi_words(use_c2_overrides=True))
    beale_letters_chrono = "\n".join([BEALE_LETTER_JAN_4_1822, BEALE_LETTER_JAN_5_1822, BEALE_LETTER_MAY_9_1822])
    beale_letters_pamphlet = "\n".join([BEALE_LETTER_MAY_9_1822, BEALE_LETTER_JAN_4_1822, BEALE_LETTER_JAN_5_1822])
    pamphlet_full = "\n".join([
        WARD_NARRATIVE_1885,
        MORRISS_STATEMENT_1885,
        BEALE_LETTER_MAY_9_1822,
        BEALE_LETTER_JAN_4_1822,
        BEALE_LETTER_JAN_5_1822,
        ward_doi_str,
    ])

    corpora = {
        "01_WARD_DOI_1312": ward_doi_str,
        "02_WARD_DOI_plus_BealeJan4": ward_doi_str + "\n" + BEALE_LETTER_JAN_4_1822,
        "03_WARD_DOI_plus_AllBealeLetters": ward_doi_str + "\n" + beale_letters_chrono,
        "04_AllBealeLetters_plus_WARD_DOI": beale_letters_chrono + "\n" + ward_doi_str,
        "05_PamphletOrder_Letters_DOI": beale_letters_pamphlet + "\n" + ward_doi_str,
        "06_Morriss_plus_BealeLetters": MORRISS_STATEMENT_1885 + "\n" + beale_letters_chrono,
        "07_Pamphlet_1885_Full": pamphlet_full,
        "08_Beale_Jan4_1822_Only": BEALE_LETTER_JAN_4_1822,
    }

    hist_files = {}
    for p in sorted(glob.glob(os.path.join(HIST_DIR, "*.txt"))):
        name = os.path.splitext(os.path.basename(p))[0]
        hist_files[name] = open(p, "r", errors="ignore").read()

    if "us_constitution_archives" in hist_files:
        corpora["09_WARD_DOI_plus_US_Constitution"] = ward_doi_str + "\n" + hist_files["us_constitution_archives"]
        if "bill_of_rights_archives" in hist_files:
            corpora["10_US_Constitution_plus_BillOfRights"] = (
                hist_files["us_constitution_archives"] + "\n" + hist_files["bill_of_rights_archives"]
            )
            corpora["11_DOI_Const_BillOfRights"] = (
                ward_doi_str + "\n" + hist_files["us_constitution_archives"] + "\n" + hist_files["bill_of_rights_archives"]
            )
    if "articles_of_confederation_avalon" in hist_files:
        corpora["12_WARD_DOI_plus_ArticlesConfed"] = ward_doi_str + "\n" + hist_files["articles_of_confederation_avalon"]

    if all(k in hist_files for k in ["virginia_declaration_of_rights_1776", "virginia_statute_religious_freedom", "jefferson_first_inaugural_1801", "jefferson_second_inaugural_1805"]):
        corpora["13_Virginia_Jefferson_Compendium"] = "\n".join([
            hist_files["virginia_declaration_of_rights_1776"],
            hist_files["virginia_statute_religious_freedom"],
            hist_files["jefferson_first_inaugural_1801"],
            hist_files["jefferson_second_inaugural_1805"],
        ])

    if "treaty_of_paris_1783_avalon" in hist_files and "louisiana_purchase_1803_avalon" in hist_files:
        corpora["14_Treaties_Paris1783_Louisiana1803"] = (
            hist_files["treaty_of_paris_1783_avalon"] + "\n" + hist_files["louisiana_purchase_1803_avalon"]
        )

    if all(k in hist_files for k in ["federalist_01_avalon", "federalist_10_avalon", "federalist_51_avalon"]):
        corpora["15_Federalist_1_10_51"] = "\n".join([
            hist_files["federalist_01_avalon"],
            hist_files["federalist_10_avalon"],
            hist_files["federalist_51_avalon"],
        ])

    for k, v in hist_files.items():
        corpora[f"H_{k}"] = v

    return corpora


def extract_word_rule(words: list[str], rule: str, offset: int, use_mod: bool) -> str:
    n_w = len(words)
    if n_w == 0:
        return ""
    out = []
    for pos_idx, c_val in enumerate(CIPHER_1):
        idx = c_val - 1 + offset
        if idx < 0:
            continue
        if idx >= n_w:
            if not use_mod:
                continue
            idx %= n_w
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
            out.append(w[(c_val - 1) % len(w)])
        elif rule == "len_az":
            out.append(chr(65 + (len(w) - 1) % 26))
    return "".join(out)


def main():
    t0 = time.time()
    ef = EnglishFitness()
    corpora = load_candidate_corpora()
    print(f"Loaded {len(corpora)} historical texts/combinations.")

    top_candidates = []
    total_tests = 0

    # 1. WORD-based sweep
    # For the full text with '1st' and 'last' we test offsets 0..25 and 3 tokenization modes;
    # for the remaining manual rules we test offsets 0..6.
    tok_modes = [(True, True), (True, False), (False, True)]
    for name, raw_text in corpora.items():
        for join_apos, split_hyph in tok_modes:
            words = tokenize_words(raw_text, join_apostrophes=join_apos, split_hyphens=split_hyph)
            if len(words) < 500:
                continue
            use_mod = len(words) < 2906
            tok_tag = f"ap={'J' if join_apos else 'S'},hy={'S' if split_hyph else 'J'}"

            for rule in ["1st", "2nd", "3rd", "last", "cyc_pos", "cyc_num", "len_az"]:
                max_off = 25 if (rule in ("1st", "last") and join_apos and split_hyph) else 6
                for off in range(0, max_off + 1):
                    cand = extract_word_rule(words, rule, off, use_mod=use_mod)
                    if len(cand) < 400:
                        continue
                    q = ef.quadgram_per_char(cand)
                    total_tests += 1
                    if len(top_candidates) < 25 or q > top_candidates[-1][0]:
                        top_candidates.append((q, f"WORD|{name}|{rule}|off={off}|{tok_tag}|mod={use_mod}", cand))
                        top_candidates.sort(key=lambda x: x[0], reverse=True)
                        if len(top_candidates) > 25:
                            top_candidates.pop()

    # 2. INDIVIDUAL-LETTER sweep (Ward's explicit hypothesis, p. 10)
    for name, raw_text in corpora.items():
        letters = "".join(c.upper() for c in raw_text if "A" <= c.upper() <= "Z")
        if len(letters) < 1500:
            continue
        use_mod = len(letters) < 2960
        for off in range(0, 61):
            out = []
            for c_val in CIPHER_1:
                idx = c_val - 1 + off
                if idx < len(letters):
                    out.append(letters[idx])
                elif use_mod:
                    out.append(letters[idx % len(letters)])
            cand = "".join(out)
            if len(cand) < 450:
                continue
            q = ef.quadgram_per_char(cand)
            total_tests += 1
            if len(top_candidates) < 25 or q > top_candidates[-1][0]:
                top_candidates.append((q, f"CHAR|{name}|off={off}|lenL={len(letters)}", cand))
                top_candidates.sort(key=lambda x: x[0], reverse=True)
                if len(top_candidates) > 25:
                    top_candidates.pop()

    dt = time.time() - t0
    print(f"\n Executed {total_tests:,} Book-Cipher configurations in {dt:.2f}s.")
    print(" Real English reference (C2): q_per_char = -4.3268, cov4 = 75.30% | Success threshold z=+10: q > -5.6486 and cov4 > 14.23%\n")
    print(" TOP 15 GLOBAL CANDIDATES (TRACK 2):")
    for rank, (q, desc, cand) in enumerate(top_candidates[:15], 1):
        cov4, w4 = ef.dp_word_segmentation(cand)
        vow = 100.0 * sum(1 for c in cand if c in "AEIOU") / len(cand)
        print(f"  #{rank:02d} | q={q:.4f} | cov4={cov4:5.2f}% | vow={vow:4.1f}% | {desc}")
        print(f"       words4={w4[:10]}")
        print(f"       sample={cand[:85]}")


if __name__ == "__main__":
    main()
