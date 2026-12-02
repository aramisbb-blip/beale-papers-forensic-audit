import os

def total_phase_searcher(block, key):
    alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    
    # Extended vocabulary based on historical records and context
    categories = {
        "NAMES": ["SAMUEL", "JAMES", "WILLIAM", "MILLER", "COLE", "BEALE", "THOMAS"],
        "PLACES": ["LYNCHBURG", "RICHMOND", "STLOUIS", "BUFORD", "BEDFORD", "VIRGINIA", "MONTGOMERY"],
        "TREASURE": ["GOLD", "SILVER", "IRON", "POT", "VAULT", "CASK", "COINS", "JEWELS", "TREASURE", "DEPOSIT"],
        "MEASURES": ["FEET", "PACED", "POLES", "RODS", "MILES", "STEPS", "YARDS", "PERCHES", "INCHES"],
        "DIRECTIONS": ["NORTH", "SOUTH", "EAST", "WEST", "LEFT", "RIGHT", "UP", "DOWN"],
        "TOPOGRAPHY": ["CREEK", "MOUNTAIN", "GAP", "ROAD", "TREE", "ROCK", "RIVER", "CAVE", "SPRING", "HILL"]
    }
    
    # Flat list for search
    targets = [word for word_list in categories.values() for word in word_list]
    
    print(f"[*] Starting massive scan with {len(targets)} keywords...")
    
    phase_results = []

    for phase in range(len(key)):
        result = ""
        adjusted_key = key[phase:] + key[:phase]
        
        for i in range(len(block)):
            char = block[i]
            if char in alphabet:
                letter_val = alphabet.find(char)
                # Apply the Subtraction and Shift Method
                new_val = (letter_val - adjusted_key[i % len(adjusted_key)]) % 26
                result += alphabet[new_val]
        
        # Filter significant findings
        findings = [target for target in targets if target in result]
        
        if findings:
            print(f"\n[!!!] MATCHES IN PHASE {phase}:")
            print(f" -> Words: {', '.join(findings)}")
            print(f" -> Text: {result[:100]}...")
            phase_results.append((phase, result, findings))

    if not phase_results:
        print("\n[?] No exact matches found. Trying fragment search...")
        # Here we could search for fragments like 'LNH' or 'BEA' if phase alignment fails

if __name__ == "__main__":
    # Master block from VARIANT_3.txt
    master_block = "ASTTHITRTDBEAWRCHTTNAROOHACFBWHCTITASSTULNHEGCHPLMAEWTTHTAHOHAAADBARTTOORAAOTTWMDWGTRPSRSTSTWOAPWTSIFWBCLPWTEAE"
    
    # Giant Key (Example; use the one obtained from the Master Key)
    giant_key = [7, 18, 5, 12, 1, 9, 4, 15, 2, 10]
    
    total_phase_searcher(master_block, giant_key)
