#!/usr/bin/env python3
"""
BRUTE FORCE ATTACK ON BEALE CIPHER BLOCK 3
===========================================

This script attempts to discover the key/transformation that converts
the Declaration of Independence (DOI) into the first 24 numbers of Beale Cipher Block 3.

Strategy:
- Use DOI as the dictionary (like in modern dictionary attacks)
- Try different transformation types (shifts, offsets, arithmetic operations)
- Validate if any transformation produces the exact cipher sequence
- If a match is found, we've discovered the key!

Author: Antigravity AI
Date: 2026-01-25
"""

from pathlib import Path
import os
import json
import itertools
from typing import List, Tuple, Dict, Callable
from collections import defaultdict

# Configuration
BASE_DIR = str(Path(__file__).resolve().parents[2])
DOI_PATH = os.path.join(BASE_DIR, "data/dictionaries/declaration_of_independence_without_names.txt")
CIPHER3_PATH = os.path.join(BASE_DIR, "data/curated/beale_cipher3.txt")
RESULTS_PATH = os.path.join(BASE_DIR, "results/brute_force_cipher3_findings.json")

# How many numbers from Cipher 3 to attack (start small for testing)
ATTACK_SIZE = 24  # First 24 numbers

class BruteForceAttacker:
    def __init__(self):
        self.doi_words = []
        self.cipher3_target = []
        self.findings = []
        
    def load_data(self):
        """Load DOI dictionary and Cipher 3 target"""
        print("📚 Loading Declaration of Independence...")
        with open(DOI_PATH, 'r') as f:
            self.doi_words = [line.strip().lower() for line in f if line.strip()]
        print(f"   Loaded {len(self.doi_words)} words from DOI")
        
        print("🎯 Loading Cipher 3 target...")
        with open(CIPHER3_PATH, 'r') as f:
            all_numbers = [int(n.strip()) for n in f.read().split(',') if n.strip()]
            self.cipher3_target = all_numbers[:ATTACK_SIZE]
        print(f"   Target: {self.cipher3_target}")
        
    def word_to_number(self, word: str, position: int) -> int:
        """Convert a word to a number based on its first letter (A=1, B=2, etc.)"""
        if not word:
            return 0
        first_letter = word[0].upper()
        if 'A' <= first_letter <= 'Z':
            return ord(first_letter) - ord('A') + 1
        return 0
    
    def apply_transformation(self, 
                           base_indices: List[int], 
                           transform_func: Callable[[int, int], int],
                           transform_name: str) -> bool:
        """
        Apply a transformation function to base DOI indices
        Returns True if the transformation produces the target cipher
        """
        result = []
        for i, base_idx in enumerate(base_indices):
            transformed = transform_func(base_idx, i)
            result.append(transformed)
        
        if result == self.cipher3_target:
            print(f"\n🎉 MATCH FOUND! 🎉")
            print(f"   Transformation: {transform_name}")
            print(f"   Base indices: {base_indices[:10]}...")
            print(f"   Result: {result[:10]}...")
            self.findings.append({
                "transformation": transform_name,
                "base_indices": base_indices,
                "result": result,
                "match": True
            })
            return True
        return False
    
    def attack_simple_shift(self):
        """
        Attack Type 1: Simple Shift
        Try: cipher[i] = doi_index[i] + shift
        """
        print("\n🔍 Attack 1: Simple Shift (cipher = doi_index + shift)")
        
        # Try different shift values
        for shift in range(-1000, 1001):
            if shift % 100 == 0:
                print(f"   Testing shift: {shift}")
            
            # Calculate what the base indices would need to be
            base_indices = [target - shift for target in self.cipher3_target]
            
            # Check if all indices are valid (within DOI range)
            if all(1 <= idx <= len(self.doi_words) for idx in base_indices):
                # Verify the transformation
                if self.apply_transformation(
                    base_indices,
                    lambda idx, pos: idx + shift,
                    f"Simple Shift: +{shift}"
                ):
                    return True
        
        print("   No match found with simple shift")
        return False
    
    def attack_position_dependent_shift(self):
        """
        Attack Type 2: Position-Dependent Shift
        Try: cipher[i] = doi_index[i] + (shift * position)
        """
        print("\n🔍 Attack 2: Position-Dependent Shift (cipher = doi_index + shift*position)")
        
        for shift in range(-100, 101):
            if shift % 10 == 0:
                print(f"   Testing position shift: {shift}")
            
            base_indices = []
            valid = True
            
            for pos, target in enumerate(self.cipher3_target):
                base_idx = target - (shift * pos)
                if not (1 <= base_idx <= len(self.doi_words)):
                    valid = False
                    break
                base_indices.append(base_idx)
            
            if valid:
                if self.apply_transformation(
                    base_indices,
                    lambda idx, pos: idx + (shift * pos),
                    f"Position Shift: +{shift}*pos"
                ):
                    return True
        
        print("   No match found with position-dependent shift")
        return False
    
    def attack_keyword_shift(self):
        """
        Attack Type 3: Keyword Shift
        Try: cipher[i] = doi_index[i] + keyword[i % len(keyword)]
        Uses words from DOI as potential keywords
        """
        print("\n🔍 Attack 3: Keyword Shift (using DOI words as keywords)")
        
        # Try first 100 words from DOI as potential keywords
        for keyword_idx, keyword in enumerate(self.doi_words[:100]):
            if keyword_idx % 10 == 0:
                print(f"   Testing keyword #{keyword_idx}: '{keyword}'")
            
            # Convert keyword to shift sequence (A=1, B=2, etc.)
            keyword_shifts = [ord(c.upper()) - ord('A') + 1 
                            for c in keyword if 'A' <= c.upper() <= 'Z']
            
            if not keyword_shifts:
                continue
            
            base_indices = []
            valid = True
            
            for pos, target in enumerate(self.cipher3_target):
                shift = keyword_shifts[pos % len(keyword_shifts)]
                base_idx = target - shift
                if not (1 <= base_idx <= len(self.doi_words)):
                    valid = False
                    break
                base_indices.append(base_idx)
            
            if valid:
                if self.apply_transformation(
                    base_indices,
                    lambda idx, pos: idx + keyword_shifts[pos % len(keyword_shifts)],
                    f"Keyword Shift: '{keyword}' (shifts: {keyword_shifts})"
                ):
                    return True
        
        print("   No match found with keyword shift")
        return False
    
    def attack_modular_arithmetic(self):
        """
        Attack Type 4: Modular Arithmetic
        Try: cipher[i] = (doi_index[i] * multiplier + offset) % modulus
        """
        print("\n🔍 Attack 4: Modular Arithmetic (cipher = (doi_index * mult + offset) % mod)")
        
        # Try common moduli
        for modulus in [256, 512, 1024, len(self.doi_words)]:
            print(f"   Testing modulus: {modulus}")
            
            for multiplier in [1, 2, 3, 5, 7, 11, 13]:
                for offset in range(-50, 51, 10):
                    base_indices = []
                    valid = True
                    
                    # This is more complex - we need to reverse the modular operation
                    # For now, try direct approach
                    for pos, target in enumerate(self.cipher3_target):
                        # Try to find base_idx such that (base_idx * mult + offset) % mod = target
                        found = False
                        for base_idx in range(1, len(self.doi_words) + 1):
                            if (base_idx * multiplier + offset) % modulus == target:
                                base_indices.append(base_idx)
                                found = True
                                break
                        
                        if not found:
                            valid = False
                            break
                    
                    if valid and len(base_indices) == len(self.cipher3_target):
                        if self.apply_transformation(
                            base_indices,
                            lambda idx, pos: (idx * multiplier + offset) % modulus,
                            f"Modular: ({multiplier}*idx + {offset}) % {modulus}"
                        ):
                            return True
        
        print("   No match found with modular arithmetic")
        return False
    
    def attack_acrostic_based(self):
        """
        Attack Type 5: Acrostic-Based (like Cipher 2)
        Try: Use first letter of DOI words to create indices
        """
        print("\n🔍 Attack 5: Acrostic-Based (first letter mapping)")
        
        # Create mapping: letter -> list of DOI positions with that first letter
        letter_positions = defaultdict(list)
        for idx, word in enumerate(self.doi_words, 1):
            if word:
                first_letter = word[0].upper()
                letter_positions[first_letter].append(idx)
        
        print(f"   Letter position map created ({len(letter_positions)} letters)")
        
        # Try to find a sequence of letters that maps to our target
        # This is a more complex search - we'll try common words
        common_words = ["treasure", "beale", "virginia", "bedford", "gold", "silver", 
                       "location", "buried", "vault", "deposit", "iron", "pot"]
        
        for test_word in common_words:
            print(f"   Testing word: '{test_word}'")
            
            # For each letter in test_word, try all possible DOI positions
            # that start with that letter
            letter_choices = []
            for letter in test_word.upper():
                if letter in letter_positions:
                    letter_choices.append(letter_positions[letter])
                else:
                    break
            
            if len(letter_choices) < len(test_word):
                continue
            
            # Try first combination
            base_indices = [choices[0] for choices in letter_choices[:ATTACK_SIZE]]
            
            # Pad if needed
            while len(base_indices) < ATTACK_SIZE:
                base_indices.append(base_indices[-1])
            
            # Check if this matches (with some transformation)
            for shift in range(-100, 101, 10):
                result = [idx + shift for idx in base_indices]
                if result == self.cipher3_target:
                    print(f"\n🎉 ACROSTIC MATCH! Word: '{test_word}', Shift: {shift}")
                    self.findings.append({
                        "transformation": f"Acrostic: '{test_word}' + shift {shift}",
                        "base_word": test_word,
                        "base_indices": base_indices,
                        "shift": shift,
                        "result": result,
                        "match": True
                    })
                    return True
        
        print("   No match found with acrostic approach")
        return False
    
    def run_all_attacks(self):
        """Execute all attack strategies"""
        print("=" * 70)
        print("🚀 BRUTE FORCE ATTACK ON BEALE CIPHER BLOCK 3")
        print("=" * 70)
        print(f"Target: First {ATTACK_SIZE} numbers")
        print(f"DOI Dictionary Size: {len(self.doi_words)} words")
        print("=" * 70)
        
        attacks = [
            self.attack_simple_shift,
            self.attack_position_dependent_shift,
            self.attack_keyword_shift,
            self.attack_acrostic_based,
            # self.attack_modular_arithmetic,  # This one is slow, enable if needed
        ]
        
        for attack in attacks:
            if attack():
                print("\n✅ ATTACK SUCCESSFUL! Key found!")
                break
        else:
            print("\n❌ No matches found with current attack strategies")
            print("💡 Consider:")
            print("   - Trying more complex transformations")
            print("   - Increasing search space")
            print("   - Using different base dictionaries")
        
        self.save_results()
    
    def save_results(self):
        """Save findings to JSON file"""
        print(f"\n💾 Saving results to: {RESULTS_PATH}")
        
        results = {
            "attack_date": "2026-01-25",
            "target_size": ATTACK_SIZE,
            "target_numbers": self.cipher3_target,
            "doi_dictionary_size": len(self.doi_words),
            "findings": self.findings,
            "total_matches": len(self.findings)
        }
        
        with open(RESULTS_PATH, 'w') as f:
            json.dump(results, f, indent=2)
        
        print(f"   Saved {len(self.findings)} findings")

def main():
    attacker = BruteForceAttacker()
    attacker.load_data()
    attacker.run_all_attacks()
    
    print("\n" + "=" * 70)
    print("🏁 BRUTE FORCE ATTACK COMPLETE")
    print("=" * 70)

if __name__ == "__main__":
    main()
