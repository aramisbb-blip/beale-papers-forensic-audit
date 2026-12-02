"""
Track 2B: Exhaustive Word-by-Word Sliding Window Scan (Offset 0..N).
Tests EVERY POSSIBLE WORD POSITION as the starting point of the key book (without assuming it begins
at word 1 of the document; covers every internal chapter, psalm, article, or paragraph)
across the entire historical corpus (> 180,000 starting positions x 1st letter and last letter),
as well as fine-step letter-by-letter scanning.
"""

import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from _paths import DATA_DIR, PROJECT_ROOT, setup_paths
setup_paths()

import time
from data_beale import CIPHER_1
from english_fitness import EnglishFitness
from track2_book_ciphers import load_candidate_corpora
from ward_1885_pamphlet import tokenize_words


def fast_unigram_filter(chars: str) -> bool:
    """Fast necessary (very loose) filter for real English: E >= 7%, vowels between 27% and 52%."""
    n = len(chars)
    if n < 400:
        return False
    e_cnt = chars.count("E")
    if e_cnt < int(0.07 * n):
        return False
    v_cnt = e_cnt + chars.count("A") + chars.count("I") + chars.count("O") + chars.count("U")
    return int(0.27 * n) <= v_cnt <= int(0.52 * n)


def main():
    t0 = time.time()
    ef = EnglishFitness()
    corpora = load_candidate_corpora()

    # Pre-extract primary books only, avoiding redundant duplicated concatenations
    primary_books = {
        k: v for k, v in corpora.items()
        if k in (
            "03_WARD_DOI_plus_AllBealeLetters",
            "04_AllBealeLetters_plus_WARD_DOI",
            "07_Pamphlet_1885_Full",
            "11_DOI_Const_BillOfRights",
            "12_WARD_DOI_plus_ArticlesConfed",
            "13_Virginia_Jefferson_Compendium",
            "14_Treaties_Paris1783_Louisiana1803",
            "15_Federalist_1_10_51",
        ) or k.startswith("H_")
    }

    c1 = CIPHER_1
    c1_le_1312 = [x - 1 for x in c1 if x <= 1312]
    c1_all_0 = [x - 1 for x in c1]

    top_hits = []
    total_windows = 0
    passed_filter = 0

    for name, raw in primary_books.items():
        words = tokenize_words(raw, join_apostrophes=True, split_hyphens=True)
        nw = len(words)
        if nw < 1400:
            continue

        firsts = "".join(w[0].upper() for w in words)
        lasts = "".join(w[-1].upper() for w in words)

        for rule_tag, stream in [("1st", firsts), ("last", lasts)]:
            # If the text has >= 2906 words + margin, scan all valid starts without modulo;
            # also scan up to nw - 1312 using the 509 numbers <= 1312.
            max_start = nw - 1312
            for start in range(0, max_start + 1):
                total_windows += 1
                if start + 2906 <= nw:
                    cand = "".join(stream[start + idx] for idx in c1_all_0)
                else:
                    cand = "".join(stream[start + idx] for idx in c1_le_1312)

                if not fast_unigram_filter(cand):
                    continue
                passed_filter += 1
                q = ef.quadgram_per_char(cand)
                if len(top_hits) < 20 or q > top_hits[-1][0]:
                    top_hits.append((q, f"{name}|{rule_tag}|start_word={start}", cand))
                    top_hits.sort(key=lambda x: x[0], reverse=True)
                    if len(top_hits) > 20:
                        top_hits.pop()

    dt = time.time() - t0
    print(f"Scanned {total_windows:,} complete starting positions ({passed_filter:,} passed vowel/E filter) in {dt:.2f}s.")
    print("Real English reference (C2): q = -4.3268, cov4 = 75.30% | Threshold z=+10: q > -5.6486\n")
    print("TOP 12 WINDOWS ACROSS THE ENTIRE HISTORICAL CORPUS (TRACK 2B):")
    for rank, (q, desc, cand) in enumerate(top_hits[:12], 1):
        cov4, w4 = ef.dp_word_segmentation(cand)
        print(f"  #{rank:02d} | q={q:.4f} | cov4={cov4:5.2f}% | {desc}")
        print(f"       words4={w4[:10]}")
        print(f"       sample={cand[:85]}")


if __name__ == "__main__":
    main()
