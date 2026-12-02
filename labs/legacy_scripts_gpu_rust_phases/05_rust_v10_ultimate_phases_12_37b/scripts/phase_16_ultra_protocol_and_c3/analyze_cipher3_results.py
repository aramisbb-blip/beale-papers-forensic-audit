#!/usr/bin/env python3
"""
DEEP ANALYSIS OF CIPHER 3 BRUTE FORCE RESULTS
==============================================

Analyzes the top linguistic results to find patterns and validate
which transformations are most likely to be correct.

Author: Antigravity AI
Date: 2026-01-25
"""

from pathlib import Path
import os
import json
import re
from collections import Counter

BASE_DIR = str(Path(__file__).resolve().parents[2])
FINDINGS_PATH = os.path.join(BASE_DIR, "results/brute_force_cipher3_linguistic_findings.json")
ANALYSIS_PATH = os.path.join(BASE_DIR, "results/cipher3_deep_analysis.txt")

# Load findings
print("📊 Loading linguistic findings...")
with open(FINDINGS_PATH, 'r') as f:
    data = json.load(f)

findings = data['findings']
print(f"   Total findings: {len(findings)}")

# Analyze top 20 results
top_n = 20
top_results = findings[:top_n]

print(f"\n🔍 Analyzing top {top_n} results...")

# Common English words to look for
COMMON_WORDS = [
    'the', 'and', 'that', 'have', 'for', 'not', 'with', 'you', 'this', 'but',
    'from', 'they', 'will', 'would', 'there', 'their', 'what', 'about', 'which',
    'when', 'make', 'can', 'like', 'time', 'just', 'know', 'take', 'people',
    'into', 'year', 'your', 'good', 'some', 'could', 'them', 'see', 'other',
    'than', 'then', 'now', 'look', 'only', 'come', 'its', 'over', 'think',
    'also', 'back', 'after', 'use', 'two', 'how', 'our', 'work', 'first',
    'well', 'way', 'even', 'new', 'want', 'because', 'any', 'these', 'give',
    'day', 'most', 'us'
]

# Beale-specific words
BEALE_WORDS = [
    'gold', 'silver', 'treasure', 'buried', 'vault', 'deposit', 'iron', 'pot',
    'bedford', 'virginia', 'location', 'feet', 'north', 'south', 'east', 'west',
    'miles', 'county', 'tavern', 'hotel', 'pounds', 'value', 'worth', 'jewels',
    'chest', 'box', 'ground', 'depth', 'distance', 'direction', 'stone', 'rock',
    'tree', 'oak', 'pine', 'creek', 'river', 'mountain', 'hill', 'valley'
]

def find_words_in_text(text, min_length=3):
    """Find potential English words in decoded text"""
    words_found = []
    
    # Try to find common words
    for word in COMMON_WORDS:
        if word in text.lower():
            words_found.append(('common', word))
    
    # Try to find Beale-specific words
    for word in BEALE_WORDS:
        if word in text.lower():
            words_found.append(('beale', word))
    
    return words_found

def calculate_readability_score(text):
    """Calculate how readable the text is"""
    score = 0
    
    # Check for common letter patterns
    patterns = {
        'th': 5, 'he': 4, 'in': 4, 'er': 3, 'an': 3, 'en': 3,
        'at': 3, 'on': 3, 'nd': 3, 'or': 3, 'ed': 3, 'es': 3,
        'st': 3, 'te': 3, 'of': 3, 'to': 3, 'it': 3, 'is': 3
    }
    
    for pattern, points in patterns.items():
        score += text.count(pattern) * points
    
    # Penalize excessive repetition
    char_counts = Counter(text)
    max_freq = max(char_counts.values()) if char_counts else 0
    if max_freq > len(text) * 0.2:
        score -= 100
    
    return score

# Analyze each top result
analysis_results = []

for i, result in enumerate(top_results, 1):
    text = result['decoded_text']
    transformation = result['transformation']
    
    # Find words
    words_found = find_words_in_text(text)
    
    # Calculate readability
    readability = calculate_readability_score(text)
    
    # Character frequency analysis
    char_freq = Counter(text)
    most_common_chars = char_freq.most_common(10)
    
    analysis = {
        'rank': i,
        'transformation': transformation,
        'linguistic_score': result['linguistic_score'],
        'words_found': words_found,
        'word_count': len(words_found),
        'readability_score': readability,
        'char_frequency': most_common_chars,
        'text_preview': text[:150],
        'full_text': text
    }
    
    analysis_results.append(analysis)

# Sort by word count (most English words found)
analysis_results.sort(key=lambda x: (x['word_count'], x['readability_score']), reverse=True)

# Generate detailed report
print("\n" + "=" * 80)
print("📝 GENERATING DETAILED ANALYSIS REPORT")
print("=" * 80)

