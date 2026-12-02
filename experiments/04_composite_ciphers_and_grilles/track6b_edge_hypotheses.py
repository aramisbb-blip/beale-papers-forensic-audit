"""
Track 6B: Complementary Manual Hypotheses and Edge Cases on WARD_DOI.
Covers any remaining gaps:
1. Exclusive extraction over the 11 markers (>1312) and 19 values (>=1000):
   - excess (N - 1312) in WARD_DOI, lookup in Beale letters / Constitution / Pamphlet,
   - N mod 26, digit sum, AB/CD pairs.
2. Block acrostics: 1st and last number before/after each marker (>1312 and >=1000).
3. Second layer (Caesar / Affine / Atbash) applied to secondary attributes of WARD_DOI
   (concordance occurrence rank, 2nd letter, last letter, word length).
4. Books numbered backward (reverse word order) in 1885 Pamphlet,
   Beale Letters, and U.S. Constitution.
5. Alphabetical-padding filter: extract only the numbers that BREAK alphabetical
   order (L[i] < L[i-1]), in case ascending runs were deliberate nulls.
"""

import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from _paths import DATA_DIR, PROJECT_ROOT, setup_paths
setup_paths()

import string
from data_beale import CIPHER_1
from english_fitness import EnglishFitness
from track2_book_ciphers import load_candidate_corpora
from track3_doi_concordance import build_concordance_ranks
from track5_grille_skip_transposition import z_score_length_adjusted
from ward_1885_pamphlet import get_ward_doi_words, tokenize_words

ALPHA = string.ascii_uppercase


def main():
    ef = EnglishFitness()
    words = get_ward_doi_words(use_c2_overrides=True)
    nw = len(words)
    corpora = load_candidate_corpora()

    results = []
    short_notes = []

    def eval_cand(s: str, tag: str):
        clean = "".join(c for c in s.upper() if "A" <= c <= "Z")
        if len(clean) < 10:
            return
        if len(clean) < 20:
            short_notes.append((tag, clean))
            return
        q = ef.quadgram_per_char(clean)
        z = z_score_length_adjusted(q, len(clean))
        results.append((z, q, tag, clean))

    # 1. Direct analysis of the 11 markers (>1312) and 19 (>=1000)
    m11 = [x for x in CIPHER_1 if x > nw]
    m19 = [x for x in CIPHER_1 if x >= 1000]
    eval_cand("".join(words[(x - nw - 1) % nw][0] for x in m11), "MARKERS11|excess_N-1312_in_WARD_DOI")
    eval_cand("".join(words[(x - 1000 - 1) % nw][0] for x in m19), "MARKERS19|excess_N-1000_in_WARD_DOI")
    eval_cand("".join(ALPHA[x % 26] for x in m11), "MARKERS11|mod26")
    eval_cand("".join(ALPHA[x % 26] for x in m19), "MARKERS19|mod26")
    for bname in ["02_WARD_DOI_plus_BealeJan4", "07_Pamphlet_1885_Full", "09_WARD_DOI_plus_US_Constitution"]:
        bw = tokenize_words(corpora[bname])
        if len(bw) >= 2906:
            eval_cand("".join(bw[x - 1][0] for x in m11), f"MARKERS11|1st_in_{bname}")
            eval_cand("".join(bw[x - 1][0] for x in m19), f"MARKERS19|1st_in_{bname}")

    # 2. Block acrostics delimited by >=1000 (16 blocks) and >1312 (10 blocks)
    for th_name, th in [("gt1312", nw + 1), ("ge1000", 1000)]:
        blocks = []
        cur = []
        for x in CIPHER_1:
            if x >= th:
                if cur:
                    blocks.append(cur)
                    cur = []
            else:
                cur.append(x)
        if cur:
            blocks.append(cur)
        firsts = "".join(words[b[0] - 1][0] for b in blocks if b[0] <= nw)
        lasts = "".join(words[b[-1] - 1][0] for b in blocks if b[-1] <= nw)
        eval_cand(firsts, f"ACROSTIC|first_of_blocks_{th_name}")
        eval_cand(lasts, f"ACROSTIC|last_of_blocks_{th_name}")

    # 3. Caesar / Affine over secondary WARD_DOI attributes (concordance, 2nd letter, last letter, word length)
    c1_le = [x for x in CIPHER_1 if x <= nw]
    rfwd, rrev = build_concordance_ranks(words)
    sec_streams = {
        "conc_fwd": [(rfwd[x][1] - 1) % 26 for x in c1_le],
        "conc_rev": [(rrev[x][1] - 1) % 26 for x in c1_le],
        "second_let": [ord((words[x - 1][1] if len(words[x - 1]) > 1 else words[x - 1][0]).upper()) - 65 for x in c1_le],
        "last_let": [ord(words[x - 1][-1].upper()) - 65 for x in c1_le],
        "word_len": [(len(words[x - 1]) - 1) % 26 for x in c1_le],
    }
    for sname, arr in sec_streams.items():
        for a in [1, 3, 5, 7, 9, 11, 15, 17, 19, 21, 23, 25]:
            for b in range(26):
                dec = "".join(ALPHA[(a * v + b) % 26] for v in arr)
                eval_cand(dec, f"SEC_AFFINE|{sname}|a={a},b={b}")

    # 4. Books numbered backward (reverse word order)
    for bname, raw in corpora.items():
        bw = tokenize_words(raw)
        if len(bw) >= 2906:
            bw_rev = bw[::-1]
            eval_cand("".join(bw_rev[x - 1][0] for x in CIPHER_1), f"REV_BOOK_WORDS|1st|{bname}")

    # 5. Anti-Gillogly filter: extract only positions where L[i] < L[i-1] (alphabetical drops)
    l_509 = "".join(words[x - 1][0].upper() for x in c1_le)
    drops_only = "".join(l_509[i] for i in range(1, len(l_509)) if l_509[i] < l_509[i - 1])
    eval_cand(drops_only, "FILTER|strict_alpha_drops_only")

    results.sort(key=lambda r: r[0], reverse=True)
    print(f"Evaluated {len(results):,} variants in Track 6B (+ {len(short_notes)} short marker/acrostic strings).")
    print("\nDirect short strings (10-19 letters, direct visual inspection):")
    for tag, cl in short_notes:
        print(f"  {tag:48s} -> {cl}")

    print("\nTOP 12 CANDIDATES (TRACK 6B, z_adj > +10 required for a true finding):")
    for rank, (z, q, desc, cand) in enumerate(results[:12], 1):
        cov4, w4 = ef.dp_word_segmentation(cand)
        print(f"  #{rank:02d} | len={len(cand):3d} | z_adj={z:+5.2f} | q={q:.4f} | cov4={cov4:5.2f}% | {desc}")
        print(f"       words4={w4[:10]}")
        print(f"       sample={cand[:85]}")


if __name__ == "__main__":
    main()
