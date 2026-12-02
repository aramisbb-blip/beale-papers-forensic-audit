
import json
import re

def analyze_heirs():
    with open('data/results.json', 'r') as f:
        data = json.load(f)
    
    # Common 19th-century surnames & people from validator
    names = [
        "smith", "johnson", "williams", "brown", "jones", "garcia", "miller", "davis", 
        "rodriguez", "martinez", "hernandez", "lopez", "gonzalez", "wilson", "anderson", 
        "thomas", "taylor", "moore", "jackson", "martin", "lee", "perez", "thompson", 
        "white", "harris", "sanchez", "clark", "ramirez", "lewis", "robinson", "walker", 
        "young", "allen", "king", "wright", "scott", "torres", "nguyen", "hill", "flores", 
        "green", "adams", "nelson", "baker", "hall", "rivera", "campbell", "mitchell", 
        "carter", "roberts", "beale", "samuel", "james", "cole", "william", "morris"
    ]
    
    results = []
    for entry in data:
        text = entry['text'].lower()
        found = [n for n in names if n in text]
        if found:
            entry['detected_names'] = sorted(list(set(found)))
            entry['name_count'] = len(entry['detected_names'])
            results.append(entry)
            
    # Sort by name count primarily
    results.sort(key=lambda x: (x['name_count'], x['score']), reverse=True)
    
    print(f"Top candidates for CIPHER 3 (Heirs List):")
    for r in results[:20]:
        # Highlight names in text
        highlighted = r['text']
        for n in r['detected_names']:
            highlighted = re.sub(f"({n})", r"\033[1;32m\1\033[0m", highlighted, flags=re.IGNORECASE)
            
        print(f"SCORE: {r['score']} | NAMES: {r['name_count']} | LIST: {', '.join(r['detected_names'])}")
        print(f"TEXT: {highlighted[:300]}...")
        print("-" * 60)

if __name__ == "__main__":
    analyze_heirs()
