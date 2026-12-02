
import json
import re

def analyze_results():
    with open('data/results.json', 'r') as f:
        data = json.load(f)
    
    keywords = ["gold", "silver", "treasure", "jewels", "deposit", "buried", "vault", "iron", "pot", "pots", "contents", "papers", "signed", "bedford", "county", "virginia", "lynchburg", "richmond", "missouri", "territory", "party", "fortune", "wealth", "safety", "secure", "hidden", "secret", "depth", "surface", "boxes", "casks", "value", "property", "owners", "letter", "document", "cipher", "key", "number", "statement", "point", "place", "large", "small", "very", "natural", "original", "origin", "search", "find", "discovery", "mining", "expedition", "remains", "coins", "bars", "bullion", "dust", "lid", "sealed", "tied", "canvas", "fine", "pure", "total", "heirs", "behalf", "trust", "friend", "location", "distance", "water", "marked", "placed", "moved", "carried", "contained", "consists", "filled", "covered", "concealed", "secured", "reached", "measured", "starting", "marking", "situated", "lies", "stands", "locked", "opened", "wrapped", "packed", "heaped", "beginning", "end", "final", "dig", "digging", "mark", "measure", "goto", "begin", "start", "transported", "traversed", "meandered", "follow", "stop", "pass", "see", "look", "notice", "appear", "dated", "date", "north", "south", "east", "west", "northeast", "northwest", "southeast", "southwest", "northern", "southern", "eastern", "western", "right", "left", "straight", "side", "beside", "opposite", "towards", "beyond", "under", "over", "next", "direction", "above", "below", "center", "middle", "corner", "turn", "oak", "hickory", "poplar", "chestnut", "cedar", "walnut", "pine", "ash", "elm", "maple", "beech", "whiteoak", "rock", "stone", "gap", "creek", "mountain", "ridge", "spring", "river", "road", "path", "trail", "buford", "cave", "excavation", "hill", "valley", "trees", "tree", "bluff", "branch", "run", "watercourse", "rivulet", "stream", "brook", "bed", "bank", "stump", "log", "fence", "clay", "sand", "mud", "flat", "summit", "base", "slope", "ground", "encampment", "wagon", "feet", "inches", "yards", "miles", "rods", "paces", "degrees", "chains", "poles", "links", "acres", "perch", "pounds", "weight", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "zero", "warter"]
    
    results = []
    for entry in data:
        text = entry['text'].lower()
        found = []
        for kw in keywords:
            if kw in text:
                found.append(kw)
        
        if found:
            entry['user_keywords'] = sorted(list(set(found)))
            entry['keyword_count'] = len(entry['user_keywords'])
            results.append(entry)
            
    results.sort(key=lambda x: (x['keyword_count'], x['score']), reverse=True)
    
    print(f"Total entries analyzed: {len(data)}")
    print(f"Candidates with keywords: {len(results)}")
    print("=" * 80)
    
    for r in results[:15]:
        text = r['text']
        # Highlight keywords
        highlighted = text
        for kw in r['user_keywords']:
            highlighted = re.sub(f"({kw})", r"\033[1;32m\1\033[0m", highlighted, flags=re.IGNORECASE)
            
        print(f"SCORE: {r['score']} | KEYWORDS: {r['keyword_count']} | LIST: {', '.join(r['user_keywords'])}")
        print(f"TEXT: {highlighted[:400]}...")
        print("-" * 80)

if __name__ == "__main__":
    analyze_results()
