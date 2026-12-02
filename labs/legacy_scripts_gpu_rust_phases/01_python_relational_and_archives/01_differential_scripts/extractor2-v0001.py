import os

def extract_from_doc2(doc2_path, residual_nums):
    if not os.path.exists(doc2_path):
        print(f"Error: Cannot find file {doc2_path}")
        return

    # Read the deciphered text of Document 2
    with open(doc2_path, 'r', encoding='utf-8') as f:
        # Strip spaces and newlines to get a pure letter string
        doc2_text = "".join(f.read().split()).upper()

    final_message = []
    
    print(f"[*] Document 2 length: {len(doc2_text)} characters.")
    
    for idx in residual_nums:
        # Residual indices (e.g., 845, 951) now make sense
        # because Doc 2 is much longer (approx. 3000-4000 characters)
        pos = idx - 1
        if 0 <= pos < len(doc2_text):
            final_message.append(doc2_text[pos])
        else:
            final_message.append(f"[{idx}]")

    return "".join(final_message)

# Residual of 116 numbers
residual = [16, 63, 82, 22, 46, 55, 69, 74, 112, 134, 186, 175, 119, 213, 416, 312, 343, 264, 119, 186, 218, 343, 417, 845, 951, 124, 209, 49, 617, 856, 924, 936, 72, 19, 28, 11, 35, 42, 40, 66, 85, 94, 112, 65, 82, 115, 119, 236, 244, 186, 172, 112, 85, 6, 56, 38, 44, 85, 72, 32, 47, 73, 96, 124, 217, 314, 319, 221, 644, 817, 821, 934, 922, 416, 975, 10, 22, 18, 46, 137, 181, 101, 39, 86, 103, 116, 138, 164, 212, 218, 296, 815, 380, 412, 460, 495, 675, 820]

# Execution (make sure the filename is correct)
result = extract_from_doc2("beale_cipher2_deciphered.txt", residual)
print("\n--- MESSAGE EXTRACTED FROM DOCUMENT 2 ---")
print(result)
