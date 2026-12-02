"""
Combined Test:
  1) Marker numbers (> 1312, plus > 1320, >= 1000, > 816 variants) act as LETTER INDICES
     within the document that reset the word counter to 0 at the word where that
     letter lands (w_step = 0: that same word becomes #1) or at the next word (w_step = +1).
  2) Simultaneously, the LENGTH L of each block (without markers) acts as the dedicated
     KEY for that block:
       - Mechanism 1: Numerical shift on the new base (x +- L, L - x, |x - L|,
         x +- (L - j), x +- dig(L), plus adjusting the letter index itself M +- L).
       - Mechanism 2: Caesar +- L, Beaufort L - c, Gronsfeld by digits of L, and Vigenère/Beaufort
         using word #L as key (both absolute DOI[L] and relative new_base[L]).
       - Mechanism 3: Word from the new base + extraction of its L-th letter (and L + offset_M).
       - Mechanism 4: Extraction from the new base + internal transposition by factors (r x c)
         and digits of L.
"""

import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from _paths import DATA_DIR, PROJECT_ROOT, setup_paths
setup_paths()

import re
import string
import time

from data_beale import CIPHER_1, DECLARATION_OF_INDEPENDENCE_RAW
from english_fitness import EnglishFitness
from test_block_own_length_as_key import assemble_decoded_blocks, best_factor_pair
from test_letter_index_word_reset import build_char_to_word_maps
from test_odd_lengths_key_on_even import columnar_by_key_ranks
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

ALPHA = string.ascii_uppercase


def parse_segments_with_markers(cipher: list[int], threshold: int) -> list[dict]:
    """
    Return an ordered list of non-empty blocks, recording ALL markers that
    immediately preceded each block (including double markers like [2160, 1780]).
    """
    segments = []
    pending_markers = []
    cur_nums = []
    for x in cipher:
        if x > threshold:
            if cur_nums:
                segments.append({
                    "markers_before": list(pending_markers),
                    "prev_m": pending_markers[-1] if pending_markers else 0,
                    "nums": list(cur_nums),
                    "len": len(cur_nums),
                })
                cur_nums = []
                pending_markers = [x]
            else:
                pending_markers.append(x)
        else:
            cur_nums.append(x)
    if cur_nums:
        segments.append({
            "markers_before": list(pending_markers),
            "prev_m": pending_markers[-1] if pending_markers else 0,
            "nums": list(cur_nums),
            "len": len(cur_nums),
        })
    return segments


def advance_base_by_markers(
    markers: list[int],
    cur_base_word: int,
    last_used_word: int,
    c2w: list[int],
    w_start: list[int],
    n_words: int,
    origin_mode: str,   # "ABS", "REL_BASE", "REL_LAST"
    w_step: int,        # 0 = same word, 1 = next word
    m_shift: int = 0,   # e.g. 0, +L_next, -L_next
) -> tuple[int, int]:
    n_chars = len(c2w)
    hit_off = 0
    for m in markers:
        step_c = (m - 1) + m_shift
        if origin_mode == "ABS":
            c_idx = step_c % n_chars
        elif origin_mode == "REL_BASE":
            c_idx = (w_start[cur_base_word] + step_c) % n_chars
        else:
            c_idx = (w_start[last_used_word] + step_c) % n_chars
        hit_w = c2w[c_idx]
        hit_off = max(0, c_idx - w_start[hit_w])
        cur_base_word = (hit_w + w_step) % n_words
        last_used_word = cur_base_word
    return cur_base_word, hit_off


