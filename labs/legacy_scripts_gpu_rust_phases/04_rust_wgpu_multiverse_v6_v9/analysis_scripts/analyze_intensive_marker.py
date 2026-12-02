
import json

def get_marker_keys():
    markers = [1701, 1629, 2018, 2160, 1780, 1496, 1817, 1431, 1706, 2906]
    digits = []
    for m in markers:
        digits.append((m // 1000) % 10)
        digits.append((m // 100) % 10)
        digits.append((m // 10) % 10)
        digits.append(m % 10)
    
    pairs = []
    for m in markers:
        pairs.append(m // 100)
        pairs.append(m % 100)
        
    strategies = {}
    idx = 0
    # 0: Digits Seq
    strategies[idx] = {'name': 'Digits Seq', 'key': digits}; idx += 1
    # 1: Acrostic Alpha
    digit_map = [26, 15, 20, 20, 6, 6, 19, 19, 5, 14]
    strategies[idx] = {'name': 'Acrostic Alpha', 'key': [digit_map[d] for d in digits]}; idx += 1
    # 2: Bigrams Base
    strategies[idx] = {'name': 'Bigrams Base', 'key': pairs}; idx += 1
    # 3: DOI-Mapped indices (Requires DOI, skip for now in this mapping function)
    strategies[idx] = {'name': 'DOI-Mapped Bigram', 'key': []}; idx += 1
    
    # 5: Drifts
    for drift in range(-5, 6):
        if drift == 0: continue
        strategies[idx] = {'name': f'Bigram Drift {drift}', 'key': [p + drift for p in pairs]}
        idx += 1
        
    return strategies

def decipher(cipher, decl, key, mode):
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

def main():
    with open('data/beale_cipher1.txt', 'r') as f:
        cipher = [int(n) for n in f.read().replace(',', ' ').replace('.', ' ').split() if n.isdigit()]
    with open('data/declaration.txt', 'r') as f:
        decl = [word[0].lower() for word in f.read().split() if word]
    
    strategies = get_marker_keys()
    
    # Match 9 -> Bigram Drift +1
    # Match 13 -> Bigram Drift +5
    for m_id in [9, 10]:
        strat = strategies[m_id]
        for mode in [0, 1]:
            text = decipher(cipher, decl, strat['key'], mode)
            print(f"--- Strategy: {strat['name']} | Mode: {mode} ---")
            print(f"Deciphered: {text[:250]}...")
            print("-" * 20)

if __name__ == "__main__":
    main()
