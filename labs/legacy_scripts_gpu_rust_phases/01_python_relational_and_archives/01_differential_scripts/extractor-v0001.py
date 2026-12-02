import os

def final_extractor(dirty_text, residual_nums):
    # The residual uses indices that appear to be 1-based (human-style)
    clean_message = []
    
    for idx in residual_nums:
        # Adjust because Python is 0-indexed
        pos = idx - 1
        if 0 <= pos < len(dirty_text):
            clean_message.append(dirty_text[pos])
        else:
            clean_message.append(f"[{idx}]") # In case the index is out of range

    return "".join(clean_message)

# Data from the latest run
base_text = "ODT?WWFE?AWTTFSRMOUHPWEOGOOTTPAOA?EIDHPTTOHTBRTOTIOTOABEMTTAWPITLSTOFASTTIEICPSOTTHMLTIWFTOIBWLLCATNDOSOMOPLTMFSTAESITHPTOTFOHTAAARTHWROEOTTDTTOPSWWGTIPAHGWFNSHATOEWOIWFC??FPPCATTOCOPMTHTWNSCHTTMTAMPOASWTWSOEMMWSTHDBSTWAGTORTFAATOBASENEIOOAUTTPOOAJITODGITTIBAUOHEDRPTELOFOMOATALHOOIPWRHTRTTOWWAMSAEEPOTOEEOABTOUDOARTHETRHGHABOOISTHCTOTTTWRSACIDSFLOIETTECWFWHTBTOBWTATDCOOSCWESTAMAOOTBWHPBOH??TOPAHUWTCTCISCWGCWATRTFAVWHOTUFTHBUHIBISLSOASFAFTH?IOGAECNTFAA?QDSFTTTPMPCCDBAUOTOAUOTCMRAITRTFDPMSMWNO?EAPPTSLTHTSARFSCOOTODOR"
residual = [16, 63, 82, 22, 46, 55, 69, 74, 112, 134, 186, 175, 119, 213, 416, 312, 343, 264, 119, 186, 218, 343, 417, 845, 951, 124, 209, 49, 617, 856, 924, 936, 72, 19, 28, 11, 35, 42, 40, 66, 85, 94, 112, 65, 82, 115, 119, 236, 244, 186, 172, 112, 85, 6, 56, 38, 44, 85, 72, 32, 47, 73, 96, 124, 217, 314, 319, 221, 644, 817, 821, 934, 922, 416, 975, 10, 22, 18, 46, 137, 181, 101, 39, 86, 103, 116, 138, 164, 212, 218, 296, 815, 380, 412, 460, 495, 675, 820]

result = final_extractor(base_text, residual)
print("--- FINAL EXTRACTED MESSAGE ---")
print(result)
