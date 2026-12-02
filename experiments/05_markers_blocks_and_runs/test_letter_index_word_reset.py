"""
Exhaustive Test of the Word-Counter Reset by Letter-Index Hypothesis (> 1312):
- Each number > 1312 (plus > 1320, >= 1000, > 816 variants) acts as a LETTER INDEX
  within the Declaration of Independence (~6,400 letters).
- Locate word W_k where that letter M falls, reset the word counter for the next
  block to 0, and take the FOLLOWING word (W_{k+1}) as word #1 of the new block
  (also testing W_k and W_{k+2}, as well as +-5 letter tolerances).
- Evaluate absolute letter counting from the start of the DOI, relative/cumulative counting
  from the current base and from the last word used; A-Z letters only vs. letters+spaces
  vs. raw text with punctuation; silent marker vs. emitting that letter; over WARD_DOI,
  DUNLAP_DOI, and the remaining pamphlet texts.
"""

import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from _paths import DATA_DIR, PROJECT_ROOT, setup_paths
setup_paths()

import re
import time

from data_beale import CIPHER_1, DECLARATION_OF_INDEPENDENCE_RAW
from english_fitness import EnglishFitness
from track5_grille_skip_transposition import z_score_length_adjusted
from ward_1885_pamphlet import (
    BEALE_LETTER_JAN_4_1822,
    BEALE_LETTER_JAN_5_1822,
    BEALE_LETTER_MAY_9_1822,
    MORRISS_STATEMENT_1885,
    WARD_NARRATIVE_1885,
    get_ward_doi_words,
    tokenize_words,
)


def build_char_to_word_maps(words: list[str], raw_text: str | None = None) -> dict[str, tuple[list[int], str, list[int]]]:
    """
    Build maps from a 0-based letter/character index to 0-based word W_k:
      - char_to_word: list where char_to_word[c_idx] = word_idx
      - chars_str: corresponding character string
      - word_first_char: index of the first character of each word W_k
    """
    maps = {}

    # 1. ALPHA_ONLY: only concatenated A-Z letters from words
    c2w_alpha = []
    ch_alpha = []
    w_start_alpha = []
    for w_idx, w in enumerate(words):
        clean_w = re.sub(r"[^A-Za-z]", "", w).upper()
        w_start_alpha.append(len(ch_alpha))
        for ch in clean_w:
            c2w_alpha.append(w_idx)
            ch_alpha.append(ch)
    maps["ALPHA_ONLY"] = (c2w_alpha, "".join(ch_alpha), w_start_alpha)

    # 2. WITH_SPACES: A-Z letters separated by exactly 1 space between words
    c2w_sp = []
    ch_sp = []
    w_start_sp = []
    for w_idx, w in enumerate(words):
        clean_w = re.sub(r"[^A-Za-z]", "", w).upper()
        w_start_sp.append(len(ch_sp))
        for ch in clean_w:
            c2w_sp.append(w_idx)
            ch_sp.append(ch)
        if w_idx + 1 < len(words):
            # If it lands directly on the space after W_k, associate it with W_k (so the next word remains W_{k+1})
            c2w_sp.append(w_idx)
            ch_sp.append(" ")
    maps["WITH_SPACES"] = (c2w_sp, "".join(ch_sp), w_start_sp)

    # 3. RAW_TEXT (if raw text with commas/periods exists, normalized to single spaces)
    if raw_text:
        norm = re.sub(r"\s+", " ", raw_text.strip())
        c2w_raw = []
        ch_raw = []
        w_start_raw = []
        cur_w = 0
        in_word = False
        for ch in norm:
            if ch.isalnum() or ch == "'":
                if not in_word:
                    w_start_raw.append(len(ch_raw))
                    in_word = True
                c2w_raw.append(min(cur_w, len(words) - 1))
                ch_raw.append(ch.upper())
            else:
                if in_word:
                    in_word = False
                    cur_w = min(cur_w + 1, len(words) - 1)
                # Punctuation/space between cur_w-1 and cur_w is assigned to the just-finished word (cur_w - 1)
                c2w_raw.append(max(0, cur_w - 1))
                ch_raw.append(ch)
        if len(w_start_raw) >= len(words) - 5:
            # Pad safely if token count differs by 1-2 tokens
            while len(w_start_raw) < len(words):
                w_start_raw.append(len(ch_raw) - 1)
            maps["RAW_PUNCT_SPACES"] = (c2w_raw, "".join(ch_raw), w_start_raw)

    return maps


