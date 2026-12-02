
import json
import re

def analyze_results():
    with open('data/results.json', 'r') as f:
        data = json.load(f)
    
    # User's specific words
    user_words = ["water", "warter", "pot", "west", "ten", "left", "two", "one", "end", "gold", "log", "date", "total", "sand", "stop", "see", "bed", "tree", "hill", "goto", "gap", "dust", "lid", "east", "flat", "branch", "path", "pass", "mud", "past", "stone"]
    
    results = []
    for entry in data:
        text = entry['text'].lower()
        found = [kw for kw in user_words if kw in text]
        if found:
            entry['user_keywords'] = sorted(list(set(found)))
            entry['keyword_count'] = len(entry['user_keywords'])
            results.append(entry)
            
    # Sort by keyword count primarily
    results.sort(key=lambda x: (x['keyword_count'], x['score']), reverse=True)
    
    print(f"Top candidates based on USER'S list:")
    for r in results[:15]:
        print(f"SCORE: {r['score']} | KEYWORDS: {r['keyword_count']} | LIST: {', '.join(r['user_keywords'])}")
        print(f"TEXT: {r['text'][:250]}...")
        print("-" * 60)

if __name__ == "__main__":
    analyze_results()
