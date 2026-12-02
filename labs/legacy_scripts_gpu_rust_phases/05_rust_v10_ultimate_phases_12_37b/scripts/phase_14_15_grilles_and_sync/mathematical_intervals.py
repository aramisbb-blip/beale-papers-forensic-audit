
from pathlib import Path
import os

# PHASE 14-E: MATHEMATICAL INTERVALS OF POLISHED TEXT
# Extracts exact positions of programmatically identified words to test the "Fixed Distance" theory.

base_dir = str(Path(__file__).resolve().parents[2])
doi_path = os.path.join(base_dir, "data/dictionaries/declaration_of_independence_without_names.txt")

TEXTS = {
    "WIDTH_13_PURE": "a_oeo_fahtoisc_ewattts_h_bwhertihtti_nfwscttlssgs_ltlttctawrowo_ectalbiti_thet__wwhwhoofrtsiataatahtsntbmbgtfcstftlrmth__e_oarohgsplrsusl_csodh_twtdhbhthrtahsrwtf_oaburehrathptcw_statoaoitewbtafoawe_prb_dttooitottironatitpotpowc_tstijdptnosn_ottaotci",
    "WIDTH_13_DIAGONAL": "achoatowmfuftctalwtrtanfabwafbbtdtcdcwdwsw_otaitwtwdstascaslctsphbtthwsbptwwptf_we_dttocnieiltutntnasls__cgdet_pp_tssn___f_t_tgaedotaspoo_bwwtjhebtt_ttwtfac_thwtbotpfmwhtlirhrtro_twh__mwiciaep_t_ietrpr_idtlfsh_sltioawfheosobtowctata_othms_snattetbastpatimehabgtwt_aotehletnttrheoasstctcfgrsrtwtgght_tonhopfdssacgh_lawnusaitho_sfghoalbtbtetrsdtttta_oatiittatosrttraosohetdhtfptlawtoaototodcottfroptwaahtfelooriigt_wwswahstposesctdrithfdhhec_saothruocsrtaa_etacstbshtdtsebstaj_bfpini_twabottcmwni_ct__i"
}

with open(doi_path, 'r') as f:
    words = set([l.strip().lower() for l in f if len(l.strip()) >= 3])
words.update(["iron", "pot", "gold", "silver", "beale", "buried", "treasure", "miles", "feet", "east", "west", "north", "south", "found", "stone", "cave", "road", "creek", "time", "that", "point", "above", "under"])

def analyze_intervals(name, text):
    print(f"\n📊 ANALYZING: {name}")
    found = []
    i = 0
    while i < len(text):
        match = None
        for length in range(8, 2, -1):
            sub = text[i : i+length].lower()
            if sub in words:
                match = sub
                break
        if match:
            found.append({"word": match.upper(), "pos": i})
            i += len(match)
        else:
            i += 1
    
    if len(found) < 2:
        print("Not enough words for interval analysis.")
        return

    deltas = []
    for k in range(len(found) - 1):
        d = found[k+1]["pos"] - found[k]["pos"]
        deltas.append(d)
        w1 = found[k]["word"]
        w2 = found[k+1]["word"]
        print(f"  {w1} -> {w2} | Distance: {d}")

    # Statistics
    if deltas:
        for f in [13, 26, 39, 52]:
            hits = sum(1 for d in deltas if d % f == 0)
            mods = [d % f for d in deltas]
            print(f"  [Grid {f}] Alignment: {hits}/{len(deltas)} (Remainders: {mods})")

if __name__ == "__main__":
    print("--- 📐 MATHEMATICAL DEEP-DIVE: WORD-TO-WORD INTERVALS ---")
    for name, text in TEXTS.items():
        analyze_intervals(name, text)
