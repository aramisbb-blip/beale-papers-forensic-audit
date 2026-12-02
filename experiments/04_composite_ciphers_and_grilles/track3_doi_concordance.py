"""
Track 3: Manual Concordance, Mirror, Coordinate, and Indirect-Indexing Ciphers on WARD_DOI.
Tests hand-executable methods using Ward's 1885 Declaration of Independence,
including those where initials exhibit alphabetical runs (AAABBCDEFFI, ABCDEFGHIIJKLMMNO)
while the message resides in occurrence rank (concordance), neighboring words, mirror, or
double indirection with C2/C3.
"""

import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from _paths import DATA_DIR, PROJECT_ROOT, setup_paths
setup_paths()

import string
from data_beale import CIPHER_1, CIPHER_2, CIPHER_3
from english_fitness import EnglishFitness
from ward_1885_pamphlet import get_ward_doi_words

ALPHA = string.ascii_uppercase


def build_concordance_ranks(words: list[str]):
    by_init = {ch: [] for ch in ALPHA}
    for idx, w in enumerate(words, 1):
        ch = w[0].upper()
        if ch in by_init:
            by_init[ch].append(idx)
    rank_fwd = {}
    rank_rev = {}
    for ch, lst in by_init.items():
        total = len(lst)
        for pos0, word_idx in enumerate(lst):
            rank_fwd[word_idx] = (ord(ch) - 65, pos0 + 1, total)
            rank_rev[word_idx] = (ord(ch) - 65, total - pos0, total)
    return rank_fwd, rank_rev


