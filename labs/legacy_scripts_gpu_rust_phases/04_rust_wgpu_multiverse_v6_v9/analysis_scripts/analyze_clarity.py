
import json
import re

CUSTOM_KEY_LIST = [-81, -82, -83, -87, -88, -89, -91, -93, -97, -99, -100, -73, -64, -51, -27, -2, -1, 4, 13, 17, 19, 22, 31, 33, 46, 49, 56, 61, 69, 71, 72, 75, 88, 92, 95]

def get_keys(packed):
    mode = packed >> 24
    k1 = CUSTOM_KEY_LIST[(packed >> 18) & 0x3F]
    k2 = CUSTOM_KEY_LIST[(packed >> 12) & 0x3F]
    k3 = CUSTOM_KEY_LIST[(packed >> 6) & 0x3F]
    k4 = CUSTOM_KEY_LIST[packed & 0x3F]
    return [k1, k2, k3, k4], mode

def decipher_all(cipher_vals, declaration, key, mode):
    deciphered = []
    k_idx = 0
    positions = []
    for i, val in enumerate(cipher_vals):
        if mode == 1 and val > 1320:
            deciphered.append(f'({val})')
            k_idx = 0
            continue
        shifted = val + key[k_idx % 4]
        if 0 <= shifted < len(declaration):
            deciphered.append(declaration[shifted])
            positions.append(i)
        else:
            deciphered.append('?')
            positions.append(i)
        k_idx += 1
    return "".join(deciphered)

def analyze_words(text, dictionary):
    found = []
    # Simple word search (minimum 3 letters)
    for word in dictionary:
        if len(word) < 3: continue
        for match in re.finditer(re.escape(word), text.lower()):
            found.append({
                'word': word,
                'start': match.start(),
                'end': match.end()
            })
    return sorted(found, key=lambda x: x['start'])

# Load resources
with open('data/beale_cipher1.txt', 'r') as f:
    cipher_vals = [int(n) for n in f.read().replace(',', ' ').replace('.', ' ').split() if n.isdigit()]
with open('data/declaration.txt', 'r') as f:
    declaration = [word[0].lower() for word in f.read().split() if word]

# Keys to test
keys_to_test = [
    {'id': 25556700, 'name': 'Key_Alpha'},
    {'id': 24765838, 'name': 'Key_Beta'}
]

# Common Beale words + Navigation
beale_dict = ["east", "west", "north", "south", "path", "rock", "feet", "rods", "ten", "fifty", "eight", "start", "station", "omaha", "creek", "branch", "pit", "trail", "bridge", "mile", "nine", "thousand", "gold", "silver", "buried", "treasure", "point", "degrees", "left", "right", "from", "near", "hill"]

results = {}
for k_info in keys_to_test:
    key, mode = get_keys(k_info['id'])
    text = decipher_all(cipher_vals, declaration, key, mode)
    words = analyze_words(text, beale_dict)
    results[k_info['name']] = {
        'key': key,
        'words': words,
        'text': text
    }

# Print Summary for Analysis
for name, data in results.items():
    print(f"\n--- {name} (Key: {data['key']}) ---")
    current_text = data['text']
    for w in data['words']:
        # Context window
        start_ctx = max(0, w['start'] - 10)
        end_ctx = min(len(current_text), w['end'] + 10)
        print(f"Pos: {w['start']:04d} | Word: {w['word']:8} | Context: ...{current_text[start_ctx:end_ctx]}...")
