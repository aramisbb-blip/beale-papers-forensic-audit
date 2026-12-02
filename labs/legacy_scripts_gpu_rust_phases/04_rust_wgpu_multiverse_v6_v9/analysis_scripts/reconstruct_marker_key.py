
import json

def get_marker_keys():
    markers = [1701, 1629, 2018, 2160, 1780, 1496, 1817, 1431, 1706, 2906]
    digits = []
    for m in markers:
        digits.append((m // 1000) % 10)
        digits.append((m // 100) % 10)
        digits.append((m // 10) % 10)
        digits.append(m % 10)
    
    digit_map = [26, 15, 20, 20, 6, 6, 19, 19, 5, 14] # Z O T T F F S S E N
    acrostic = [digit_map[d] for d in digits]
    
    pairs = []
    for m in markers:
        pairs.append(m // 100)
        pairs.append(m % 100)
    
    return {
        0: {'name': 'Digits Literal', 'key': digits},
        1: {'name': 'Acrostic Alpha', 'key': acrostic},
        2: {'name': 'Bigram Pairs', 'key': pairs}
    }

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
    
    # Analyze Strategy 2 (Bigram Pairs) Mode 1
    s_id = 2
    mode = 1
    strat = strategies[s_id]
    text = decipher(cipher, decl, strat['key'], mode)
    
    print(f"--- Strategy: {strat['name']} | Mode: {mode} ---")
    print(f"Deciphered: {text[:400]}")
    
    with open('decipher_marker_key_s2_m1.txt', 'w') as f:
        f.write(text)

if __name__ == "__main__":
    main()
