#!/usr/bin/env python3
"""
LINGUISTIC BRUTE FORCE ATTACK ON BEALE CIPHER BLOCK 3
======================================================

This enhanced version searches for transformations that produce COHERENT ENGLISH TEXT,
not just mathematically valid transformations.

Strategy:
- Try multiple transformation types
- Score results using linguistic analysis (n-grams, word patterns)
- Only report transformations that produce readable English
- Use the same scoring approach as the GPU shader (digrams, keywords)

Author: Antigravity AI
Date: 2026-01-25
"""

from pathlib import Path
import os
import json
import re
from typing import List, Tuple, Dict, Callable
from collections import defaultdict, Counter

# Configuration
BASE_DIR = str(Path(__file__).resolve().parents[2])
DOI_PATH = os.path.join(BASE_DIR, "data/dictionaries/declaration_of_independence_without_names.txt")
CIPHER3_PATH = os.path.join(BASE_DIR, "data/curated/beale_cipher3.txt")
RESULTS_PATH = os.path.join(BASE_DIR, "results/brute_force_cipher3_linguistic_findings.json")

# Linguistic scoring thresholds
MIN_LINGUISTIC_SCORE = 100.0  # Minimum score to consider a result
MIN_KEYWORD_MATCHES = 2       # Minimum semantic keyword matches

# Common English digrams (from the GPU shader)
COMMON_DIGRAMS = {
    'th': 30.0, 'he': 25.0, 'in': 20.0, 'er': 15.0, 'an': 15.0,
    'en': 12.0, 'at': 12.0, 'on': 12.0, 'nd': 10.0, 'or': 10.0,
    'ed': 10.0, 'es': 10.0, 'st': 10.0, 'te': 10.0, 'of': 10.0
}

# Common English trigrams
COMMON_TRIGRAMS = {
    'the': 50.0, 'and': 40.0, 'ing': 35.0, 'ion': 30.0, 'tio': 30.0,
    'ent': 25.0, 'for': 25.0, 'her': 20.0, 'ter': 20.0, 'hat': 20.0
}

# Beale-specific keywords (from legacy config)
BEALE_KEYWORDS = [
    'gold', 'silver', 'treasure', 'buried', 'vault', 'deposit', 'iron', 'pot',
    'bedford', 'virginia', 'location', 'feet', 'north', 'south', 'east', 'west',
    'miles', 'county', 'tavern', 'hotel', 'pounds', 'value', 'worth', 'jewels'
]

