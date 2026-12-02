
import json

def get_lexicon_keys():
    base_words = [
        "THOMASBEALE", "SAMUELMORRIS", "ROBERTMORRIS", "BEDFORD", "VIRGINIA", "LYNCHBURG", 
        "JEFFERSON", "WASHINGTON", "MISSOURI", "STLOUIS", "SANTAFE", "TREASURE", 
        "GOLD", "SILVER", "JEWELS", "DECLARATION", "INDEPENDENCE", "LIBERTY", "OMAHA", 
        "STATION", "PATH", "ROCK", "HILL", "CREEK", "BRANCH", "PIT"
    ]
    long_keys = []
    descriptors = []
    
    for word in base_words:
        bytes_val = word.encode('ascii')
        
        # 1. ASCII
        descriptors.append({'start': len(long_keys), 'len': len(bytes_val), 'name': f'{word}_ASCII'})
        for b in bytes_val: long_keys.append(b)
        
        # 2. Alph Pos
        descriptors.append({'start': len(long_keys), 'len': len(bytes_val), 'name': f'{word}_POS'})
        for b in bytes_val: long_keys.append(b - 64)
        
        # 3. Neg Alph Pos
        descriptors.append({'start': len(long_keys), 'len': len(bytes_val), 'name': f'{word}_NEG'})
        for b in bytes_val: long_keys.append(-(b - 64))
        
        # 4. lowercase
        low = word.lower().encode('ascii')
        descriptors.append({'start': len(long_keys), 'len': len(low), 'name': f'{word}_LOW'})
        for b in low: long_keys.append(b)
        
    return long_keys, descriptors

def decipher_lexicon(cipher, decl, key, mode):
    res = []
    k_idx = 0
    for v in cipher:
        if mode == 1 and v > 1320:
            res.append(' ')
            k_idx = 0
            continue
        off = key[k_idx % len(key)]
        s = v + off
        if 0 <= s < len(decl): res.append(decl[s])
        else: res.append('?')
        k_idx += 1
    return "".join(res)

def analyze_lexicon():
    with open('data/beale_cipher1.txt', 'r') as f:
        cipher = [int(n) for n in f.read().replace(',', ' ').replace('.', ' ').split() if n.isdigit()]
    with open('data/declaration.txt', 'r') as f:
        decl = [word[0].lower() for word in f.read().split() if word]
    
    with open('data/results.json', 'r') as f:
        results = json.load(f)
    
    long_keys, descriptors = get_lexicon_keys()
    
    lex_results = [r for r in results if '[Lexicon]' in r['text']]
    lex_results = sorted(lex_results, key=lambda x: x['score'], reverse=True)
    
    print(f"--- LEXICON TOP RESULTS ({len(lex_results)} total) ---")
    for r in lex_results[:15]:
        mode_id = (r['transformation_id'] >> 24) & 0xFF
        desc_id = r['transformation_id'] & 0xFFFF
        
        desc = descriptors[desc_id]
        key = long_keys[desc['start'] : desc['start'] + desc['len']]
        
        deciphered = decipher_lexicon(cipher, decl, key, mode_id)
        
        print(f"Score: {r['score']} | Key: {desc['name']} | Mode: {mode_id}")
        print(f"Preview: {deciphered[:150]}")
        print("-" * 20)

if __name__ == "__main__":
    analyze_lexicon()
