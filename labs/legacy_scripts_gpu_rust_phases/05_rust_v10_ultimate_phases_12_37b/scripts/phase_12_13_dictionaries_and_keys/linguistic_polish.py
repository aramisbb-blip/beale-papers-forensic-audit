
from pathlib import Path
import os

# Texts from Width 13 (The Convergence Point)
TEXTS = {
    "WIDTH_13_PURE": "a_oeo_fahtoisc_ewattts_h_bwhertihtti_nfwscttlssgs_ltlttctawrowo_ectalbiti_thet__wwhwhoofrtsiataatahtsntbmbgtfcstftlrmth__e_oarohgsplrsusl_csodh_twtdhbhthrtahsrwtf_oaburehrathptcw_statoaoitewbtafoawe_prb_dttooitottironatitpotpowc_tstijdptnosn_ottaotci",
    "WIDTH_13_DIAGONAL": "achoatowmfuftctalwtrtanfabwafbbtdtcdcwdwsw_otaitwtwdstascaslctsphbtthwsbptwwptf_we_dttocnieiltutntnasls__cgdet_pp_tssn___f_t_tgaedotaspoo_bwwtjhebtt_ttwtfac_thwtbotpfmwhtlirhrtro_twh__mwiciaep_t_ietrpr_idtlfsh_sltioawfheosobtowctata_othms_snattetbastpatimehabgtwt_aotehletnttrheoasstctcfgrsrtwtgght_tonhopfdssacgh_lawnusaitho_sfghoalbtbtetrsdtttta_oatiittatosrttraosohetdhtfptlawtoaototodcottfroptwaahtfelooriigt_wwswahstposesctdrithfdhhec_saothruocsrtaa_etacstbshtdtsebstaj_bfpini_twabottcmwni_ct__i"
}

base_dir = str(Path(__file__).resolve().parents[2])
doi_path = os.path.join(base_dir, "data/dictionaries/declaration_of_independence_without_names.txt")

# 1. Load comprehensive dictionary
with open(doi_path, 'r') as f:
    words = set([l.strip().lower() for l in f if len(l.strip()) >= 3])

# Add common structure and Beale terms
words.update(["iron", "pot", "gold", "silver", "beale", "buried", "treasure", "miles", "feet", "east", "west", "north", "south", "about", "found", "stone", "cave", "road", "creek", "time", "that", "this", "from", "with", "have", "will", "been", "their", "them", "they", "under", "below"])

def segment_text(text):
    result = []
    i = 0
    while i < len(text):
        found = False
        # Try finding the longest word starting at i
        for length in range(8, 2, -1): # Try words from 8 down to 3 letters
            sub = text[i : i+length].lower()
            if sub in words:
                result.append(f"[{sub.upper()}]")
                i += length
                found = True
                break
        if not found:
            result.append(text[i])
            i += 1
    return "".join(result)

def main():
    print("--- ✨ LINGUISTIC POLISH (Programmatic Segmentation) ---")
    print("Instruction: Identified words are shown in [BRACKETS]. Remaining chars left as-is.\n")
    
    for name, content in TEXTS.items():
        print(f"\nVariant: {name}")
        polished = segment_text(content)
        print(f"Polished: {polished}")

if __name__ == "__main__":
    main()