def main():
    t0 = time.time()
    ef = EnglishFitness()

    ward_printed = get_ward_doi_words(use_c2_overrides=False)
    ward_c2 = get_ward_doi_words(use_c2_overrides=True)
    dunlap_w = tokenize_words(DECLARATION_OF_INDEPENDENCE_RAW)
    pamphlet_raw = (
        WARD_NARRATIVE_1885 + "\n" + MORRISS_STATEMENT_1885 + "\n"
        + BEALE_LETTER_JAN_4_1822 + "\n" + BEALE_LETTER_JAN_5_1822 + "\n" + BEALE_LETTER_MAY_9_1822
    )
    pamphlet_w = tokenize_words(pamphlet_raw)

    corpora = [
        ("WARD_DOI", ward_printed, ward_c2, None),
        ("DUNLAP_DOI", dunlap_w, dunlap_w, DECLARATION_OF_INDEPENDENCE_RAW),
        ("PAMPHLET_FULL", pamphlet_w, pamphlet_w, pamphlet_raw),
    ]

    top_hits = []
    total_tests = 0

    def record(s: str, tag: str):
        nonlocal total_tests
        if len(s) < 40:
            return
        total_tests += 1
        q = ef.quadgram_per_char(s)
        z = z_score_length_adjusted(q, len(s))
        if len(top_hits) < 15 or z > top_hits[-1][0]:
            top_hits.append((z, q, len(s), tag, s))
            top_hits.sort(key=lambda r: r[0], reverse=True)
            if len(top_hits) > 15:
                top_hits.pop()

    # Quick inspection of the canonical case on WARD_DOI (> 1312, ALPHA_ONLY)
    print("================================================================================")
    print(" 1. SAMPLE OF DIRECT CANONICAL CASES ON WARD_DOI (> 1312, A-Z LETTERS ONLY)")
    print("================================================================================")
    w_maps = build_char_to_word_maps(ward_printed)
    c2w_0, _, w_st_0 = w_maps["ALPHA_ONLY"]
    segs_1312 = parse_segments_with_markers(CIPHER_1, 1312)
    for w_step_lbl, ws in [("Letter's word = #1 (w+0)", 0), ("Next word = #1 (w+1)", 1)]:
        for op_lbl, fn_str in [("x + L", "add"), ("x - L", "sub"), ("Caesar - L", "caesar_sub"), ("Vigenère DOI[L]", "vig_L")]:
            cur_b, last_u = 0, 0
            out_s = []
            for seg in segs_1312:
                if seg["markers_before"]:
                    cur_b, _ = advance_base_by_markers(seg["markers_before"], cur_b, last_u, c2w_0, w_st_0, len(ward_c2), "ABS", ws, 0)
                ln = seg["len"]
                kw = re.sub(r"[^A-Za-z]", "", ward_c2[(ln - 1) % len(ward_c2)]).upper()
                for j, x in enumerate(seg["nums"]):
                    if fn_str == "add":
                        wi = (cur_b + (x + ln) - 1) % len(ward_c2)
                        out_s.append(ward_c2[wi][0].upper())
                    elif fn_str == "sub":
                        wi = (cur_b + (x - ln) - 1) % len(ward_c2)
                        out_s.append(ward_c2[wi][0].upper())
                    elif fn_str == "caesar_sub":
                        wi = (cur_b + x - 1) % len(ward_c2)
                        cv = ord(ward_c2[wi][0].upper()) - 65
                        out_s.append(ALPHA[(cv - ln) % 26])
                    else:
                        wi = (cur_b + x - 1) % len(ward_c2)
                        cv = ord(ward_c2[wi][0].upper()) - 65
                        kv = ord(kw[j % len(kw)]) - 65
                        out_s.append(ALPHA[(cv - kv) % 26])
                    last_u = wi
            joined = "".join(out_s)
            q = ef.quadgram_per_char(joined)
            z = z_score_length_adjusted(q, len(joined))
            cov4, _ = ef.dp_word_segmentation(joined)
            print(f"  [{w_step_lbl:25s} | {op_lbl:15s}] z_adj={z:+5.2f} | cov4={cov4:4.1f}% | {joined[:58]}")

    # =========================================================================
    # EXHAUSTIVE SWEEP OF THE 4 HYBRID FAMILIES
    # =========================================================================
    num_ops = [
        ("x+L", lambda x, ln, j, digs: x + ln),
        ("x-L", lambda x, ln, j, digs: x - ln),
        ("x+(L-1)", lambda x, ln, j, digs: x + ln - 1),
        ("x-(L-1)", lambda x, ln, j, digs: x - (ln - 1)),
        ("L-x", lambda x, ln, j, digs: ln - x),
        ("|x-L|", lambda x, ln, j, digs: abs(x - ln) or 1),
        ("x+(L-j)", lambda x, ln, j, digs: x + (ln - j)),
        ("x-(L-j)", lambda x, ln, j, digs: x - (ln - j)),
        ("x+digL", lambda x, ln, j, digs: x + digs[j % len(digs)]),
        ("x-digL", lambda x, ln, j, digs: x - digs[j % len(digs)]),
    ]

    for corp_name, cnt_w, dec_w, raw_txt in corpora:
        nw = len(dec_w)
        clean_words = [re.sub(r"[^A-Za-z]", "", w).upper() or "A" for w in dec_w]
        cmaps = build_char_to_word_maps(cnt_w, raw_txt)

        for map_name, (c2w, _, w_st) in cmaps.items():
            for th_name, th in [("GT1312", 1312), ("GT1320", 1320), ("GE1000", 999), ("GT816", 816)]:
                segs = parse_segments_with_markers(CIPHER_1, th)
                for orig in ("ABS", "REL_BASE", "REL_LAST"):
                    for w_step in (0, 1):  # 0 = word where letter lands, 1 = next word
                        # Optional M adjustments by +-L of next block (WARD_DOI >1312/>1320 only for focus)
                        m_shift_modes = [("M0", 0)]
                        if corp_name == "WARD_DOI" and th in (1312, 1320):
                            m_shift_modes.extend([("M+L", +1), ("M-L", -1), ("d-1", -999), ("d+1", +999)])

                        for ms_lbl, ms_code in m_shift_modes:
                            # Precompute the word base of each segment under this reset rule
                            seg_bases = []
                            cur_b, last_u = 0, 0
                            for seg in segs:
                                ln = seg["len"]
                                if seg["markers_before"]:
                                    if ms_code == 0:
                                        m_sh = 0
                                    elif ms_code == +1:
                                        m_sh = +ln
                                    elif ms_code == -1:
                                        m_sh = -ln
                                    elif ms_code == -999:
                                        m_sh = -1
                                    else:
                                        m_sh = +1
                                    cur_b, hit_off = advance_base_by_markers(
                                        seg["markers_before"], cur_b, last_u, c2w, w_st, nw, orig, w_step, m_sh
                                    )
                                else:
                                    hit_off = 0
                                seg_bases.append((seg, cur_b, hit_off))
                                # Update last_u to standard end of segment
                                last_u = (cur_b + seg["nums"][-1] - 1) % nw

                            prefix = f"{corp_name}|{map_name}|{th_name}|{orig}|w+{w_step}|{ms_lbl}"

                            # --- HYBRID 1: Numerical arithmetic with L on new base ---
                            for op_lbl, fn in num_ops:
                                dec_blks = []
                                for seg, base_w, _ in seg_bases:
                                    ln = seg["len"]
                                    digs = [int(d) for d in str(ln)]
                                    s_b = "".join(
                                        clean_words[(base_w + fn(x, ln, j, digs) - 1) % nw][0]
                                        for j, x in enumerate(seg["nums"])
                                    )
                                    dec_blks.append((seg, s_b))
                                for sub_m in ("ALL", "EVEN_ONLY"):
                                    if sub_m == "EVEN_ONLY" and ms_code != 0:
                                        continue
                                    orgs = assemble_decoded_blocks(dec_blks, sub_m)
                                    record(orgs["ORIG"], f"H1_NUM|{prefix}|{sub_m}|ORIG|{op_lbl}")
                                    if corp_name == "WARD_DOI" and ms_code == 0:
                                        record(orgs["LEN_ASC"], f"H1_NUM|{prefix}|{sub_m}|LEN_ASC|{op_lbl}")

                            if ms_code != 0:
                                continue

                            # --- HYBRID 2: Caesar / Vigenère word #L (absolute and relative) / Gronsfeld ---
                            for m2 in (
                                "CAESAR-L", "CAESAR+L", "BEAU_L",
                                "VIG_ABS_WORD_L", "VIG_REL_WORD_L", "BEAU_REL_WORD_L",
                                "GRONS-DIGL",
                            ):
                                dec_blks = []
                                for seg, base_w, _ in seg_bases:
                                    ln = seg["len"]
                                    digs = [int(d) for d in str(ln)]
                                    kw_abs = clean_words[(ln - 1) % nw]
                                    kw_rel = clean_words[(base_w + ln - 1) % nw]
                                    out_c = []
                                    for j, x in enumerate(seg["nums"]):
                                        cv = ord(clean_words[(base_w + x - 1) % nw][0]) - 65
                                        if m2 == "CAESAR-L":
                                            pv = (cv - ln) % 26
                                        elif m2 == "CAESAR+L":
                                            pv = (cv + ln) % 26
                                        elif m2 == "BEAU_L":
                                            pv = (ln - cv) % 26
                                        elif m2 == "VIG_ABS_WORD_L":
                                            pv = (cv - (ord(kw_abs[j % len(kw_abs)]) - 65)) % 26
                                        elif m2 == "VIG_REL_WORD_L":
                                            pv = (cv - (ord(kw_rel[j % len(kw_rel)]) - 65)) % 26
                                        elif m2 == "BEAU_REL_WORD_L":
                                            pv = ((ord(kw_rel[j % len(kw_rel)]) - 65) - cv) % 26
                                        else:
                                            pv = (cv - digs[j % len(digs)]) % 26
                                        out_c.append(ALPHA[pv])
                                    dec_blks.append((seg, "".join(out_c)))
                                for sub_m in ("ALL", "EVEN_ONLY"):
                                    orgs = assemble_decoded_blocks(dec_blks, sub_m)
                                    record(orgs["ORIG"], f"H2_ALPHA|{prefix}|{sub_m}|ORIG|{m2}")

                            # --- HYBRID 3: Internal letter governed by L (and by L + offset_M) ---
                            dec_l1, dec_l2 = [], []
                            for seg, base_w, hit_off in seg_bases:
                                ln = seg["len"]
                                c1, c2 = [], []
                                for x in seg["nums"]:
                                    w_str = clean_words[(base_w + x - 1) % nw]
                                    c1.append(w_str[(ln - 1) % len(w_str)])
                                    c2.append(w_str[(ln + hit_off - 1) % len(w_str)])
                                dec_l1.append((seg, "".join(c1)))
                                dec_l2.append((seg, "".join(c2)))
                            record(assemble_decoded_blocks(dec_l1, "ALL")["ORIG"], f"H3_LTH_CHAR|{prefix}|ALL")
                            record(assemble_decoded_blocks(dec_l2, "ALL")["ORIG"], f"H3_LTH+MOFF_CHAR|{prefix}|ALL")

                            # --- HYBRID 4: New letter-based origin + internal transposition by factors/digits of L ---
                            dec_rc, dec_dcol = [], []
                            for seg, base_w, _ in seg_bases:
                                ln = seg["len"]
                                sb = "".join(clean_words[(base_w + x - 1) % nw][0] for x in seg["nums"])
                                fp = best_factor_pair(ln)
                                if fp:
                                    r, c = fp
                                    s_rc = "".join(sb[row * c + col] for col in range(c) for row in range(r))
                                else:
                                    s_rc = sb[::-1]
                                dec_rc.append((seg, s_rc))
                                digs = [int(d) for d in str(ln)]
                                s_dc = columnar_by_key_ranks(sb, digs, False) if len(digs) >= 2 and ln >= len(digs) * 2 else sb
                                dec_dcol.append((seg, s_dc))
                            record(assemble_decoded_blocks(dec_rc, "ALL")["ORIG"], f"H4_FACTOR_RC|{prefix}|ALL")
                            record(assemble_decoded_blocks(dec_dcol, "ALL")["ORIG"], f"H4_DIG_COL|{prefix}|ALL")

    dt = time.time() - t0
    print(f"\n================================================================================")
    print(f" COMBINED RESULTS: LETTER-INDEX RESET + BLOCK LENGTH L KEY ({total_tests:,} TESTS IN {dt:.2f}s)")
    print("================================================================================")
    print("  (Real English reference C2: z_adj = +30.0, q = -4.3268, cov4 = 75.3% | Real threshold: z_adj > +10.0)\n")
    for rk, (z, q, ln, tag, txt) in enumerate(top_hits[:12], 1):
        cov4, w4 = ef.dp_word_segmentation(txt)
        print(f"    #{rk:02d} | len={ln:3d} | z_adj={z:+5.2f} | q={q:.4f} | cov4={cov4:5.1f}% | {tag}")
        print(f"          words4={w4[:7]} | sample={txt[:74]}")


if __name__ == "__main__":
    main()