def decode_with_letter_reset(
    cipher: list[int],
    words: list[str],
    c2w: list[int],
    chars_str: str,
    w_start: list[int],
    threshold: int,
    origin_mode: str,       # "ABS", "REL_BASE", "REL_LAST"
    word_step_after: int,   # +1 = "next word as #1", 0 = "that same word as #1", +2
    char_delta: int,        # fine adjustment -5..+5 in letter count (1-based by default when char_delta=0)
    emit_mode: str,         # "SILENT", "LETTER_AT_M", "NEW_WORD_1"
    letter_rule: str,       # "1st", "last", "hit_offset"
) -> str:
    n_words = len(words)
    n_chars = len(c2w)
    cur_base_word = 0       # at start of document, word 1 is words[0]
    last_used_word = 0
    hit_letter_offset = 0   # position within the word where letter M landed
    out = []

    for val in cipher:
        if val > threshold:
            # val is a letter index! (1-based when char_delta == 0 -> val - 1)
            step_chars = (val - 1) + char_delta
            if origin_mode == "ABS":
                c_idx = step_chars % n_chars
            elif origin_mode == "REL_BASE":
                c_idx = (w_start[cur_base_word] + step_chars) % n_chars
            else:  # REL_LAST
                c_idx = (w_start[last_used_word] + step_chars) % n_chars

            hit_word = c2w[c_idx]
            hit_letter_offset = max(0, c_idx - w_start[hit_word])
            cur_base_word = (hit_word + word_step_after) % n_words
            last_used_word = cur_base_word

            if emit_mode == "LETTER_AT_M":
                ch_m = chars_str[c_idx]
                if ch_m.isalpha():
                    out.append(ch_m)
                else:
                    out.append(words[cur_base_word][0].upper())
            elif emit_mode == "NEW_WORD_1":
                out.append(words[cur_base_word][0].upper())
        else:
            w_idx = (cur_base_word + (val - 1)) % n_words
            last_used_word = w_idx
            w = re.sub(r"[^A-Za-z]", "", words[w_idx]).upper()
            if not w:
                continue
            if letter_rule == "1st":
                out.append(w[0])
            elif letter_rule == "last":
                out.append(w[-1])
            elif letter_rule == "hit_offset":
                out.append(w[hit_letter_offset % len(w)])

    return "".join(out)


