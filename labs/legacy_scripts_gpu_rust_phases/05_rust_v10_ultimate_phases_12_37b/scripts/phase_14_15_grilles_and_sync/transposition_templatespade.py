
from pathlib import Path
import os

# Raw Decrypted Text from B1_MARKER_LAST_TWO using key "templatespade"
RAW_TEXT = "tga_tt_bntcmt_paioo_safebmoco_tippcotptmohottoothmhrbp_cttsotstgi_aroctittaifweaa_tadpogmfbtichat_chtoohwmsn_hcbatttptisite_mfiwnhdtaiahtdtmcpt_ttoaumptnohetiltaotrw_dmwitwmwpwau_aim_aouhprltcjtwttotpouttaoajwtletn_rwotwdthr_ttsbofatesatc_eaoctatoohsssfafdtsehfitienleltupduttartaanteut_pihaelgmntist_digbwabfhmo_tpttstrtstbw_btcepplloehtsgttbtitadcabpthstlcnt_sattaawanssradctaoa_eeatlltwwtoswas_teacthdawpcuwawpatgwtahhpsthab_otetfcemotttapfcfita_lttmtwoadaeeabtidtb_ttgtittftcpsslmsatortdfbdowoa_gtabtetldo_aomapiantj"

base_dir = str(Path(__file__).resolve().parents[2])
doi_path = os.path.join(base_dir, "data/dictionaries/declaration_of_independence_without_names.txt")

# Load dictionary for scoring
with open(doi_path, 'r') as f:
    valid_words = set([line.strip().lower() for line in f if len(line.strip()) >= 4])
# Add high-value keywords
valid_words.update(["gold", "silver", "beale", "iron", "treasure", "miles", "about", "found", "vault", "deposit", "north", "south", "east", "west"])

def columnar_transpose(text, width):
    if width <= 0: return text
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
    matches = []
    t = text.lower()
    # Check for dictionary words
    for w in valid_words:
        if w in t:
            score += len(w) * 10
            matches.append(w)
    
    # Check for common trigrams/bigrams to reward "English-ness"
    trigrams = ["the", "and", "ing", "her", "hat", "his", "tha", "ere", "for", "ent"]
    for tri in trigrams:
        count = t.count(tri)
        score += count * 5
        
    return score, sorted(list(set(matches)))

def main():
    print("--- 🔬 EXHAUSTIVE TRANSPOSITION ATTACK: 'templatespade' ---")
    print(f"Original Length: {len(RAW_TEXT)}")
    
    results = []
    for w in range(2, 51): # Testing widths from 2 to 50
        t_text = columnar_transpose(RAW_TEXT, w)
        score, matches = score_text(t_text)
        results.append((w, score, matches, t_text))
        
    # Sort by score
    results.sort(key=lambda x: x[1], reverse=True)
    
    print("\n🏆 TOP 5 TRANSPOSITION CANDIDATES:")
    for w, score, matches, text in results[:5]:
        print(f"\n==================================================")
        print(f"WIDTH: {w} | SCORE: {score}")
        print(f"MATCHES: {matches[:15]}...")
        print(f"TEXT SNIPPET: {text[:200]}...")

if __name__ == "__main__":
    main()