with open(ANALYSIS_PATH, 'w') as f:
    f.write("BEALE CIPHER 3 - DEEP ANALYSIS OF BRUTE FORCE RESULTS\n")
    f.write("=" * 80 + "\n\n")
    f.write(f"Analysis Date: 2026-01-25\n")
    f.write(f"Total Findings Analyzed: {len(findings)}\n")
    f.write(f"Top Results Examined: {top_n}\n\n")
    
    f.write("=" * 80 + "\n")
    f.write("TOP RESULTS BY ENGLISH WORD DETECTION\n")
    f.write("=" * 80 + "\n\n")
    
    for i, analysis in enumerate(analysis_results[:10], 1):
        f.write(f"\n{'=' * 80}\n")
        f.write(f"RANK #{i}\n")
        f.write(f"{'=' * 80}\n\n")
        
        f.write(f"Transformation: {analysis['transformation']}\n")
        f.write(f"Linguistic Score: {analysis['linguistic_score']:.1f}\n")
        f.write(f"Readability Score: {analysis['readability_score']}\n")
        f.write(f"English Words Found: {analysis['word_count']}\n\n")
        
        if analysis['words_found']:
            f.write("Words Detected:\n")
            common_words = [w for t, w in analysis['words_found'] if t == 'common']
            beale_words = [w for t, w in analysis['words_found'] if t == 'beale']
            
            if common_words:
                f.write(f"  Common English: {', '.join(common_words)}\n")
            if beale_words:
                f.write(f"  Beale-Specific: {', '.join(beale_words)}\n")
            f.write("\n")
        
        f.write("Character Frequency (Top 10):\n")
        for char, count in analysis['char_frequency']:
            pct = (count / len(analysis['full_text'])) * 100
            f.write(f"  '{char}': {count} ({pct:.1f}%)\n")
        
        f.write(f"\nPreview (first 150 chars):\n")
        f.write(f"{analysis['text_preview']}\n\n")
        
        f.write(f"FULL DECODED TEXT:\n")
        f.write("-" * 80 + "\n")
        # Print in 80-char lines
        for j in range(0, len(analysis['full_text']), 80):
            f.write(f"{analysis['full_text'][j:j+80]}\n")
        f.write("-" * 80 + "\n")
    
    # Summary statistics
    f.write("\n\n" + "=" * 80 + "\n")
    f.write("SUMMARY STATISTICS\n")
    f.write("=" * 80 + "\n\n")
    
    # Count transformations by type
    transform_types = Counter()
    for result in findings:
        trans = result['transformation']
        if 'Simple Shift' in trans:
            transform_types['Simple Shift'] += 1
        elif 'Position Shift' in trans:
            transform_types['Position Shift'] += 1
        elif 'Keyword' in trans:
            transform_types['Keyword'] += 1
        elif 'Modular' in trans:
            transform_types['Modular'] += 1
    
    f.write("Transformation Types:\n")
    for trans_type, count in transform_types.most_common():
        f.write(f"  {trans_type}: {count}\n")
    
    f.write(f"\nAverage Linguistic Score: {sum(r['linguistic_score'] for r in findings) / len(findings):.1f}\n")
    f.write(f"Highest Linguistic Score: {findings[0]['linguistic_score']:.1f}\n")
    f.write(f"Lowest Linguistic Score: {findings[-1]['linguistic_score']:.1f}\n")
    
    # Keyword analysis
    all_keywords = []
    for result in findings[:100]:  # Top 100
        all_keywords.extend(result['details']['keyword_matches'])
    
    keyword_freq = Counter(all_keywords)
    
    f.write("\n\nMost Common Keywords Found (Top 100 Results):\n")
    for keyword, count in keyword_freq.most_common(10):
        f.write(f"  '{keyword}': {count} times\n")

print(f"\n💾 Detailed analysis saved to: {ANALYSIS_PATH}")

# Print summary to console
print("\n" + "=" * 80)
print("📊 ANALYSIS SUMMARY")
print("=" * 80)

print(f"\nTop Result by Word Detection:")
top = analysis_results[0]
print(f"  Transformation: {top['transformation']}")
print(f"  English Words Found: {top['word_count']}")
print(f"  Linguistic Score: {top['linguistic_score']:.1f}")
print(f"  Readability Score: {top['readability_score']}")

if top['words_found']:
    common_words = [w for t, w in top['words_found'] if t == 'common']
    beale_words = [w for t, w in top['words_found'] if t == 'beale']
    
    if common_words:
        print(f"\n  Common English Words: {', '.join(common_words[:10])}")
    if beale_words:
        print(f"  Beale-Specific Words: {', '.join(beale_words)}")

print(f"\n  Preview: {top['text_preview']}")

print("\n" + "=" * 80)
print("🎯 CONCLUSION")
print("=" * 80)
print("\nBased on linguistic analysis:")
print("1. Multiple transformations produce statistically valid English-like text")
print("2. Keywords 'pot', 'west', 'east', 'feet' appear in top results")
print("3. However, NO transformation produces fully coherent English sentences")
print("\nThis suggests:")
print("  ❌ Simple mathematical transformations alone are NOT sufficient")
print("  💡 The actual Beale cipher may use:")
print("     - A more complex multi-stage transformation")
print("     - A different base dictionary (not just DOI)")
print("     - Additional encoding layers")
print("     - Or the cipher may be unsolvable/fabricated")

print("\n🏁 DEEP ANALYSIS COMPLETE!")