def main():
    t0 = time.time()
    ef = EnglishFitness()

    ward_c2 = get_ward_doi_words(use_c2_overrides=True)
    # Count real 1885 printed letters (without artificial 'y' in 'yfundamentally' or 'x' in 'xhave'!)
    ward_printed = get_ward_doi_words(use_c2_overrides=False)
    dunlap_words = tokenize_words(DECLARATION_OF_INDEPENDENCE_RAW)
    beale_letters_raw = BEALE_LETTER_JAN_4_1822 + "\n" + BEALE_LETTER_JAN_5_1822 + "\n" + BEALE_LETTER_MAY_9_1822
    pamphlet_raw = WARD_NARRATIVE_1885 + "\n" + MORRISS_STATEMENT_1885 + "\n" + beale_letters_raw

    corpora = [
        ("WARD_PRINTED_1312", ward_printed, ward_c2, None),
        ("DUNLAP_1320", dunlap_words, dunlap_words, DECLARATION_OF_INDEPENDENCE_RAW),
        ("BEALE_JAN4_1822", tokenize_words(BEALE_LETTER_JAN_4_1822), tokenize_words(BEALE_LETTER_JAN_4_1822), BEALE_LETTER_JAN_4_1822),
        ("PAMPHLET_1885_FULL", tokenize_words(pamphlet_raw), tokenize_words(pamphlet_raw), pamphlet_raw),
    ]

    print("================================================================================")
    print(" 1. EXACT INSPECTION: WHICH LETTER AND WORD DOES EACH NUMBER > 1312 HIT IN WARD_DOI?")
    print("================================================================================")
    ward_maps = build_char_to_word_maps(ward_printed)
    c2w_a, ch_a, w_st_a = ward_maps["ALPHA_ONLY"]
    c2w_s, ch_s, w_st_s = ward_maps["WITH_SPACES"]
    print(f"  WARD_DOI length: {len(ward_printed)} words | {len(ch_a):,} A-Z letters | {len(ch_s):,} letters+spaces\n")
    print(f"  {'Marker':<9} | {'Letter #M (A-Z only) -> Word K -> New Word #1 (K+1)':<58} | {'New #1 (with spaces)'}")
    print("  " + "-" * 98)
    for m in [x for x in CIPHER_1 if x > 1312]:
        k_a = c2w_a[m - 1]
        let_a = ch_a[m - 1]
        next_w_a = ward_printed[(k_a + 1) % len(ward_printed)]
        k_s = c2w_s[m - 1]
        next_w_s = ward_printed[(k_s + 1) % len(ward_printed)]
        print(
            f"  {m:<9d} | '{let_a}' in #{k_a+1:<4d} ({ward_printed[k_a]:<15s}) -> #1 = #{k_a+2:<4d} '{next_w_a}'"
            f"{'':<8s} | #{k_s+2:<4d} '{next_w_s}'"
        )

    # Display exact direct readings for the requested canonical case
    print("\n  --- Exact canonical case requested (WARD_DOI, threshold >1312, next word = #1) ---")
    for cname, cmap_key in [("A-Z letters only", "ALPHA_ONLY"), ("Letters + spaces", "WITH_SPACES")]:
        c2w, ch_str, w_st = ward_maps[cmap_key]
        for orig in ["ABS", "REL_BASE", "REL_LAST"]:
            s_out = decode_with_letter_reset(
                CIPHER_1, ward_c2, c2w, ch_str, w_st,
                threshold=1312, origin_mode=orig, word_step_after=1,
                char_delta=0, emit_mode="SILENT", letter_rule="1st",
            )
            q = ef.quadgram_per_char(s_out)
            z = z_score_length_adjusted(q, len(s_out))
            cov4, w4 = ef.dp_word_segmentation(s_out)
            print(f"    [{cname:17s} | {orig:8s}] z_adj={z:+5.2f} | q={q:.4f} | cov4={cov4:4.1f}% | {s_out[:68]}")

    print("\n================================================================================")
    print(" 2. EXHAUSTIVE SWEEP OF ALL VARIANTS AND COUNTING TOLERANCES")
    print("================================================================================")
    top_1st = []
    top_all = []
    total_tests = 0

    def record(s: str, tag: str, is_1st: bool):
        nonlocal total_tests
        if len(s) < 100:
            return
        total_tests += 1
        q = ef.quadgram_per_char(s)
        z = z_score_length_adjusted(q, len(s))
        if len(top_all) < 10 or z > top_all[-1][0]:
            top_all.append((z, q, tag, s))
            top_all.sort(key=lambda r: r[0], reverse=True)
            if len(top_all) > 10:
                top_all.pop()
        if is_1st and (len(top_1st) < 12 or z > top_1st[-1][0]):
            top_1st.append((z, q, tag, s))
            top_1st.sort(key=lambda r: r[0], reverse=True)
            if len(top_1st) > 12:
                top_1st.pop()

    for corp_name, count_words, decode_words, raw_txt in corpora:
        cmaps = build_char_to_word_maps(count_words, raw_txt)
        for map_name, (c2w, ch_str, w_st) in cmaps.items():
            for thresh in [1312, 1320, 999, 816]:
                for orig in ["ABS", "REL_BASE", "REL_LAST"]:
                    for w_step in [1, 0, 2]:
                        # Wide -5..+5 tolerance on manual letter counting for the primary case (1st, SILENT)
                        deltas = range(-5, 6) if w_step in (0, 1) else [0, 1]
                        for c_delta in deltas:
                            for emit in ["SILENT", "LETTER_AT_M", "NEW_WORD_1"]:
                                s1 = decode_with_letter_reset(
                                    CIPHER_1, decode_words, c2w, ch_str, w_st,
                                    threshold=thresh, origin_mode=orig, word_step_after=w_step,
                                    char_delta=c_delta, emit_mode=emit, letter_rule="1st",
                                )
                                tag_base = f"{corp_name}|{map_name}|>{thresh}|{orig}|w+{w_step}|d={c_delta}|{emit}"
                                record(s1, tag_base + "|1st", True)
                                record(s1[::-1], tag_base + "|1st|REV", True)

                                if c_delta == 0 and emit == "SILENT":
                                    for lrule in ["last", "hit_offset"]:
                                        s_alt = decode_with_letter_reset(
                                            CIPHER_1, decode_words, c2w, ch_str, w_st,
                                            threshold=thresh, origin_mode=orig, word_step_after=w_step,
                                            char_delta=0, emit_mode="SILENT", letter_rule=lrule,
                                        )
                                        record(s_alt, tag_base + f"|{lrule}", lrule != "last")

    # Also test reordering the decoded blocks by the letter-marker value!
    c2w, ch_str, w_st = ward_maps["ALPHA_ONLY"]
    for orig in ["ABS", "REL_BASE"]:
        blocks_by_marker = []
        cur_base = 0
        cur_chars = []
        cur_m = 0
        for val in CIPHER_1:
            if val > 1312:
                blocks_by_marker.append((cur_m, "".join(cur_chars)))
                cur_chars = []
                cur_m = val
                c_idx = ((val - 1) if orig == "ABS" else (w_st[cur_base] + val - 1)) % len(c2w)
                cur_base = (c2w[c_idx] + 1) % len(ward_c2)
            else:
                cur_chars.append(ward_c2[(cur_base + val - 1) % len(ward_c2)][0].upper())
        blocks_by_marker.append((cur_m, "".join(cur_chars)))
        sorted_by_m = "".join(b for _, b in sorted(blocks_by_marker, key=lambda r: r[0]))
        sorted_by_len = "".join(b for _, b in sorted(blocks_by_marker, key=lambda r: len(r)))
        record(sorted_by_m, f"SORT_BLOCKS_BY_MARKER|{orig}|1st", True)
        record(sorted_by_len, f"SORT_BLOCKS_BY_LEN|{orig}|1st", True)

    dt = time.time() - t0
    print(f"  Evaluated {total_tests:,} letter-index reset configurations in {dt:.2f}s.")
    print("  (Real English reference C2: z_adj = +30.0, q = -4.3268, cov4 = 75.3% | Real threshold: z_adj > +10.0)\n")
    print("  --- TOP 8 BY INITIALS / LETTER OFFSET (WITHOUT '-E/-S/-D/-T' ENDING BIAS) ---")
    for rk, (z, q, tag, txt) in enumerate(top_1st[:8], 1):
        cov4, w4 = ef.dp_word_segmentation(txt)
        print(f"    #{rk:02d} | len={len(txt):3d} | z_adj={z:+5.2f} | q={q:.4f} | cov4={cov4:4.1f}% | {tag}")
        print(f"          words4={w4[:6]} | sample={txt[:72]}")

    print("\n  --- TOP 4 OVERALL (INCLUDING LAST-LETTER RULE) ---")
    for rk, (z, q, tag, txt) in enumerate(top_all[:4], 1):
        cov4, w4 = ef.dp_word_segmentation(txt)
        print(f"    #{rk:02d} | len={len(txt):3d} | z_adj={z:+5.2f} | q={q:.4f} | cov4={cov4:4.1f}% | {tag}")
        print(f"          words4={w4[:6]} | sample={txt[:72]}")


if __name__ == "__main__":
    main()
