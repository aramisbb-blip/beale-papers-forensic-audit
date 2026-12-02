def phase8_advanced_extractor(text):
    print("[*] Analyzing the data block after JAMES's signature...")
    
    # Segment 1: Already confirmed identity (0-15)
    # Segment 2: Action instruction (15-40) -> UPBOVSRD...
    # Segment 3: Partner data (40-end)
    
    # Search for traces of COLE and MILLER using the same null-filtering approach
    targets = {
        "COLE": r"C.*O.*L.*E",
        "MILLER": r"M.*I.*L.*L.*E.*R",
        "FEET": r"F.*E.*E.*T",
        "POT": r"P.*O.*T"
    }
    
    import re
    print("\n--- CRITICAL DATA TRACE ---")
    for name, pattern in targets.items():
        match = re.search(pattern, text)
        if match:
            print(f"[!!!] {name} detected in segment: {match.group()}")
            print(f"      Indexed location: {match.start()} to {match.end()}")

if __name__ == "__main__":
    text_f8 = "YIMBCWSIPOZUTEMQGKPYYHHWCOBWXHFSMQOORJPFJDAMBQGGHXYUPBOVSRDZFQTIYPZIPEMEKIVCSKSXBMZBMDRIOEQJPWVDVKOT"
    phase8_advanced_extractor(text_f8)