def main():
    ef = EnglishFitness()
    candidates = []

    for use_ov in (True, False):
        for sec480 in (False, True):
            tag = f"ov={int(use_ov)},s480={int(sec480)}"
            words = get_ward_doi_words(use_c2_overrides=use_ov, use_second_480_span=sec480)
            nw = len(words)
            c1_valid = [x for x in CIPHER_1 if 1 <= x <= nw]

            # 1. Concordance occurrence-rank rules
            rfwd, rrev = build_concordance_ranks(words)
            for rname, rtable in [("fwd_rank", rfwd), ("rev_rank", rrev)]:
                modes = {
                    "rank_az": lambda L, r: (r - 1) % 26,
                    "rank_za": lambda L, r: (26 - r) % 26,
                    "L_plus_r": lambda L, r: (L + r) % 26,
                    "L_plus_r1": lambda L, r: (L + r - 1) % 26,
                    "L_minus_r": lambda L, r: (L - r) % 26,
                    "L_minus_r1": lambda L, r: (L - r + 1) % 26,
                    "r_minus_L": lambda L, r: (r - L) % 26,
                }
                for mname, fn in modes.items():
                    s = "".join(ALPHA[fn(rtable[x][0], rtable[x][1])] for x in c1_valid)
                    candidates.append((ef.quadgram_per_char(s), f"CONC|{tag}|{rname}|{mname}", s))

            # 2. Alphabetically sorted WARD_DOI table (unique & full)
            sorted_full = sorted(words, key=lambda w: w.lower())
            s_sf1 = "".join(sorted_full[x - 1][0].upper() for x in c1_valid)
            s_sfl = "".join(sorted_full[x - 1][-1].upper() for x in c1_valid)
            candidates.append((ef.quadgram_per_char(s_sf1), f"ALPHA_SORT_FULL|1st|{tag}", s_sf1))
            candidates.append((ef.quadgram_per_char(s_sfl), f"ALPHA_SORT_FULL|last|{tag}", s_sfl))

            # 3. Mirror from end of WARD_DOI (1313 - N) & word-offset (N + d)
            s_mir1 = "".join(words[nw - x][0].upper() for x in c1_valid)
            s_mirl = "".join(words[nw - x][-1].upper() for x in c1_valid)
            candidates.append((ef.quadgram_per_char(s_mir1), f"MIRROR_DOI|1st|{tag}", s_mir1))
            candidates.append((ef.quadgram_per_char(s_mirl), f"MIRROR_DOI|last|{tag}", s_mirl))

            for d in range(-30, 31):
                if d == 0:
                    continue
                s1 = "".join(words[(x - 1 + d) % nw][0].upper() for x in CIPHER_1)
                sl = "".join(words[(x - 1 + d) % nw][-1].upper() for x in CIPHER_1)
                candidates.append((ef.quadgram_per_char(s1), f"WORD_OFFSET|1st|d={d}|{tag}", s1))
                candidates.append((ef.quadgram_per_char(sl), f"WORD_OFFSET|last|d={d}|{tag}", sl))

            # 4. Self-step by word length (N +- len(DOI[N]))
            s_plus_len = "".join(words[(x - 1 + len(words[x - 1])) % nw][0].upper() for x in c1_valid)
            s_minus_len = "".join(words[(x - 1 - len(words[x - 1])) % nw][0].upper() for x in c1_valid)
            candidates.append((ef.quadgram_per_char(s_plus_len), f"SELF_LEN|+len|{tag}", s_plus_len))
            candidates.append((ef.quadgram_per_char(s_minus_len), f"SELF_LEN|-len|{tag}", s_minus_len))

    # 5. Indirect / Double Book Ciphers via C2 and C3
    words = get_ward_doi_words(use_c2_overrides=True)
    nw = len(words)
    c2_plain = "".join(words[x - 1][0].upper() for x in CIPHER_2)

    s_c2_char = "".join(c2_plain[(x - 1) % len(c2_plain)] for x in CIPHER_1)
    s_c2_no_mod = "".join(c2_plain[x - 1] for x in CIPHER_1 if x <= len(c2_plain))
    s_c1_c2_doi = "".join(words[CIPHER_2[(x - 1) % len(CIPHER_2)] - 1][0].upper() for x in CIPHER_1)
    s_c1_c3_doi = "".join(words[CIPHER_3[(x - 1) % len(CIPHER_3)] - 1][0].upper() for x in CIPHER_1)
    candidates.extend([
        (ef.quadgram_per_char(s_c2_char), "INDIRECT|C2_plaintext_mod761", s_c2_char),
        (ef.quadgram_per_char(s_c2_no_mod), "INDIRECT|C2_plaintext_le761", s_c2_no_mod),
        (ef.quadgram_per_char(s_c1_c2_doi), "INDIRECT|WARD_DOI[C2[C1]]", s_c1_c2_doi),
        (ef.quadgram_per_char(s_c1_c3_doi), "INDIRECT|WARD_DOI[C3[C1]]", s_c1_c3_doi),
    ])

    # 6. Split coordinates: (N // 10, N % 10 letter) & (AB, CD pairs)
    out_div10 = []
    for x in CIPHER_1:
        w_idx, ch_idx = divmod(x, 10)
        if 1 <= w_idx <= nw:
            w = words[w_idx - 1].upper()
            out_div10.append(w[ch_idx % len(w)])
    s_div10 = "".join(out_div10)
    candidates.append((ef.quadgram_per_char(s_div10), "COORD|word=N//10,char=N%10", s_div10))

    out_abcd = []
    for x in CIPHER_1:
        if x >= 100:
            ab, cd = divmod(x, 100)
            if 1 <= ab <= nw:
                out_abcd.append(words[ab - 1][0].upper())
            if 1 <= cd <= nw:
                out_abcd.append(words[cd - 1][0].upper())
        elif 1 <= x <= nw:
            out_abcd.append(words[x - 1][0].upper())
    s_abcd = "".join(out_abcd)
    candidates.append((ef.quadgram_per_char(s_abcd), "COORD|split_AB_CD_initials", s_abcd))

    candidates.sort(key=lambda r: r[0], reverse=True)
    print(f"Evaluated {len(candidates)} Concordance / Mirror / Double-Book variants in Track 3.")
    print("Real English reference (C2): q = -4.3268, cov4 = 75.30% | Threshold z=+10: q > -5.6486\n")
    print("TOP 12 CANDIDATES (TRACK 3):")
    for rank, (q, desc, cand) in enumerate(candidates[:12], 1):
        cov4, w4 = ef.dp_word_segmentation(cand)
        vow = 100.0 * sum(1 for c in cand if c in "AEIOU") / max(1, len(cand))
        print(f"  #{rank:02d} | len={len(cand):3d} | q={q:.4f} | cov4={cov4:5.2f}% | vow={vow:4.1f}% | {desc}")
        print(f"       words4={w4[:10]}")
        print(f"       sample={cand[:85]}")


if __name__ == "__main__":
    main()
