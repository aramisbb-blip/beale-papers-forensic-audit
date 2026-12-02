
import json
import re

def final_polish():
    # 1. Expand the ad-hoc list with discovered words from results
    expanded_list = ["gold", "silver", "treasure", "jewels", "deposit", "buried", "vault", "iron", "pot", "pots", "contents", "papers", "signed", "bedford", "county", "virginia", "lynchburg", "richmond", "missouri", "territory", "party", "fortune", "wealth", "safety", "secure", "hidden", "secret", "depth", "surface", "boxes", "casks", "value", "property", "owners", "letter", "document", "cipher", "key", "number", "statement", "point", "place", "large", "small", "very", "natural", "original", "origin", "search", "find", "discovery", "mining", "expedition", "remains", "coins", "bars", "bullion", "dust", "lid", "sealed", "tied", "canvas", "fine", "pure", "total", "heirs", "behalf", "trust", "friend", "location", "distance", "water", "marked", "placed", "moved", "carried", "contained", "consists", "filled", "covered", "concealed", "secured", "reached", "measured", "starting", "marking", "situated", "lies", "stands", "locked", "opened", "wrapped", "packed", "heaped", "beginning", "end", "final", "dig", "digging", "mark", "measure", "goto", "begin", "start", "transported", "traversed", "meandered", "follow", "stop", "pass", "see", "look", "notice", "appear", "dated", "date", "north", "south", "east", "west", "northeast", "northwest", "southeast", "southwest", "northern", "southern", "eastern", "western", "right", "left", "straight", "side", "beside", "opposite", "towards", "beyond", "under", "over", "next", "direction", "above", "below", "center", "middle", "corner", "turn", "oak", "hickory", "poplar", "chestnut", "cedar", "walnut", "pine", "ash", "elm", "maple", "beech", "whiteoak", "rock", "stone", "gap", "creek", "mountain", "ridge", "spring", "river", "road", "path", "trail", "buford", "cave", "excavation", "hill", "valley", "trees", "tree", "bluff", "branch", "run", "watercourse", "rivulet", "stream", "brook", "bed", "bank", "stump", "log", "fence", "clay", "sand", "mud", "flat", "summit", "base", "slope", "ground", "encampment", "wagon", "feet", "inches", "yards", "miles", "rods", "paces", "degrees", "chains", "poles", "links", "acres", "perch", "pounds", "weight", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "zero", "warter", "across", "along", "near", "where", "from", "they", "with", "this", "that", "there", "these", "those", "about", "above", "below", "within", "around", "behind", "staked", "aligned", "bounded", "seconds", "minutes", "bearing", "course", "meridian", "parallel", "through", "across", "between", "beyond", "before", "after", "since", "until"]
    
    # 2. Add words found in the top text results
    with open('data/results.json', 'r') as f:
        data = json.load(f)
    
    for r in data:
        if r['score'] > 1200:
            words = re.findall(r'[a-z]{4,}', r['text'].lower())
            for w in words:
                if w not in expanded_list:
                    expanded_list.append(w)
                    
    # 3. Best Key Candidate (Mode 1, Indices 33, 34, 4, 16)
    key = [92, 95, -88, -1]
    mode = 1
    
    # 4. Decrypt
    try:
        with open('data/beale_cipher1.txt', 'r') as f:
            cipher_vals = [int(n.strip()) for n in f.read().replace(',', ' ').split()]
        with open('data/declaration.txt', 'r') as f:
            content = f.read().lower().split()
            declaration = [word[0] for word in content if word]
    except: return

    text = ""
    k_idx = 0
    for val in cipher_vals:
        if mode == 1 and val > 1320:
            text += " "
            k_idx = 0
            continue
        
        shifted = val + key[k_idx % 4]
        if 0 <= shifted < len(declaration):
            text += declaration[shifted]
        else:
            text += "?"
        k_idx += 1

    # 5. Result
    print(f"\nPOLISH COMPLETE. BEST KEY: {key} (Mode {mode})")
    print(f"EXPANDED SEARCH LIST TO {len(expanded_list)} WORDS.")
    
    # Print sample with word separation logic
    # Logic: If 3 or more chars match a keyword, or frequent trigrams, add space
    output = ""
    i = 0
    while i < len(text):
        match_found = False
        for kw in sorted(expanded_list, key=len, reverse=True):
            if text[i:i+len(kw)] == kw:
                output += kw + " "
                i += len(kw)
                match_found = True
                break
        if not match_found:
            output += text[i]
            i += 1
            
    print("\nPROBABLE SEGMENTATION:")
    print(output[:1000])

if __name__ == "__main__":
    final_polish()
