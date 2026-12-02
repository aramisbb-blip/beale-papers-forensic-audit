def phase_null_filter(phase8_text, step):
    print(f"[*] Applying step-{step} filter on Phase 8 text...")
    
    # Extract characters according to the skip pattern
    result = phase8_text[::step]
    
    # Critical keywords in memory
    targets = ["COLE", "BEALE", "MILLER", "GOLD", "IRON", "POT", "WEST", "EAST"]
    
    findings = [target for target in targets if target in result]
    
    print(f"--- RESULT (Step {step}) ---")
    print(f"Text: {result}")
    if findings:
        print(f"[!!!] MATCHES FOUND!: {findings}")
    return result

if __name__ == "__main__":
    # The text obtained in Phase 8
    text_f8 = "YIMBCWSIPOZUTEMQGKPYYHHWCOBWXHFSMQOORJPFJDAMBQGGHXYUPBOVSRDZFQTIYPZIPEMEKIVCSKSXBMZBMDRIOEQJPWVDVKOT"
    
    # Test steps of 2 and 3 (common in null ciphers)
    for s in [2, 3]:
        phase_null_filter(text_f8, s)
