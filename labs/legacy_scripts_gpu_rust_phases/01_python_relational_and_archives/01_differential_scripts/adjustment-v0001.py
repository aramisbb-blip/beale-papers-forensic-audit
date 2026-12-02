def apply_subtraction_method(cipher_word, giant_key):
    print(f"[*] Applying the Subtraction Method to '{cipher_word}'...")
    
    alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    result = ""
    
    for i in range(len(cipher_word)):
        char = cipher_word[i]
        letter_value = alphabet.find(char)
        # Apply the shift (Subtraction)
        shift = giant_key[i % len(giant_key)]
        new_value = (letter_value - shift) % 26
        result += alphabet[new_value]
    
    print(f"[!] Result after shift: {result}")
    return result

if __name__ == "__main__":
    # Assuming the Giant Key is a 10-number sequence
    # Example based on Doc 1 frequencies: [10, 5, 8, ...]
    example_key = [7, 18, 5, 12, 1, 9, 4, 15, 2, 10]
    
    # Test with the anchor word found
    apply_subtraction_method("TWO", example_key)
