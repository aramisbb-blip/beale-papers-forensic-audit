"""
Track 0: Calibrated Cryptolinguistic Evaluation Engine (Anti-False-Positive).
Trains a flat table of log10 quadgrams (26^4 = 456,976 entries) over
more than 900,000 letters of authentic historical English (18th-19th c.: KJV Bible,
Constitution, Federalist Papers, Washington's Address, Treaties, and 1885 Beale Pamphlet)
and a dynamic-programming segmenter for real English words (>= 4 letters).
"""

import pathlib, sys
_ROOT = pathlib.Path(__file__).resolve().parents[1]
if str(_ROOT / "src") not in sys.path:
    sys.path.insert(0, str(_ROOT / "src"))

import glob
import json
import math
import os
import random
import re
from collections import Counter

CACHE_PATH = str(_ROOT / "data/models/quadgram_model_v1.json")
HIST_DIR = str(_ROOT / "data/corpora/historical_texts")


class EnglishFitness:
    def __init__(self):
        self.q_table: list[float] = []
        self.floor_val: float = -7.5
        self.lexicon_4plus: set[str] = set()
        self._load_or_build()

    def _load_or_build(self):
        if os.path.exists(CACHE_PATH):
            data = json.load(open(CACHE_PATH, "r"))
            self.q_table = data["q_table"]
            self.floor_val = data["floor_val"]
            self.lexicon_4plus = set(data["lexicon_4plus"])
            return

        from ward_1885_pamphlet import (
            BEALE_LETTER_JAN_4_1822,
            BEALE_LETTER_JAN_5_1822,
            BEALE_LETTER_MAY_9_1822,
            MORRISS_STATEMENT_1885,
            WARD_NARRATIVE_1885,
            get_ward_doi_words,
        )

        corpus_parts = [
            " ".join(get_ward_doi_words(use_c2_overrides=False)),
            BEALE_LETTER_JAN_4_1822,
            BEALE_LETTER_JAN_5_1822,
            BEALE_LETTER_MAY_9_1822,
            MORRISS_STATEMENT_1885,
            WARD_NARRATIVE_1885,
        ]
        for path in sorted(glob.glob(os.path.join(HIST_DIR, "*.txt"))):
            corpus_parts.append(open(path, "r", errors="ignore").read())

        full_text = "\n".join(corpus_parts)
        words_raw = re.findall(r"[A-Za-z]+", full_text.lower())
        word_counts = Counter(words_raw)

        # Clean >= 4-letter dictionary: words present in the historical corpus (freq >= 2 for len 4, >= 1 for len >= 5)
        # validated against lowercase /usr/share/dict/words to avoid typographical noise
        sys_dict = set()
        if os.path.exists("/usr/share/dict/words"):
            for line in open("/usr/share/dict/words", "r", errors="ignore"):
                w = line.strip()
                if w.isalpha() and w.islower() and 4 <= len(w) <= 16:
                    sys_dict.add(w)

        lex = set()
        for w, cnt in word_counts.items():
            if len(w) == 4 and cnt >= 2 and (not sys_dict or w in sys_dict):
                lex.add(w)
            elif 5 <= len(w) <= 16 and (cnt >= 2 or w in sys_dict):
                lex.add(w)
        # Add key >= 4-letter topographical/Beale vocabulary
        for extra in [
            "bedford", "buford", "bufords", "lynchburg", "virginia", "vault", "iron", "pots",
            "silver", "gold", "jewels", "miles", "feet", "yards", "rods", "chains", "links",
            "north", "south", "east", "west", "creek", "river", "mountain", "ridge", "cave",
            "stone", "rock", "tree", "marked", "buried", "deposit", "deposited", "excavation",
            "surface", "ground", "below", "deep", "degrees", "minutes", "bearing", "line",
            "oak", "pine", "chestnut", "spring", "branch", "fork", "trail", "road", "tavern",
        ]:
            if len(extra) >= 4:
                lex.add(extra)
        self.lexicon_4plus = lex

        # Build flat table of 26^4 log10 probabilities
        letters_only = [ord(c) - 97 for c in "".join(words_raw) if "a" <= c <= "z"]
        n_total = len(letters_only) - 3
        counts = [0] * (26**4)
        for i in range(n_total):
            idx = (((letters_only[i] * 26) + letters_only[i + 1]) * 26 + letters_only[i + 2]) * 26 + letters_only[i + 3]
            counts[idx] += 1

        self.floor_val = round(math.log10(0.1 / n_total), 5)
        self.q_table = [
            round(math.log10(c / n_total), 5) if c > 0 else self.floor_val
            for c in counts
        ]

        os.makedirs(os.path.dirname(CACHE_PATH), exist_ok=True)
        with open(CACHE_PATH, "w") as f:
            json.dump(
                {
                    "n_total": n_total,
                    "floor_val": self.floor_val,
                    "lexicon_4plus": sorted(self.lexicon_4plus),
                    "q_table": self.q_table,
                },
                f,
            )

    def quadgram_per_char(self, text: str) -> float:
        """Return mean log10 probability per quadgram (real English ~ -4.25, random ~ -6.8)."""
        nums = [ord(c) - 65 for c in text.upper() if "A" <= c <= "Z"]
        n = len(nums)
        if n < 4:
            return -9.0
        qt = self.q_table
        s = 0.0
        c0, c1, c2 = nums[0], nums[1], nums[2]
        for i in range(3, n):
            c3 = nums[i]
            s += qt[(((c0 * 26) + c1) * 26 + c2) * 26 + c3]
            c0, c1, c2 = c1, c2, c3
        return s / (n - 3)

    def dp_word_segmentation(self, text: str) -> tuple[float, list[str]]:
        """
        Optimal dynamic-programming segmentation maximizing characters covered
        exclusively by real words of >= 4 letters (non-overlapping).
        """
        s = "".join(c.lower() for c in text if c.isalpha())
        n = len(s)
        if n == 0:
            return 0.0, []
        lex = self.lexicon_4plus
        dp = [0] * (n + 1)
        choice = [None] * (n + 1)
        for i in range(n - 1, -1, -1):
            best = dp[i + 1]
            best_c = None
            max_l = min(16, n - i)
            for l in range(4, max_l + 1):
                w = s[i : i + l]
                if w in lex:
                    # Slight preference for longer real words
                    cand = l + dp[i + l]
                    if cand > best:
                        best = cand
                        best_c = (l, w)
            dp[i] = best
            choice[i] = best_c

        words = []
        idx = 0
        covered = 0
        while idx < n:
            if choice[idx] is not None:
                l, w = choice[idx]
                words.append(w)
                covered += l
                idx += l
            else:
                idx += 1
        return 100.0 * covered / n, words

    def full_report(self, text: str) -> dict:
        clean = "".join(c.upper() for c in text if "A" <= c.upper() <= "Z")
        qpc = self.quadgram_per_char(clean)
        cov4, words4 = self.dp_word_segmentation(clean)
        vowels = 100.0 * sum(1 for c in clean if c in "AEIOU") / max(1, len(clean))
        return {
            "len": len(clean),
            "q_per_char": round(qpc, 4),
            "cov4_pct": round(cov4, 2),
            "vowels_pct": round(vowels, 2),
            "words4_sample": words4[:20],
            "preview": clean[:90],
        }


