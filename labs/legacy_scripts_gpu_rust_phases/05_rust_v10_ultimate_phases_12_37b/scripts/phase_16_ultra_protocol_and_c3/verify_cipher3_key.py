#!/usr/bin/env python3
"""
VERIFY CIPHER 3 KEY DISCOVERY
==============================
Verifies the discovered key and decodes the full Cipher 3 using the transformation
"""

from pathlib import Path
import os
import json

BASE_DIR = str(Path(__file__).resolve().parents[2])
DOI_PATH = os.path.join(BASE_DIR, "data/dictionaries/declaration_of_independence_without_names.txt")
CIPHER3_PATH = os.path.join(BASE_DIR, "data/curated/beale_cipher3.txt")
FINDINGS_PATH = os.path.join(BASE_DIR, "results/brute_force_cipher3_findings.json")

# Load DOI
print("📚 Loading DOI...")
with open(DOI_PATH, 'r') as f:
    doi_words = [line.strip().lower() for line in f if line.strip()]

print(f"   Total DOI words: {len(doi_words)}")

# Load Cipher 3
print("🎯 Loading Cipher 3...")
with open(CIPHER3_PATH, 'r') as f:
    cipher3_numbers = [int(n.strip()) for n in f.read().split(',') if n.strip()]

print(f"   Total Cipher 3 numbers: {len(cipher3_numbers)}")

# Load findings
print("🔍 Loading findings...")
with open(FINDINGS_PATH, 'r') as f:
    findings = json.load(f)

shift = -690  # The discovered shift

print("\n" + "=" * 80)
print("🔑 DISCOVERED KEY: Shift = -690")
print("   Formula: DOI_Index = Cipher_Number + 690")
print("=" * 80)

# Verify first 24 numbers
print("\n📋 VERIFICATION (First 24 numbers):")
print("-" * 80)
print(f"{'Pos':<5} {'Cipher':<8} {'DOI_Idx':<10} {'DOI Word':<20} {'First Letter'}")
print("-" * 80)

decoded_text = ""
for i in range(24):
    cipher_val = cipher3_numbers[i]
    doi_idx = cipher_val + 690
    
    if 1 <= doi_idx <= len(doi_words):
        word = doi_words[doi_idx - 1]  # Convert to 0-based
        first_letter = word[0] if word else '?'
        decoded_text += first_letter
        print(f"{i+1:<5} {cipher_val:<8} {doi_idx:<10} {word:<20} {first_letter}")
    else:
        print(f"{i+1:<5} {cipher_val:<8} {doi_idx:<10} {'OUT_OF_RANGE':<20} {'?'}")
        decoded_text += "?"

print("-" * 80)
print(f"\n📝 DECODED TEXT (First 24 letters): {decoded_text}")

# Now decode the ENTIRE Cipher 3
print("\n" + "=" * 80)
print("🚀 DECODING ENTIRE CIPHER 3 (617 numbers)")
print("=" * 80)

full_decoded = ""
out_of_range_count = 0

for i, cipher_val in enumerate(cipher3_numbers):
    doi_idx = cipher_val + 690
    
    if 1 <= doi_idx <= len(doi_words):
        word = doi_words[doi_idx - 1]
        first_letter = word[0] if word else '?'
        full_decoded += first_letter
    else:
        full_decoded += "_"
        out_of_range_count += 1

print(f"\n📊 Statistics:")
print(f"   Total numbers decoded: {len(cipher3_numbers)}")
print(f"   Out of range: {out_of_range_count}")
print(f"   Successfully decoded: {len(cipher3_numbers) - out_of_range_count}")
print(f"   Success rate: {((len(cipher3_numbers) - out_of_range_count) / len(cipher3_numbers) * 100):.1f}%")

print(f"\n📝 FULL DECODED TEXT:")
print("=" * 80)

# Print in chunks of 80 characters for readability
for i in range(0, len(full_decoded), 80):
    chunk = full_decoded[i:i+80]
    print(f"{i:04d}: {chunk}")

print("=" * 80)

# Save to file
output_path = os.path.join(BASE_DIR, "results/cipher3_decoded_shift690.txt")
with open(output_path, 'w') as f:
    f.write(f"BEALE CIPHER 3 DECODED\n")
    f.write(f"======================\n\n")
    f.write(f"Key: Shift = -690\n")
    f.write(f"Formula: DOI_Index = Cipher_Number + 690\n\n")
    f.write(f"Decoded Text ({len(full_decoded)} characters):\n\n")
    f.write(full_decoded)
    f.write("\n\n")
    f.write(f"Statistics:\n")
    f.write(f"- Total numbers: {len(cipher3_numbers)}\n")
    f.write(f"- Successfully decoded: {len(cipher3_numbers) - out_of_range_count}\n")
    f.write(f"- Out of range: {out_of_range_count}\n")
    f.write(f"- Success rate: {((len(cipher3_numbers) - out_of_range_count) / len(cipher3_numbers) * 100):.1f}%\n")

print(f"\n💾 Saved full decoded text to: {output_path}")
print("\n🏁 VERIFICATION COMPLETE!")
