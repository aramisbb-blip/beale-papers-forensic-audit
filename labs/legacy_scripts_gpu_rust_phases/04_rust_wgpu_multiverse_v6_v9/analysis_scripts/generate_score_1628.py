
import json

CUSTOM_KEY_LIST = [-81, -82, -83, -87, -88, -89, -91, -93, -97, -99, -100, -73, -64, -51, -27, -2, -1, 4, 13, 17, 19, 22, 31, 33, 46, 49, 56, 61, 69, 71, 72, 75, 88, 92, 95]

def generate_userbrute_decipher(packed, name):
    try:
        with open('data/beale_cipher1.txt', 'r') as f:
            text_vals = f.read().replace(',', ' ').replace('.', ' ')
            cipher_vals = [int(n) for n in text_vals.split() if n.isdigit()]
        
        with open('data/declaration.txt', 'r') as f:
            content = f.read().lower().split()
            declaration = [word[0] for word in content if word]
    except Exception as e:
        print(f"Error: {e}")
        return

    mode = packed >> 24
    k1 = CUSTOM_KEY_LIST[(packed >> 18) & 0x3F]
    k2 = CUSTOM_KEY_LIST[(packed >> 12) & 0x3F]
    k3 = CUSTOM_KEY_LIST[(packed >> 6) & 0x3F]
    k4 = CUSTOM_KEY_LIST[packed & 0x3F]
    key = [k1, k2, k3, k4]
    
    print(f"Decoded Key: {key}, Mode: {mode}")

    deciphered = []
    k_idx = 0
    for val in cipher_vals:
        if mode == 1 and val > 1320:
            deciphered.append(f"({val})")
            k_idx = 0
            continue
            
        shifted = val + key[k_idx % 4]
        if 0 <= shifted < len(declaration):
            deciphered.append(declaration[shifted])
        else:
            deciphered.append('?')
        k_idx += 1

    text = "".join(deciphered)
    
    output_path = f'decipher_{name}.txt'
    with open(output_path, 'w') as f:
        f.write(f"--- USERBRUTE DECIPHERED C1 (PACKED: {packed}, KEY: {key}) ---\n\n")
        f.write(text)
        f.write("\n\n--- SEGMENT ANALYSIS ---\n\n")
        for i in range(0, len(text), 60):
            f.write(text[i:i+60] + "\n")

    print(f"Text saved to: {output_path}")
    print(f"PREVIEW: {text[:200]}")

if __name__ == "__main__":
    # ID 25556700
    generate_userbrute_decipher(25556700, "score_1628")
