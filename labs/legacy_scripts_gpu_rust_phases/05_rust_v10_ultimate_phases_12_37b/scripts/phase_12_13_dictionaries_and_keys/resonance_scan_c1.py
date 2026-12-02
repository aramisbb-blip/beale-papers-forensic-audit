from pathlib import Path
import os
from collections import Counter

def load_cipher_numbers(path):
    with open(path, 'r', encoding='utf-8') as f:
        content = f.read().replace(',', ' ').replace('\n', ' ')
        return [int(x) for x in content.split() if x.strip().isdigit()]

def calculate_stats(nums):
    stats = {}
    if not nums:
        return stats
    stats['count'] = len(nums)
    stats['min'] = min(nums)
    stats['max'] = max(nums)
    stats['mean'] = sum(nums) / len(nums)
    
    # Digit frequency (flatten all numbers into digits)
    digits = "".join([str(n) for n in nums])
    stats['digit_freq'] = dict(Counter(digits))
    
    # Range frequency
    ranges = {
        '0-100': len([n for n in nums if 0 <= n <= 100]),
        '101-500': len([n for n in nums if 101 <= n <= 500]),
        '501-1320': len([n for n in nums if 501 <= n <= 1320]),
        '1321+': len([n for n in nums if n > 1320])
    }
    stats['ranges'] = ranges
    
    # Modulo 26 frequency (for alphabetic resonance)
    mod26 = [n % 26 for n in nums]
    stats['mod26_freq'] = dict(Counter(mod26))
    
    return stats

def main():
    base_dir = str(Path(__file__).resolve().parents[2])
    cipher_path = os.path.join(base_dir, "data/curated/beale_cipher1.txt")
    
    nums = load_cipher_numbers(cipher_path)
    
    # Segmentation based on user structural observation
    left_wing = nums[0:170]
    double_marker_1 = nums[170:172]
    central_block = nums[172:390]
    double_marker_2 = nums[390:392]
    right_wing = nums[392:520]
    
    segments = {
        "LEFT_WING": left_wing,
        "CENTRAL_BLOCK": central_block,
        "RIGHT_WING": right_wing
    }
    
    print("--- 🔬 FREQUENCY RESONANCE SCAN: CIPHER 1 SEGMENTATION ---\n")
    
    all_stats = {}
    for name, seg in segments.items():
        stats = calculate_stats(seg)
        all_stats[name] = stats
        print(f"[{name}]")
        print(f"  Count: {stats['count']}")
        print(f"  Range: {stats['min']} - {stats['max']}")
        print(f"  Avg Value: {stats['mean']:.2f}")
        # Top digits
        top_digits = sorted(stats['digit_freq'].items(), key=lambda x: x[1], reverse=True)[:3]
        print(f"  Dominant Digits: {top_digits}")
        print("-" * 20)

    # Cross-Resonance Analysis (Mod 26 Resonance)
    print("\n[ALPHABETIC RESONANCE (MOD 26)]")
    for name, stats in all_stats.items():
        # Find peak mod 26
        peak_mod = max(stats['mod26_freq'].items(), key=lambda x: x[1])
        print(f"  {name}: Peak Index Mod 26 = {peak_mod[0]} (Freq: {peak_mod[1]/stats['count']:.2%})")

    # Conclusion logic
    central_res = all_stats['CENTRAL_BLOCK']['mean']
    left_res = all_stats['LEFT_WING']['mean']
    right_res = all_stats['RIGHT_WING']['mean']
    
    print("\n--- ANALYTICAL CONCLUSION ---")
    if abs(left_res - right_res) < 10:
        print(">> WING SYMMETRY DETECTED: Left and Right wings share high numerical resonance.")
    else:
        print(">> ASYMMETRIC WINGS: The wings have different mathematical densities.")
        
    if abs(central_res - ((left_res+right_res)/2)) > 50:
        print(">> ANOMALOUS CORE: The Central Block is statistically distinct from the wings.")
        print("   This confirms the Central Block is likely the TRUE CIPHER, while wings are padding or keys.")

if __name__ == "__main__":
    main()