if __name__ == "__main__":
    if str(_ROOT) not in sys.path:
        sys.path.insert(0, str(_ROOT))
    from data_beale import CIPHER_1, CIPHER_2, CIPHER_3
    from ward_1885_pamphlet import BEALE_LETTER_MAY_9_1822, get_ward_doi_words

    ef = EnglishFitness()
    print(f"Model built: >=4-letter vocabulary = {len(ef.lexicon_4plus)} words, floor={ef.floor_val}")

    ward_doi = get_ward_doi_words(use_c2_overrides=True)
    c2_dec = "".join(ward_doi[x - 1][0].upper() for x in CIPHER_2)
    c1_dec = "".join(ward_doi[x - 1][0].upper() for x in CIPHER_1 if x <= len(ward_doi))
    c3_dec = "".join(ward_doi[x - 1][0].upper() for x in CIPHER_3 if x <= len(ward_doi))
    may9 = "".join(c.upper() for c in BEALE_LETTER_MAY_9_1822 if c.isalpha())[:510]

    random.seed(42)
    doi_initials = [w[0].upper() for w in ward_doi]
    rand_doi_samples = [
        "".join(random.choice(doi_initials) for _ in range(509))
        for _ in range(200)
    ]
    q_null = [ef.quadgram_per_char(s) for s in rand_doi_samples]
    c_null = [ef.dp_word_segmentation(s)[0] for s in rand_doi_samples]
    import statistics
    q_mean, q_sd = statistics.mean(q_null), statistics.stdev(q_null)
    c_mean, c_sd = statistics.mean(c_null), statistics.stdev(c_null)

    print(f"\nNull control (200 samples of 509 DOI initials):")
    print(f"  q_per_char: mean={q_mean:.4f}, sd={q_sd:.4f} (z=+10 threshold -> {q_mean + 10*q_sd:.4f})")
    print(f"  cov4_pct  : mean={c_mean:.2f}%, sd={c_sd:.2f}% (z=+10 threshold -> {c_mean + 10*c_sd:.2f}%)")

    for label, s in [
        ("Beale Letter 1822 (510 chars)", may9),
        ("C2 decrypted with WARD_DOI (761)", c2_dec),
        ("C2 short span (120 chars)", c2_dec[:120]),
        ("C1 direct with WARD_DOI (509)", c1_dec),
        ("C3 direct with WARD_DOI (618)", c3_dec),
    ]:
        r = ef.full_report(s)
        zq = (r["q_per_char"] - q_mean) / q_sd
        zc = (r["cov4_pct"] - c_mean) / c_sd
        print(f"\n[{label}]")
        print(f"  q_per_char={r['q_per_char']:.4f} (z={zq:+.1f}) | cov4={r['cov4_pct']:.2f}% (z={zc:+.1f}) | vowels={r['vowels_pct']:.1f}%")
        print(f"  words4: {r['words4_sample'][:12]}")
        print(f"  preview: {r['preview']}")