class LinguisticAttacker:
    def __init__(self):
        self.doi_words = []
        self.cipher3_full = []
        self.findings = []
        
    def load_data(self):
        """Load DOI dictionary and full Cipher 3"""
        print("📚 Loading Declaration of Independence...")
        with open(DOI_PATH, 'r') as f:
            self.doi_words = [line.strip().lower() for line in f if line.strip()]
        print(f"   Loaded {len(self.doi_words)} words from DOI")
        
        print("🎯 Loading Full Cipher 3...")
        with open(CIPHER3_PATH, 'r') as f:
            self.cipher3_full = [int(n.strip()) for n in f.read().split(',') if n.strip()]
        print(f"   Loaded {len(self.cipher3_full)} numbers from Cipher 3")
        
    def calculate_linguistic_score(self, text: str) -> Tuple[float, Dict]:
        """
        Calculate linguistic quality score for decoded text
        Returns: (score, details_dict)
        """
        score = 0.0
        details = {
            'vowel_count': 0,
            'digram_matches': 0,
            'trigram_matches': 0,
            'keyword_matches': [],
            'vowel_ratio': 0.0,
            'total_chars': len(text)
        }
        
        if not text:
            return 0.0, details
        
        # 1. Vowel scoring (English text is ~40% vowels)
        vowels = 'aeiou'
        vowel_count = sum(1 for c in text if c in vowels)
        details['vowel_count'] = vowel_count
        details['vowel_ratio'] = vowel_count / len(text) if len(text) > 0 else 0
        
        # Ideal vowel ratio is around 0.4, score based on proximity
        vowel_score = max(0, 100 - abs(0.4 - details['vowel_ratio']) * 200)
        score += vowel_score
        
        # 2. Digram scoring
        for i in range(len(text) - 1):
            digram = text[i:i+2]
            if digram in COMMON_DIGRAMS:
                score += COMMON_DIGRAMS[digram]
                details['digram_matches'] += 1
        
        # 3. Trigram scoring
        for i in range(len(text) - 2):
            trigram = text[i:i+3]
            if trigram in COMMON_TRIGRAMS:
                score += COMMON_TRIGRAMS[trigram]
                details['trigram_matches'] += 1
        
        # 4. Keyword matching (CRITICAL for Beale)
        for keyword in BEALE_KEYWORDS:
            if keyword in text:
                score += 500.0  # Huge bonus for Beale keywords
                details['keyword_matches'].append(keyword)
        
        # 5. Penalize excessive repetition
        char_counts = Counter(text)
        max_char_freq = max(char_counts.values()) if char_counts else 0
        if max_char_freq > len(text) * 0.3:  # If any char appears >30% of time
            score -= 100.0
        
        # 6. Penalize underscores (out of range markers)
        underscore_count = text.count('_')
        score -= underscore_count * 10.0
        
        return score, details
    
    def decode_with_transformation(self, 
                                   transform_func: Callable[[int, int], int],
                                   transform_name: str) -> Tuple[str, float, Dict]:
        """
        Apply transformation to full cipher and return decoded text with score
        """
        decoded = ""
        out_of_range = 0
        
        for pos, cipher_val in enumerate(self.cipher3_full):
            doi_idx = transform_func(cipher_val, pos)
            
            # Check if index is valid (1-based indexing)
            if 1 <= doi_idx <= len(self.doi_words):
                word = self.doi_words[doi_idx - 1]
                first_letter = word[0] if word else '_'
                decoded += first_letter
            else:
                decoded += '_'
                out_of_range += 1
        
        # Calculate linguistic score
        score, details = self.calculate_linguistic_score(decoded)
        details['out_of_range'] = out_of_range
        details['success_rate'] = ((len(self.cipher3_full) - out_of_range) / len(self.cipher3_full)) * 100
        
        return decoded, score, details
    
    def attack_simple_shifts(self):
        """Try simple constant shifts with linguistic validation"""
        print("\n🔍 Attack 1: Simple Shifts (with linguistic validation)")
        print("   Testing shifts from -1000 to +1000...")
        
        best_results = []
        
        for shift in range(-1000, 1001):
            if shift % 100 == 0:
                print(f"   Progress: shift {shift}")
            
            decoded, score, details = self.decode_with_transformation(
                lambda cipher_val, pos: cipher_val + shift,
                f"Simple Shift: {shift:+d}"
            )
            
            # Only keep results with good linguistic scores
            if score >= MIN_LINGUISTIC_SCORE or len(details['keyword_matches']) >= MIN_KEYWORD_MATCHES:
                result = {
                    'transformation': f"Simple Shift: {shift:+d}",
                    'shift': shift,
                    'decoded_text': decoded,
                    'linguistic_score': score,
                    'details': details,
                    'preview': decoded[:100]
                }
                best_results.append(result)
                print(f"\n   ✨ Found promising result!")
                print(f"      Shift: {shift:+d}")
                print(f"      Score: {score:.1f}")
                print(f"      Keywords: {details['keyword_matches']}")
                print(f"      Preview: {decoded[:80]}")
        
        return best_results
    
    def attack_position_shifts(self):
        """Try position-dependent shifts"""
        print("\n🔍 Attack 2: Position-Dependent Shifts")
        print("   Testing: cipher_val + (shift * position)")
        
        best_results = []
        
        for shift in range(-50, 51):
            if shift % 10 == 0:
                print(f"   Progress: position shift {shift}")
            
            decoded, score, details = self.decode_with_transformation(
                lambda cipher_val, pos: cipher_val + (shift * pos),
                f"Position Shift: {shift:+d}*pos"
            )
            
            if score >= MIN_LINGUISTIC_SCORE or len(details['keyword_matches']) >= MIN_KEYWORD_MATCHES:
                result = {
                    'transformation': f"Position Shift: {shift:+d}*pos",
                    'shift': shift,
                    'decoded_text': decoded,
                    'linguistic_score': score,
                    'details': details,
                    'preview': decoded[:100]
                }
                best_results.append(result)
                print(f"\n   ✨ Found promising result!")
                print(f"      Position Shift: {shift:+d}*pos")
                print(f"      Score: {score:.1f}")
                print(f"      Preview: {decoded[:80]}")
        
        return best_results
    
    def attack_keyword_based(self):
        """Try keyword-based shifts using DOI words"""
        print("\n🔍 Attack 3: Keyword-Based Shifts")
        print("   Testing DOI words as encryption keys...")
        
        best_results = []
        
        # Test first 200 DOI words as potential keywords
        for keyword_idx, keyword in enumerate(self.doi_words[:200]):
            if keyword_idx % 20 == 0:
                print(f"   Progress: testing keyword #{keyword_idx}")
            
            # Convert keyword to shift sequence
            keyword_shifts = [ord(c.upper()) - ord('A') + 1 
                            for c in keyword if 'A' <= c.upper() <= 'Z']
            
            if not keyword_shifts:
                continue
            
            decoded, score, details = self.decode_with_transformation(
                lambda cipher_val, pos: cipher_val + keyword_shifts[pos % len(keyword_shifts)],
                f"Keyword: '{keyword}'"
            )
            
            if score >= MIN_LINGUISTIC_SCORE or len(details['keyword_matches']) >= MIN_KEYWORD_MATCHES:
                result = {
                    'transformation': f"Keyword: '{keyword}'",
                    'keyword': keyword,
                    'keyword_shifts': keyword_shifts,
                    'decoded_text': decoded,
                    'linguistic_score': score,
                    'details': details,
                    'preview': decoded[:100]
                }
                best_results.append(result)
                print(f"\n   ✨ Found promising result!")
                print(f"      Keyword: '{keyword}'")
                print(f"      Score: {score:.1f}")
                print(f"      Keywords found: {details['keyword_matches']}")
                print(f"      Preview: {decoded[:80]}")
        
        return best_results
    
    def attack_modular_with_offset(self):
        """Try modular arithmetic with various parameters"""
        print("\n🔍 Attack 4: Modular Arithmetic")
        print("   Testing: (cipher_val + offset) % modulus")
        
        best_results = []
        
        # Test common moduli
        moduli = [256, 512, 1024, len(self.doi_words), 1000, 2000]
        
        for modulus in moduli:
            print(f"   Testing modulus: {modulus}")
            
            for offset in range(-100, 101, 10):
                decoded, score, details = self.decode_with_transformation(
                    lambda cipher_val, pos: ((cipher_val + offset) % modulus) + 1,
                    f"Modular: (val + {offset}) % {modulus}"
                )
                
                if score >= MIN_LINGUISTIC_SCORE or len(details['keyword_matches']) >= MIN_KEYWORD_MATCHES:
                    result = {
                        'transformation': f"Modular: (val + {offset}) % {modulus}",
                        'modulus': modulus,
                        'offset': offset,
                        'decoded_text': decoded,
                        'linguistic_score': score,
                        'details': details,
                        'preview': decoded[:100]
                    }
                    best_results.append(result)
                    print(f"\n   ✨ Found promising result!")
                    print(f"      Modular: (val + {offset}) % {modulus}")
                    print(f"      Score: {score:.1f}")
                    print(f"      Preview: {decoded[:80]}")
        
        return best_results
    
    def run_all_attacks(self):
        """Execute all attack strategies with linguistic validation"""
        print("=" * 80)
        print("🚀 LINGUISTIC BRUTE FORCE ATTACK ON BEALE CIPHER BLOCK 3")
        print("=" * 80)
        print(f"Target: Full Cipher 3 ({len(self.cipher3_full)} numbers)")
        print(f"DOI Dictionary: {len(self.doi_words)} words")
        print(f"Minimum Linguistic Score: {MIN_LINGUISTIC_SCORE}")
        print(f"Minimum Keyword Matches: {MIN_KEYWORD_MATCHES}")
        print("=" * 80)
        
        all_results = []
        
        # Run all attacks
        all_results.extend(self.attack_simple_shifts())
        all_results.extend(self.attack_position_shifts())
        all_results.extend(self.attack_keyword_based())
        all_results.extend(self.attack_modular_with_offset())
        
        # Sort by linguistic score
        all_results.sort(key=lambda x: x['linguistic_score'], reverse=True)
        
        print("\n" + "=" * 80)
        print(f"📊 RESULTS SUMMARY")
        print("=" * 80)
        print(f"Total promising transformations found: {len(all_results)}")
        
        if all_results:
            print("\n🏆 TOP 10 RESULTS (by linguistic score):")
            print("-" * 80)
            
            for i, result in enumerate(all_results[:10], 1):
                print(f"\n#{i}. {result['transformation']}")
                print(f"   Score: {result['linguistic_score']:.1f}")
                print(f"   Keywords: {result['details']['keyword_matches']}")
                print(f"   Digrams: {result['details']['digram_matches']}")
                print(f"   Trigrams: {result['details']['trigram_matches']}")
                print(f"   Vowel Ratio: {result['details']['vowel_ratio']:.2%}")
                print(f"   Success Rate: {result['details']['success_rate']:.1f}%")
                print(f"   Preview: {result['preview']}")
        else:
            print("\n❌ No transformations met the linguistic quality threshold")
            print("💡 Consider:")
            print("   - Lowering MIN_LINGUISTIC_SCORE")
            print("   - Trying more complex transformations")
            print("   - Using different base dictionaries")
        
        self.findings = all_results
        self.save_results()
    
    def save_results(self):
        """Save all findings to JSON"""
        print(f"\n💾 Saving results to: {RESULTS_PATH}")
        
        results = {
            "attack_date": "2026-01-25",
            "cipher_size": len(self.cipher3_full),
            "doi_dictionary_size": len(self.doi_words),
            "min_linguistic_score": MIN_LINGUISTIC_SCORE,
            "min_keyword_matches": MIN_KEYWORD_MATCHES,
            "total_findings": len(self.findings),
            "findings": self.findings
        }
        
        with open(RESULTS_PATH, 'w') as f:
            json.dump(results, f, indent=2)
        
        print(f"   Saved {len(self.findings)} findings")
        
        # Also save top result to separate file if exists
        if self.findings:
            top_result = self.findings[0]
            top_path = os.path.join(BASE_DIR, "results/cipher3_top_linguistic_result.txt")
            
            with open(top_path, 'w') as f:
                f.write("BEALE CIPHER 3 - TOP LINGUISTIC RESULT\n")
                f.write("=" * 80 + "\n\n")
                f.write(f"Transformation: {top_result['transformation']}\n")
                f.write(f"Linguistic Score: {top_result['linguistic_score']:.1f}\n")
                f.write(f"Keywords Found: {top_result['details']['keyword_matches']}\n")
                f.write(f"Success Rate: {top_result['details']['success_rate']:.1f}%\n\n")
                f.write("DECODED TEXT:\n")
                f.write("-" * 80 + "\n")
                f.write(top_result['decoded_text'])
                f.write("\n" + "-" * 80 + "\n")
            
            print(f"   Saved top result to: {top_path}")

def main():
    attacker = LinguisticAttacker()
    attacker.load_data()
    attacker.run_all_attacks()
    
    print("\n" + "=" * 80)
    print("🏁 LINGUISTIC BRUTE FORCE ATTACK COMPLETE")
    print("=" * 80)

if __name__ == "__main__":
    main()
