"""
Track 4: Manual Two-Stage Ciphers in Numeric Space (prior to WARD_DOI lookup).
Tests hand-executable arithmetic operations: successive differences/sums, numeric Autokey,
cross-keys with C2 and C3 (with shifts -25..+25), periodic historical/date/name keys
(continuous and with resets at markers >1312), and digit re-groupings.
"""

import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from _paths import DATA_DIR, PROJECT_ROOT, setup_paths
setup_paths()

from data_beale import CIPHER_1, CIPHER_2, CIPHER_3
from english_fitness import EnglishFitness
from ward_1885_pamphlet import get_ward_doi_words


def to_ward_initials(indices_1based: list[int], words: list[str], use_mod: bool = True) -> str:
    nw = len(words)
    out = []
    for x in indices_1based:
        if 1 <= x <= nw:
            out.append(words[x - 1][0].upper())
        elif use_mod and x != 0:
            out.append(words[(x - 1) % nw][0].upper())
    return "".join(out)


def main():
    ef = EnglishFitness()
    words = get_ward_doi_words(use_c2_overrides=True)
    nw = len(words)
    c1 = CIPHER_1
    c1_le = [x for x in c1 if x <= nw]
    candidates = []
    total = 0

    def record(seq_nums: list[int], tag: str, use_mod: bool = True):
        nonlocal total
        s = to_ward_initials(seq_nums, words, use_mod=use_mod)
        if len(s) < 350:
            return
        total += 1
        q = ef.quadgram_per_char(s)
        if len(candidates) < 25 or q > candidates[-1][0]:
            candidates.append((q, tag, s))
            candidates.sort(key=lambda r: r[0], reverse=True)
            if len(candidates) > 25:
                candidates.pop()

    # 1. Differences, sums, and sequential Autokey
    for label, arr in [("all520", c1), ("le1312", c1_le)]:
        record([abs(arr[i] - arr[i - 1]) for i in range(1, len(arr))], f"SEQ|abs_diff|{label}", use_mod=True)
        record([((arr[i] - arr[i - 1] - 1) % nw) + 1 for i in range(1, len(arr))], f"SEQ|mod_diff_fwd|{label}")
        record([((arr[i - 1] - arr[i] - 1) % nw) + 1 for i in range(1, len(arr))], f"SEQ|mod_diff_rev|{label}")
        record([((arr[i] + arr[i - 1] - 1) % nw) + 1 for i in range(1, len(arr))], f"SEQ|mod_sum|{label}")

        # Plaintext numeric autokey: P[i] = (arr[i] - P[i-1]) mod nw
        for p0 in [0, 1, 38, 71, 194]:
            p_list = []
            prev = p0
            for x in arr:
                cur = ((x - prev - 1) % nw) + 1
                p_list.append(cur)
                prev = cur
            record(p_list, f"SEQ|num_autokey_sub|p0={p0}|{label}")

    # 2. Block operations using the preceding marker (> 1312)
    # Segment at markers > 1312
    blocks = []
    cur_m = 0
    cur_b = []
    for x in c1:
        if x > nw:
            if cur_b:
                blocks.append((cur_m, cur_b))
                cur_b = []
            cur_m = x
        else:
            cur_b.append(x)
    if cur_b:
        blocks.append((cur_m, cur_b))

    for mode_name, fn in [
        ("sub_marker", lambda x, m: x - m),
        ("add_marker", lambda x, m: x + m),
        ("sub_excess", lambda x, m: x - (m - nw) if m > nw else x),
        ("add_excess", lambda x, m: x + (m - nw) if m > nw else x),
        ("sub_digsum", lambda x, m: x - sum(int(d) for d in str(m))),
        ("add_digsum", lambda x, m: x + sum(int(d) for d in str(m))),
        ("sub_last2", lambda x, m: x - (m % 100)),
        ("add_last2", lambda x, m: x + (m % 100)),
        ("sub_first2", lambda x, m: x - (m // 100)),
        ("add_first2", lambda x, m: x + (m // 100)),
    ]:
        seq = [((fn(x, m) - 1) % nw) + 1 for m, b in blocks for x in b]
        record(seq, f"MARKER_OP|{mode_name}")

    # 3. Cross-keys with C2 and C3 (alignments -25..+25)
    for other_name, other in [("C2", CIPHER_2), ("C3", CIPHER_3)]:
        lo = len(other)
        for base_name, arr in [("all520", c1), ("le1312", c1_le)]:
            for sh in range(-25, 26):
                record([((arr[i] - other[(i + sh) % lo] - 1) % nw) + 1 for i in range(len(arr))], f"CROSS|{base_name}-{other_name}|sh={sh}")
                record([((other[(i + sh) % lo] - arr[i] - 1) % nw) + 1 for i in range(len(arr))], f"CROSS|{other_name}-{base_name}|sh={sh}")
                record([((arr[i] + other[(i + sh) % lo] - 1) % nw) + 1 for i in range(len(arr))], f"CROSS|{base_name}+{other_name}|sh={sh}")
                record([abs(arr[i] - other[(i + sh) % lo]) for i in range(len(arr))], f"CROSS|abs({base_name}-{other_name})|sh={sh}")

    # 4. Cyclic numeric keys (dates, headers, and thematic words A=1..26 / A=0..25)
    num_keys = {
        "Y1817": [1, 8, 1, 7],
        "Y1819": [1, 8, 1, 9],
        "Y1820": [1, 8, 2, 0],
        "Y1821": [1, 8, 2, 1],
        "Y1822": [1, 8, 2, 2],
        "Y1832": [1, 8, 3, 2],
        "Y1845": [1, 8, 4, 5],
        "Y1885": [1, 8, 8, 5],
        "P1819_1821": [18, 19, 18, 21],
        "HEADER_71_194_38": [71, 194, 38],
        "MARKERS_10": [1701, 1629, 2018, 2160, 1780, 1496, 1817, 1431, 1706, 2906],
        "MARKER_SUMS": [9, 18, 11, 9, 16, 20, 17, 9, 14, 17],
    }
    kw_list = [
        "BEALE", "THOMASBEALE", "THOMASJBEALE", "MORRISS", "ROBERTMORRISS",
        "WARD", "JAMESBWARD", "BUFORD", "BUFORDS", "BEDFORD", "VIRGINIA",
        "LYNCHBURG", "STLOUIS", "SANTAFE", "JEFFERSON", "INDEPENDENCE",
        "DECLARATION", "TREASURE", "VAULT", "IRONPOT", "WASHINGTON", "MONTVALE",
        "GOOSECREEK", "PEAKSOFOTTER",
    ]
    for kw in kw_list:
        num_keys[f"KW1_{kw}"] = [ord(c) - 64 for c in kw]
        num_keys[f"KW0_{kw}"] = [ord(c) - 65 for c in kw]

    for kname, kvec in num_keys.items():
        kl = len(kvec)
        # Continuous (+/-) over le1312 and all520
        for arr_tag, arr in [("all520", c1), ("le1312", c1_le)]:
            record([((arr[i] - kvec[i % kl] - 1) % nw) + 1 for i in range(len(arr))], f"CYC_SUB|{kname}|{arr_tag}")
            record([((arr[i] + kvec[i % kl] - 1) % nw) + 1 for i in range(len(arr))], f"CYC_ADD|{kname}|{arr_tag}")
        # With reset at each marker > 1312
        seq_res_sub = []
        seq_res_add = []
        for _, b in blocks:
            for j, x in enumerate(b):
                seq_res_sub.append(((x - kvec[j % kl] - 1) % nw) + 1)
                seq_res_add.append(((x + kvec[j % kl] - 1) % nw) + 1)
        record(seq_res_sub, f"CYC_SUB_RESET|{kname}")
        record(seq_res_add, f"CYC_ADD_RESET|{kname}")

    # 5. Digit rules and continuous digit tape
    record([int(str(x)[::-1]) for x in c1], "DIGITS|reverse_each_num")
    record([sum(int(d) for d in str(x)) for x in c1], "DIGITS|sum_digits")
    tape = "".join(str(x) for x in c1)
    pairs2 = [int(tape[i : i + 2]) for i in range(0, len(tape) - 1, 2)]
    triples3 = [int(tape[i : i + 3]) for i in range(0, len(tape) - 2, 3)]
    record([x for x in pairs2 if x > 0], "DIGITS|tape_2digit_pairs")
    record([x for x in triples3 if x > 0], "DIGITS|tape_3digit_triples")

    print(f"Evaluated {total:,} two-stage arithmetic variants in Track 4.")
    print("Real English reference (C2): q = -4.3268, cov4 = 75.30% | Threshold z=+10: q > -5.6486\n")
    print("TOP 12 CANDIDATES (TRACK 4):")
    for rank, (q, desc, cand) in enumerate(candidates[:12], 1):
        cov4, w4 = ef.dp_word_segmentation(cand)
        vow = 100.0 * sum(1 for c in cand if c in "AEIOU") / len(cand)
        print(f"  #{rank:02d} | len={len(cand):3d} | q={q:.4f} | cov4={cov4:5.2f}% | vow={vow:4.1f}% | {desc}")
        print(f"       words4={w4[:10]}")
        print(f"       sample={cand[:85]}")


if __name__ == "__main__":
    main()
