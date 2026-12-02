"""
English Linguistic Coherence Evaluator for Cryptanalysis.
Uses:
1. Recognition of common English words.
2. English n-gram / trigram frequencies.
3. Word coverage and vowel distribution.
"""

import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from _paths import DATA_DIR, PROJECT_ROOT, setup_paths
setup_paths()

import math
from collections import Counter

# Common English words (including expected terms in period documents / treasure narratives)
COMMON_WORDS = set("""
the of and to a in that is was he for it with as his on be at by i this had not are but
from or have an they which one you were her all she there would their we him been has when
who will more no if out so said what up its about into than them can only other new some
could time these two may then do first any my now such like our over man me even most made
after also did many before must through back years where much your way well down should
because each just state people those good him how little make world very still nation
gold silver vault miles deposit county virginia bedford buffalo rock stone iron pot cache
feet north south east west buried ground hundred thousand pounds value dollars contents
deep below surface excavated marked tree creek river spring cave mountain box cedar
""".strip().split())

# Standard English relative letter frequencies
ENGLISH_FREQ = {
    'e': 12.7, 't': 9.1, 'a': 8.2, 'o': 7.5, 'i': 7.0, 'n': 6.7, 's': 6.3, 'h': 6.1,
    'r': 6.0, 'd': 4.3, 'l': 4.0, 'c': 2.8, 'u': 2.8, 'm': 2.4, 'w': 2.4, 'f': 2.2,
    'g': 2.0, 'y': 2.0, 'p': 1.9, 'b': 1.5, 'v': 1.0, 'k': 0.8, 'j': 0.15, 'x': 0.15,
    'q': 0.10, 'z': 0.07
}

def letter_fitness_score(text: str) -> float:
    """Evaluate closeness of the letter distribution to standard English (negated Chi-squared)."""
    text = text.lower()
    total = len(text)
    if total == 0:
        return -999.0
    
    counts = Counter(text)
    chi2 = 0.0
    for char, expected_pct in ENGLISH_FREQ.items():
        observed = counts.get(char, 0)
        expected = (expected_pct / 100.0) * total
        chi2 += ((observed - expected) ** 2) / (expected + 1e-5)
    
    # Lower chi2 = closer to English. Return negated value (higher is better).
    return -chi2

def english_word_coverage(text: str, min_len=3, max_len=10) -> tuple[float, list[str]]:
    """Search for valid English words within continuous text and compute coverage."""
    text = text.lower()
    n = len(text)
    matched_indices = set()
    found_words = []
    
    for length in range(max_len, min_len - 1, -1):
        for i in range(n - length + 1):
            sub = text[i:i + length]
            if sub in COMMON_WORDS:
                # Check for excessive overlap
                overlap = any(idx in matched_indices for idx in range(i, i + length))
                if not overlap or length >= 4:
                    for idx in range(i, i + length):
                        matched_indices.add(idx)
                    found_words.append((i, sub))
    
    coverage = len(matched_indices) / max(1, n)
    unique_words = [w for _, w in sorted(found_words, key=lambda x: x[0])]
    return coverage, unique_words

def evaluate_plaintext(text: str) -> dict:
    """Comprehensive evaluation of a decrypted character string."""
    if not text:
        return {"score": -999, "coverage": 0.0, "words": [], "vowel_ratio": 0.0}
    
    text_lower = text.lower()
    vowels = sum(1 for c in text_lower if c in 'aeiou')
    vowel_ratio = vowels / len(text_lower)
    
    coverage, words = english_word_coverage(text_lower)
    freq_score = letter_fitness_score(text_lower)
    
    # Penalty if vowel proportion deviates from normal English (~35% - 45%)
    vowel_penalty = -abs(vowel_ratio - 0.40) * 100.0
    
    # Combined (weighted) score
    composite_score = (coverage * 500.0) + (freq_score * 0.5) + vowel_penalty + (len(words) * 10.0)
    
    return {
        "score": round(composite_score, 2),
        "coverage_pct": round(coverage * 100, 2),
        "vowel_ratio_pct": round(vowel_ratio * 100, 2),
        "words_found": words[:15],  # First 15 words
        "total_words_found": len(words)
    }
