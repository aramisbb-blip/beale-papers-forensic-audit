def extract_exact_measurement(text_f8):
    # Search for number words near the word FEET (found at pos 30-100)
    english_numbers = ["ONE", "TWO", "THREE", "FOUR", "FIVE", "SIX", "SEVEN", "EIGHT", "NINE", "TEN"]
    
    # Extract the block just before FEET
    # FEET was detected starting around index 30
    pre_feet_block = text_f8[:80] # Analyze the first part
    
    print("[*] Analyzing block preceding the measurement...")
    
    for num in english_numbers:
        # Search for the number using the skipped-letter (null) system
        pattern = ".*".join(list(num))
        import re
        if re.search(pattern, pre_feet_block):
            print(f"[!!!] POSSIBLE DEPTH DETECTED: {num} FEET")
            
    # Also search for the word DEEP
    if re.search("D.*E.*E.*P", text_f8):
        print("[!] Confirmed: The text mentions depth (DEEP).")

if __name__ == "__main__":
    text_f8 = "YIMBCWSIPOZUTEMQGKPYYHHWCOBWXHFSMQOORJPFJDAMBQGGHXYUPBOVSRDZFQTIYPZIPEMEKIVCSKSXBMZBMDRIOEQJPWVDVKOT"
    extract_exact_measurement(text_f8)
