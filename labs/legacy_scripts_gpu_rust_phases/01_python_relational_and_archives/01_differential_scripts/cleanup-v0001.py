def decipher_master_block(block, key):
    print("[*] Deciphering master block with the Giant Key...")
    
    alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    result = ""
    
    # Process the entire block letter by letter
    for i in range(len(block)):
        char = block[i]
        if char in alphabet:
            letter_value = alphabet.find(char)
            # Apply key subtraction (cycling through the 10-number key)
            shift = key[i % len(key)]
            new_value = (letter_value - shift) % 26
            result += alphabet[new_value]
        else:
            result += char
            
    print("\n" + "="*50)
    print("RESULTING MESSAGE (Shift-Adjusted):")
    print("="*50)
    print(result)
    return result

if __name__ == "__main__":
    # The block rescued from VARIANT_3.txt
    master_block = "ASTTHITRTDBEAWRCHTTNAROOHACFBWHCTITASSTULNHEGCHPLMAEWTTHTAHOHAAADBARTTOORAAOTTWMDWGTRPSRSTSTWOAPWTSIFWBCLPWTEAE"
    
    # Giant Key of 10 numbers
    giant_key = [7, 18, 5, 12, 1, 9, 4, 15, 2, 10]
    
    decipher_master_block(master_block, giant_key)
