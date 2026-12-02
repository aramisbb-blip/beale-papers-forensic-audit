import os

def hybrid_extractor(doc2_path, decl_path, residual_nums):
    # Load Document 2
    if os.path.exists(doc2_path):
        with open(doc2_path, 'r', encoding='utf-8') as f:
            doc2_text = "".join(f.read().split()).upper()
    else:
        doc2_text = ""

    # Load Declaration of Independence
    if os.path.exists(decl_path):
        with open(decl_path, 'r', encoding='utf-8') as f:
            decl_text = "".join(f.read().split()).upper()
    else:
        decl_text = ""

    final_message = []
    
    for idx in residual_nums:
        pos = idx - 1
        # Logic: Try Doc 2 first; otherwise, fall back to the Declaration
        if pos < len(doc2_text):
            final_message.append(doc2_text[pos])
        elif pos < len(decl_text):
            # This is where large numbers like 845 or 975 are resolved
            final_message.append(decl_text[pos])
        else:
            final_message.append(f"[{idx}]")

    return "".join(final_message)

# Residual of 116 numbers
residual = [16, 63, 82, 22, 46, 55, 69, 74, 112, 134, 186, 175, 119, 213, 416, 312, 343, 264, 119, 186, 218, 343, 417, 845, 951, 124, 209, 49, 617, 856, 924, 936, 72, 19, 28, 11, 35, 42, 40, 66, 85, 94, 112, 65, 82, 115, 119, 236, 244, 186, 172, 112, 85, 6, 56, 38, 44, 85, 72, 32, 47, 73, 96, 124, 217, 314, 319, 221, 644, 817, 821, 934, 922, 416, 975, 10, 22, 18, 46, 137, 181, 101, 39, 86, 103, 116, 138, 164, 212, 218, 296, 815, 380, 412, 460, 495, 675, 820]

result = hybrid_extractor("beale_cipher2_deciphered.txt", "declaration_of_independence_copy.txt", residual)
print("\n--- FINAL HYBRID MESSAGE ---")
print(result)
