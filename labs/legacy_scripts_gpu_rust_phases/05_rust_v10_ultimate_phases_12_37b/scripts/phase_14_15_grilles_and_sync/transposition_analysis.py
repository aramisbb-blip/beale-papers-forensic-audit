
from pathlib import Path
import os

# Results from Direction 3/B1 tops
TARGET_TEXTS = [
    {
        "name": "B1_MARKER_MIDDLE_TWO_pastlongitude",
        "text": "tnwett_tdawmt_ttdoh_eterbmnah_t_t_ortptwtwatontbalhrsa_tttsnaidgi_crhcttcwfufwfss_tnwfaasfblhdtaswde"
    },
    {
        "name": "B1_MARKER_MIDDLE_TWO_raisingvariation",
        "text": "oetetw_awterretttaa_ttbeasgth_t_t_ortojarmaiwsostfthof_ttfsitstsa_cdtsearcwhamtli_forbrdtnptttstg_tehs_optna_owsttrtft_tsaobapfrpddtwbohotgguie_arduuwctsptcgtottbelecltlritetptpphiss_tttctowhwht_tesitapprocdtstoatt_atpttltaf_wtspuwa_safwocsteo_aa_whchttbctscmtsloo_thtlsuahbtnwawhatwthhphwraotirmtotl_wpopwtawolb_mtttwtotiaotootttptatttnbatanttaottwfehabanlttt_wootreaa_soganhraia_aealattsooettfa_npwioodttasurdtapamaahlobbttno_ntfmawamcwwtcattbgwt_teamaactctcdwoctwttdsatboscfocttlttoiholhgattcstr_sspcttatt_w_tsofsilb"
    }
]

base_dir = str(Path(__file__).resolve().parents[2])
semantic_path = os.path.join(base_dir, "data/dictionaries/semantic_keywords.txt")

with open(semantic_path, 'r') as f:
    valid_words = set([line.strip().lower() for line in f if len(line.strip()) > 3])

def columnar_transpose(text, width):
    if width <= 0: return text
    # Simple columnar: read by columns
    rows = []
    for i in range(0, len(text), width):
        rows.append(text[i:i+width])
    
    # Pad last row
    if rows and len(rows[-1]) < width:
        rows[-1] = rows[-1].ljust(width, '_')
        
    transposed = ""
    for col in range(width):
        for row in rows:
            if col < len(row):
                transposed += row[col]
    return transposed

def score_text(text):
    score = 0
    found = []
    t = text.lower()
    for w in valid_words:
        if w in t:
            score += len(w) * 10
            found.append(w)
    return score, found

def analyze():
    print("--- 🔄 TRANSPOSITION ANALYSIS OF TOP B1 HITS ---")
    for item in TARGET_TEXTS:
        print(f"\nTarget: {item['name']}")
        best_width = 0
        best_score = 0
        best_text = ""
        best_words = []
        
        for w in range(2, 21):
            t_text = columnar_transpose(item['text'], w)
            s, words = score_text(t_text)
            if s > best_score:
                best_score = s
                best_width = w
                best_text = t_text
                best_words = words
        
        if best_width > 0:
            print(f"  Best width: {best_width} | Score: {best_score}")
            print(f"  Words found: {best_words}")
            print(f"  Snippet: {best_text[:150]}...")
        else:
            print("  No significant improvement found with simple transposition.")

if __name__ == "__main__":
    analyze()
