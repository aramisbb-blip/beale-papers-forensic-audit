
import json

def generate_sniper_decipher():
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

    # Key from best search result (PackedID: 24765838)
    # Mode 1, Offsets (30, 30, 22, 14) -> [107, 110, -81, -2]
    key = [107, 110, -81, -2]
    mode = 1 # With markers
    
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
    
    output_path = 'sniper_decipher_c1.txt'
    with open(output_path, 'w') as f:
        f.write(f"--- SNIPER FOCUS DECIPHERED C1 (KEY: {key}) ---\n\n")
        f.write(text)
        f.write("\n\n--- SEGMENT ANALYSIS ---\n\n")
        for i in range(0, len(text), 60):
            f.write(text[i:i+60] + "\n")

    print(f"Sniper text saved to: {output_path}")
    print(f"PREVIEW: {text[:200]}")

if __name__ == "__main__":
    generate_sniper_decipher()
