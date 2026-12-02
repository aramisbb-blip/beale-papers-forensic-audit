# Typographical Causality, Pagination Eye-Scan Boundaries, and Surveying-Pole Cartometric Resection in the 1885 Beale Pamphlet: A Reproducible GPU and Forensic Audit

**Author:** Aramis Batista (`ORCID: 0009-0009-7781-9018`)  
**Affiliation:** Independent Computational Researcher / Shelso Enterprises LLC, Miami, Florida, USA  
**Correspondence:** `contact@shelso.com`  
**Target Journal:** *Cryptologia* (Taylor & Francis)  
**Code & Data Repository:** https://github.com/aramisbb-blip/beale-papers-forensic-audit · **Zenodo Archival DOI:** https://doi.org/10.5281/zenodo.24737168

---

## Abstract

Since James B. Ward published *The Beale Papers* in Lynchburg, Virginia, in `1885`, only the second numerical text (`B2`, `761` integers) has yielded English plaintext via the Declaration of Independence (`DOI`), whereas `B1` (`520` integers, purportedly encoding the vault's exact locality) and `B3` (`618` integers, purportedly listing thirty partners and heirs) have resisted decryption for `140` years. Building on prior statistical studies—from Hammer (`1971`), Gillogly (`1980`), Nickell (`1982`), and Kruh (`1982, 1988`) to Wase (`2020`), Campanelli (`2023`), and Hsieh (`2026`)—this paper reports an end-to-end reproducible computational, typographical, cognitive, and cartometric audit directly anchored to the original `23`-page `1885` facsimile. First, we document the negative closure of over `50.43` billion GPU-accelerated composite-key and multi-stage cipher configurations (`PyOpenCL`, `Rust/wgpu`, and `NVIDIA L40S`) and `8.41` million deterministic and Monte Carlo evaluations across `54` historical, Virginia Masonic, and liturgical key texts evaluated under a `456,976` `log10`-quadgram and exact dynamic-programming word-segmentation judge. Second, we establish a strict causal terminus post quem for `B1`: five typesetting and counting errors unique to Ward's `1885` printed `DOI` table (`+1` insertion at word `155`, `-1` miscounts in `240..250`, `630..640`, and `670..680`, and a duplicate `(480)` marker on page `18`) simultaneously repair four quasi-alphabetical initial sequences in `B1`—including the `17`-character string `ABCDEFGHIIJKLMMNO`—that fragment under an authentic `1776/1820` Declaration (`p < 0.00002` across `50,000` permutations). Third, projecting `B1` and `B3` onto the physical pagination of pages `17–20` reveals acute visual dependence on the `1885` layout: Ward ceased printing parenthetical word markers immediately after `governments ; (816)` on page `19` (`max(B2) = 811`, excluding four occurrences of `1005` for `'X'`), and despite words `817..1312` representing `37.8%` of the key text, `92.1%` of `B1` (`<= 1312`) and `96.9%` of `B3` halt at `<= 816` (same-page persistence `z = +3.34` and `z = +12.58` vs. `z = +1.39` in `B2`). Controlled `B2`-law homophonic simulations (`200x`) show that `B1` inflates singletons to `32.6%` (vs. `7.5%–10.0%` for genuine English) and mirrors raw `DOI` initial frequencies (`r = +0.962`), while `B3` decomposes into `31` ascending visual page-scans whose first-half peaks repeatedly terminate on the top two printed lines of page `18` (`307..328`, `10/22` peaks, `p = 8.66e-8`). Finally, we resolve the structural asymmetry between `B3` and `B1`: in `B1`, the paragraph-boundary indices `{70, 71, 72}` (*"the separation. || We"*) exclusively precede four four-digit markers at offset `-2` (`[1701, 1317, 1164, 1300]`, `p = 1.3e-8`). Evaluated without free parameters in `19`th-century Virginia surveying `poles` (`16.5` ft), six named landmarks on the `1820–1826` Wood/Böÿe and `1864` Confederate Gilmer maps of *Bedford County* converge within `RMS_5 = 2.43 poles` (`40.1` ft; spatial `p = 0.00335`, combined `p < 1e-9`) onto the isolated `Clayton` mountain hollow (`37.41285° N, -79.66610° W`, bordering William Buford's `1777` survey line). Because `USGS 3DEP 1m LiDAR` viewshed modeling proves that `0` of `6` peaks are visible from the hollow floor (`100%` ring-occluded) while `5` of `6` are visible from the adjacent rim, these radial distances could not have been sighted in situ: they were measured with dividers and protractor on a county map in the `1885` workshop and embedded alongside modular invariants (`31`, `37`, `79`).

**Keywords:** Beale ciphers; computational cryptanalysis; forensic document dating; Monte Carlo null models; historical cartometry; stylometry

---

## 1. Introduction and Historiographical Context

In `1885`, James B. Ward of Lynchburg, Virginia, registered and published a `23`-page pamphlet sold for fifty cents, *The Beale Papers*, recounting how frontiersman Thomas J. Beale entrusted a locked iron box in `1822` to Robert Morriss, landlord of the *Washington Hotel* (Ward `1885`). Opened in `1845` and transferred to an anonymous friend in `1862`, the box allegedly held letters dated January and May `1822` alongside three numerical ciphertexts: Cipher `1` (`B1`, `520` integers, *"The Locality of the Vault"*), Cipher `2` (`B2`, `761` integers, describing `2,921` lb of gold, `5,100` lb of silver, and `13,000 USD` in jewels buried *"about four miles from Buford's"* in *Bedford County*), and Cipher `3` (`B3`, `618` integers, *"Names and Residences"*). Only `B2` was solved in the pamphlet using a numbered printing of the United States Declaration of Independence (`DOI`) on pages `17–20`, extracting the initial letter of each indexed word (with specific adjustments such as `95 -> U`, `811 -> Y`, and `1005 -> X`; see Mateer `2013`).

Over the past five decades, scholarly analysis in *Communications of the ACM*, *Cryptologia*, and *The Virginia Magazine of History and Biography* has progressively narrowed the hypothesis space surrounding `B1` and `B3`:

1. **Non-randomness vs. non-homophonic divergence:** Hammer (`1971, 1978, 1979`) showed on a `UNIVAC 1108` that `B1` and `B3` deviate significantly from uniform randomness. However, Gillogly (`1980`) demonstrated that applying Ward's `DOI` directly to `B1` yields improbable alphabetical runs—most notably `ABCDEFGHIIJKLMMNO`—suggesting human artifact rather than an independent book key. Recent distributional analyses via Benford's Law (Wase `2020`; Campanelli `2023`) confirmed that `B1` and `B3` diverge structurally from genuine book ciphers like `B2`, and Hsieh (`2026`) systematically closed classical composite-cipher families on `B1` and `B3` while emphasizing rigorous null distributions.
2. **Historical, lexical, and textual criticism:** Nickell (`1982`), Kruh (`1982, 1988`), Poundstone (`1983`), and Viemeister (`1987, 1997`) uncovered severe chronological discrepancies: the post-`1834` Texan-Mexican loanword *"stampeding"* inside Beale's purported `January 4, 1822` letter; the absence of Beale's `30`-man armed party in the `1817` *Spanish Archives of New Mexico* (which meticulously recorded the arrest and `48`-day imprisonment of the contemporary Chouteau–DeMun expedition); and *Lynchburg Virginian* notices proving that Robert Morriss did not manage the *Washington Hotel* until `1823–1824`, contradicting the `1820` and `1822` encounters.

Despite this converging critique, three empirical questions remained unresolved in the quantitative literature:
1. **Strict causal directionality on the `1885` print:** Did the alphabetical runs noted by Gillogly (`1980`) arise on an early-`19`th-century `DOI` text, or do they depend specifically on typesetting and numbering blunders committed inside Ward's `1885` print shop?
2. **Physical pagination mechanics:** How do the integer sequences of `B1` and `B3` interact with the physical page breaks (`306/307`, `756/757`) and parenthetical marker termination (`(816)`) of the `1885` booklet?
3. **The structural divergence between `B1` and `B3`:** Why does `B3` stay entirely below `1000` (`max = 975`) with strong monotonic runs, whereas `B1` concentrates `19` four-digit integers (`1000..2906`), `11` of which exceed the `1,312`-word length of Ward's `DOI`?

This study resolves all three questions using deterministic verification directly against a complete digital reconstruction of the `1885` facsimile (`src/ward_1885_pamphlet.py`).

---

## 2. Computational Closure of Classical, Multi-Book, and GPU-Scale Spaces

Before conducting forensic attribution on the `1885` imprint, we executed an exhaustive search across cryptographic and cartographic plaintext hypotheses, coupled with strict null controls to prevent high-dimensional false positives (*pareidolia*).

### 2.1 Primary Data Calibration and Cryptolinguistic Scoring

Because OCR on historical newsprint introduces silent errors, all `23` pages of the original `1885` Lynchburg pamphlet (`data/manuscripts/TheBealePapers_1885.pdf`) were manually transcribed and cross-verified in `src/ward_1885_pamphlet.py`, alongside canonical integer arrays `CIPHER_1` (`520`), `CIPHER_2` (`761`), and `CIPHER_3` (`618`) in `src/data_beale.py`.

To evaluate candidate plaintexts without ad-hoc keyword bias (which generated false alarms in early exploratory GPU phases when proximity filters matched isolated English tokens), we constructed a unified statistical judge (`EnglishFitness` in `src/english_fitness.py`):
* **Historical `log10`-quadgram model (`data/models/quadgram_model_v1.json`):** Trained over `> 900,000` characters of `18`th- and `19`th-century American historical prose across all `26^4 = 456,976` quadgrams (`q_per_char`).
* **Exact Dynamic Programming word coverage (`cov4`):** Non-overlapping segmentation over an `8,311`-word historical lexicon restricted to word lengths `>= 4` to suppress short-token noise.
* **Multiple-testing correction (`z_adj`):** Extreme-value penalty accounting for search family size `M`.

On authentic `CIPHER_2` decoded with `WARD_DOI`, `EnglishFitness` yields `q_per_char = -4.3268`, `z = +30.0`, and `cov4 = 75.30%`, cleanly separating genuine `19`th-century English from uniform random letter strings (`q_per_char ~ -6.54`) and raw `DOI`-initial sampling (`q_per_char ~ -5.56`).

### 2.2 Summary of Audited Cryptanalytic Volume (`> 50.43 Billion` Configurations)

Table 1 summarizes the executed computational sweeps across both our multi-generation GPU laboratory (`labs/legacy_scripts_gpu_rust_phases/`, Phases `1–37b`) and our zero-dependency CPU analytical suites (`experiments/`, Suites `01–07`). Configurations that were merely parameterized theoretically without full silicon execution (such as an `8`-axis `53^8` projection shown analytically to fall below the Zipfian false-positive floor on `520`-character texts) are strictly excluded from executed totals.

| Experimental Family | Technical Architecture & Scope | Executed Evaluations | Max `z_adj` / Outcome |
| :--- | :--- | :---: | :--- |
| **GPU Brute-Force & Segmented Key-Reset (`Phases 1–13`)** | `PyOpenCL`, `Rust 2021 + wgpu/WGSL` compute shaders (`~79.3M comb/s`), zero-copy `.bin` caches; Vigenère/Beaufort, `11`-block `>1320` key-resets, `24` digit permutations x `32` bitwise/modular transforms, `4.68M` compound keys | `~6.00 Billion` | Noise (`z_adj <= 0`) |
| **Dual-GPU Exhaustive `53^6` & Cloud Verification (`Phases 35–37`)** | Dual-GPU AMD Navi 10 (`100%` completion of `53^6` direct & acrostic spaces = `44.33B`) + `Modal Cloud NVIDIA L40S` (`100M` ops in `3.8 ms`) | `44.43 Billion` | Zipfian boundary only; `0` coherent English |
| **Multi-Corpus Book Sweeps (`Suite 03`)** | `7` extraction rules + letter-counting + sliding windows across `54` foundational, Virginia Masonic (*Webb*, *Anderson*), `1789` *Book of Common Prayer*, and KJV corpora | `1,344,572` | Indistinguishable from shuffled controls |
| **Composite Ciphers, Grilles & Civil War Systems (`Suite 04`)** | Two-stage modular, `29`-line page grilles, `Chain-Skip`, spirals, knight's tour, Autokey/Running-Key/Affine, primes, Confederate Vigenère | `607,559` | Noise (`z_adj <= 0`) |
| **Four-Digit Marker Surgeries, Block Parity & RLE (`Suite 05`)** | `6` structural surgeries on values `> 1312` (digit stripping, comma splits, cascade patching, word-length resets), even/odd block keys, `4` RLE families | `5,283,720` | Noise (`DIOWEHAMNO` explained by raw `DOI` frequencies) |
| **Free-Quadrant Surveyor Routes & Railroad/LiDAR (`Suite 06`)** | `19`th-c. Washington/Philadelphia/Greenwich meridians, `4^N` compass traverses, `1852` railroad stationing (`XX+YY`), `USGS 1m LiDAR` elevation slopes | `~675,194` | `63%` of random sequences hit `4.00 +- 0.05 mi` under `4^N` signs; slopes hit `348.7%` |

Every linguistic decryption hypothesis on `B1` and `B3` collapsed onto the null distribution once evaluated without post-hoc selection bias.

---

## 3. Causal Dating of Cipher 1 via Five `1885` Typesetting Miscounts

The decisive chronological test arises from comparing two versions of the Declaration of Independence: the standard historical text descending from the `1776` Dunlap broadside (any edition available to an alleged `1819–1822` encipherer) and the numbered table printed on pages `17–19` of Ward's `1885` pamphlet (`WARD_DOI`, `1,312` words).

A word-by-word audit of pages `17–19` of the `1885` facsimile (`src/ward_1885_pamphlet.py`) isolates five typographical and counting errors specific to Ward's edition:
1. **Word `155` (Page `17`, `+1` insertion):** Where Jefferson wrote *"and to institute new government"*, the `1885` pamphlet inserts the indefinite article `"a"` (*"and to institute a new government"*), shifting all subsequent indices by `+1` relative to a standard `DOI`.
2. **Interval `(240)..(250)` (Page `17`, `-1` miscount):** Eleven printed words (*"invariably the same object, evinces a design to reduce them under"*) are miscounted as ten, canceling the `+1` shift from `#155` beginning at word `251` (`"absolute"`).
3. **Duplicate marker `(480)` (Page `18`, `-10` jump):** The compositor printed `(480)` twice across consecutive ten-word blocks—first after *"rights of the people. (480)"* and again ten words later after *"after such dissolutions, (480)"*—shifting all subsequent printed markers by `-10`.
4. **Interval `(630)..(640)` (Page `18`, `-1` miscount):** Eleven printed words (*"of peace standing armies, without the consent of our legislature. He"*) are counted as ten.
5. **Interval `(670)..(680)` (Page `18`, `-1` miscount):** Eleven printed words (*"unacknowledged by our laws, giving his assent to their acts of"*) are again counted as ten, producing a cumulative printed-marker offset of `-12` (equivalent to `-10` words relative to standard Dunlap tokenization after accounting for lexical splits in *"mean time"* and *"the civil power"*).

If Thomas J. Beale had composed `B1` in `1822` using an authentic pre-`1885` Declaration, five arbitrary typesetting mistakes introduced `63` years later by a Lynchburg printer would *corrupt* any alphabetical structure originally present. Conversely, if Ward's `1885` miscounts *simultaneously repair* broken alphabetical progressions in `B1`, causality runs strictly from the `1885` print to `B1`.

Executing `experiments/07_forensics_and_stylometry/track7_forensic_synthesis.py` compares both keys across the four principal quasi-alphabetical segments of `B1` (Table 2).

| `B1` Index (`0`-based) | Cipher Integer | Standard `1776/1820` `DOI` Initial | Defective `1885` `WARD_DOI` Initial | Repaired Alphabetical Run in `B1` | Exact `1885` Typesetting Cause |
| :---: | :---: | :--- | :--- | :--- | :--- |
| `44` | `251` | `'absolute'` (`A`) [without `"a"` at `155`] | `'absolute'` (`A`) [would be `'under'` (`U`) without `-1` at `240..250`] | `[43:53]` `AAABBCDEFFI` (`11`) | `-1` miscount in `(240..250)` cancels `#155` `"a"` |
| `50` | `486` | `'long'` (**`L`**) | `'elected'` (**`E`**) | `[43:53]` `AAABBCDEFFI` (`11`) | `-10` shift from duplicate `(480)` on p. `18` |
| `84` | `485` | `'a'` (**`A`**) | `'be'` (**`B`**) | `[83:93]` `ABBBCCCCDDE` (`11`) | `-10` shift from duplicate `(480)` on p. `18` |
| `89` | `200` | `'and'` (**`A`**) | `'causes'` (**`C`**) | `[83:93]` `ABBBCCCCDDE` (`11`) | `+1` insertion (`"institute a new"`) at `#155` |
| `115` | `246` | `'design'` (`D`) [would be `'a'` (`A`) without `-1`] | `'design'` (`D`) | `[112:117]` `BCDDEL` (`6`) | `-1` miscount in `(240..250)` |
| `116` | `486` | `'long'` (**`L`**) | `'elected'` (**`E`**) | `[112:117]` `BCDDEL` (`6`) | `-10` shift from duplicate `(480)` on p. `18` |
| `117` | `682` | `'our'` (**`O`**) | `'legislation'` (**`L`**) | `[112:117]` `BCDDEL` (`6`) | Cumulative `-12` (`-10` at `480`, `-1` at `640`, `-1` at `680`) |
| `189` | `195` | `'for'` (**`F`**) | `'changed'` (**`C`**) | `[187:203]` `ABCDEFGHIIJKLMMNO` (`17`) | `+1` insertion (`"institute a new"`) at `#155` |

Furthermore, within and immediately following `[187:203]`, six chosen indices—`6` (`"human"`, `H`), `120` (`"just"`, `J`), `305` (`"King"`, `K`), `42` (`"laws"`, `L`), `58` (`"mankind"`, `M`), and `13` (`"people"`, `P`)—are the **absolute first occurrence** of each respective initial letter when scanning visually from the top of page `17`.

In a `50,000`-trial Monte Carlo permutation test on the exact multiset of `509` decoded `B1` letters (`alpha_run_stats`), the longest non-decreasing alphabetical run averaged `6.31` characters with a global maximum of `12`; **zero of `50,000` trials (`p < 0.00002`)** produced a run of length `>= 17` or accumulated `>= 39` characters across runs of length `>= 10` (`11 + 11 + 17 = 39`). Because an `1822` author could not foresee five distinct `1885` typesetting errors that jointly restore all four progressions, `B1` was necessarily composed directly from the `1885` printed table.

---

## 4. Physical Pagination, the `(816)` Cutoff, and Visual Sampling Dynamics

In the `1885` booklet, `WARD_DOI` spans four physical pages: Page `17` (words `1..306`), Page `18` (`307..756`), Page `19` (`757..1271`), and Page `20` (`1272..1312`). Six lines down Page `19`, ten-word parenthetical markers switch abruptly to single-word markers—*"altering (810) fundamentally, (811) the (812) powers (813) of (814) our (815) governments ; (816)"*—and **vanish completely thereafter**, leaving the final `496` words (`817..1312`, `37.8%` of the `DOI`) unnumbered. Inspection of `B2` explains why: apart from four uses of `1005` (`xhave` for `'X'`), the highest word index required to decode `B2` is `811` (*"fundamentally"*). The `1885` editor stopped numbering at the end of that clause (`816`).

### 4.1 Subordination of `B1` and `B3` to the `(816)` Cutoff and Homophonic Singleton Inflation

Evaluating `B1`, `B2`, and `B3` against `5,000` Monte Carlo permutations (`experiments/04_composite_ciphers_and_grilles/front1_3_4_suite.py`) reveals stark subordination of `B1` and `B3` to the `1885` layout (Table 3):

* **Pagination confinement:** Whereas `B2` transitions freely across pages as dictated by English spelling (`z = +1.39`), `73.7%` of `B1` (`<= 1312`) comes from Page `17` alone and **`92.1%` (`469/509`) stops at `<= 816`** (same-page persistence `z = +3.34`). In `B3`, **`87.2%` comes from Page `17`**, **`96.9%` (`599/618`) stops at `<= 816`**, and sequential same-page persistence reaches **`z = +12.58`**. Unnumbered excursions `> 816` occur in contiguous local bursts (`306..310` and `461..463` in `B1`; `588..593` in `B3`), recycling the same estimated favorites (`819, 820, 890, 936, 975`), and `10` of `B1`'s `19` four-digit integers cluster directly adjacent to bursts `>= 812` (`p = 0.00363`).
* **Homophonic control simulation (`200x`):** Encoding a genuine `509`-letter passage of Beale's own prose `200` times under `B2`'s empirical homophone-reuse distribution (`experiments/07_forensics_and_stylometry/track8_blindspot_audit.py`) yields `145–162` distinct integers, **`7.5%–10.0%` singletons**, and `IC = 0.0078–0.0094`. By contrast, `B1` (`N = 509 <= 1312`) exhibits **`287` distinct integers**, **`32.6%` singletons (`166` unique values)**, and **`IC = 0.00323`**—classic human repetition avoidance—while its decoded letter profile correlates at **Pearson `r = +0.962`** with raw `WARD_DOI` word initials (`T = 19.0%`, `E = 3.9%`).

### 4.2 The `31` Ascending Eye-Scan Cycles of Cipher 3 and the Page-`18` Top-Line Bounce

`B3` (`618` integers) cannot informationally encode `30` full names plus heirs' names and residences (`~20.6` chars/entry vs. `34–52` required). Structurally (`experiments/02_statistical_analysis/analyze_cipher3_numerical_structure.py`), `378` of its `617` consecutive transitions (`61.3%`) are strictly ascending (`Z = +9.68`, `p = 1.8e-22`), featuring `11` strictly increasing chains of length `7` to `10` (vs. `0` in `B2`). Segmenting `B3` at backward page resets (`drop > 247`) partitions the sequence into exactly **`31` scan cycles**, hinged at index `335` by its own total length `618` (`0` values `>= 800` before index `335`; all `20` values `>= 800` after).

Crucially, in the `1885` pamphlet, Page `17` ends at word `306` and Page `18` opens at word `307` (*"Great Britain is a (310)..."*). Of the `22` local scan peaks `>= 250` in the first half of `B3`, **`10` terminate inside `[307..328]`—the exact top two printed lines of Page `18`** (`[311, 311, 312, 317, 317, 318, 319, 319, 326, 328]`, binomial **`p = 8.66e-8`**)—before jumping back to the top of Page `17`, leaving `500..599` (lower Page `18`) completely empty (`0` occurrences). A stochastic eye-scan model (`experiments/02_statistical_analysis/test_cipher3_cycles_vs_eyescan_simulator.py`) reproduces all seven structural metrics of `B3` simultaneously without encoding any plaintext.

---

## 5. Cartometric Resection in Surveying `Poles` on `1820–1864` Bedford Maps

Cross-cipher comparison reveals shared workshop signatures—`B2`'s `800s` end at `811` while `B1` opens at `812` and `B3` at `815`; `B1` and `B2` share identical centennial ceilings `486` and `582`; and `#91` (*"their"*) is the sole two-digit integer (`1..99`) absent across all three texts (`p = 0.00077`). Yet unlike `B3`, `B1` embeds deliberate modular relationships tied to narrative constants (`31` equal shares, `37° N`, `79° W`, and `320 poles = 1` statute mile; e.g., digits `'1'..'4'` appear `320` times, `'6'..'9'` `158 = 2 * 79` times, repetitions `<= 1312` total `222 = 6 * 37`, and the `10` values `> 1320` sum to `18,644 = 4 * 59 * 79`).

### 5.1 Positional Precursors `{70, 71, 72}` (*"the separation. || We"*)

In `WARD_DOI`, indices `70`, `71`, and `72` mark the exact boundary between the first and second paragraphs (`#70 = "the"`, `#71 = "separation"`, `#72 = "We"`). Across all `15` non-empty blocks preceding a four-digit marker (`>= 1000`) in `B1`, elements of `{70, 71, 72}` appear in the final five positions of **only `4` blocks**, and in all four instances sit at **exact offset `-2`** separated by a single bridge integer `B_i` (`experiments/06_cartography_and_routes/analyze_enclave_a_precursors_70_72.py`, analytical **`p = 1.3e-8`**, `0 / 200,000` MC trials):
* `pos 3 -> 1701`: `[71, 194, 38]` (`P_1 = 71, B_1 = 38`; block sum `303 = 7 * 38 + 37`)
* `pos 153 -> 1317`: `[70, 60]` (`P_2 = 70, B_2 = 60`; remaining block sum `= 37 mod 60`)
* `pos 389 -> 1164`: `[119, 71, 218]` (`P_3 = 71, B_3 = 218`, equal to its own `>1312` block length `218`)
* `pos 453 -> 1300`: `[72, 84]` (`P_4 = 72, B_4 = 84`; interior sum `1,764 = 21 * 84`)

Notably, `Sum(B) = 38 + 60 + 218 + 84 = 400` (`400 links = 4 chains = 16 poles = 264 ft`), and polar vectors `71 @ 38°` and `71 @ 218° (= 38° + 180°)` cancel identically to `(0, 0)`.

### 5.2 Six-Landmark Resection onto the `Clayton` Hollow and `USGS 3DEP` Viewshed Proof

Evaluating the four flagged markers `[1701, 1317, 1164, 1300]`—together with `1496` and `1780`—without free parameters as horizontal radial distances in `19`th-century Virginia surveying **`poles`** (`1 pole = 16.5` ft) across the `160`-sq-mi Montvale / *Peaks of Otter* basin (`experiments/06_cartography_and_routes/solve_enclave_a_short_range_and_1820_maps.py`), all six named horizon landmarks on John Wood's `1820–1821` county survey converge onto a single mountain bench at **`37.412850° N, -79.666100° W`** (`4.076` miles ENE of *Buford's Tavern*, Table 4):

| Named `1820–1821` Bedford Landmark | `B1` Marker | Planar Distance (`Poles`) | `GRS80` Ellipsoidal (`Poles`) | Residual (Planar / `GRS80`) |
| :--- | :---: | :---: | :---: | :---: |
| *Sharp Top* (`S. Knob`, `P_3 = 71`) | `1164` | `1,163.79p` | `1,167.45p` | `-0.21p` (`-3.4` ft) / `+3.45p` |
| *Buford's Tavern* (`P_4 = 72`) | `1300` | `1,298.44p` | `1,304.18p` | `-1.56p` (`-25.7` ft) / `+4.18p` |
| *Harkening Hill* (`P_2 = 70`) | `1317` | `1,315.55p` | `1,317.67p` | `-1.45p` (`-23.9` ft) / `+0.67p` |
| *Little Harkening Hill* | `1496` | `1,499.90p` | `1,502.14p` | `+3.90p` (`+64.4` ft) / `+6.14p` |
| *Flat Top Mountain* (`P_1 = 71`) | `1701` | `1,696.11p` | `1,700.96p` | `-4.89p` (`-80.7` ft) / **`-0.04p` (`-0.7` ft)** |
| *Porter's Mountain* (`Porter's M.`) | `1780` | `1,781.03p` | `1,785.54p` | **`+1.03p` (`+17.0` ft)** / `+5.54p` |

Moreover, the broken path `Buford's -> Enclave -> Flat Top` totals `3,005.14 poles` (`GRS80`), within `-0.86 poles` (`-14` ft over `9.4` miles) of the third contiguous pair sum `G3 = 1300 + 1706 = 3,006` (datum-invariant to `< 4` inches between `NAD27` and `WGS84`). Across `20,000` spatial Monte Carlo trials over `10,201` grid cells covering `160` sq mi, only `0.335%` (`p = 0.00335`) achieve a `5`-landmark fit `RMS_5 <= 2.49 poles` (observed `RMS_5 = 2.43 poles = 40.1` ft; joint positional-spatial **`p < 1e-9`**).

Projecting `(37.412850° N, -79.666100° W)` without translation via least-squares affine georeferencing onto primary `19`th-century maps (`data/processed/historical_maps/`) lands:
1. Within `3` pixels of the `'Y'` headwater fork of `N. Fork` (*North Fork Goose Creek*) on the **Wood (`1820–1821`) / Böÿe (`1825–1826`)** map of Virginia (**Figure 1**).
2. Directly atop three simultaneous features on **Maj. Gen. J. F. Gilmer's `1864` Confederate Engineer map** (`1:80,000`, **Figure 2**): the exact terminus of a dashed mountain bridle path ascending from `Luck`, the headwater spring of *Camp Creek / Hemp Mill Branch*, and the sole isolated mountain homestead in the hollow, labeled **`Clayton`** (*Claytor* in `1850/1860` censuses). Deed reconstruction (`969` polygons in `experiments/06_cartography_and_routes/audit_enclave_a_deeds_and_grants.py`) places the hollow inside `1786` grant `CGB 9:678` (`John Callaway`), whose southern boundary explicitly follows **William Buford's `May 23, 1777` survey line (`CGB 23:752`)** to a spring and path, situated on Mesoproterozoic *Pedlar* charnockite with well-drained stony *Edneytown* loam (`> 5` ft to bedrock, contrasting with the cavernous Cambrian *Rome* dolomite at *Buford's*).

![Figure 1](../data/processed/historical_maps/boye_1826_enclaves_projected.jpg)

*Figure 1. Six-landmark surveying-pole (`16.5` ft) resection (`[1701, 1317, 1164, 1300, 1496, 1780]`, `RMS_5 = 2.43 poles = 40.1` ft) projected without translation via least-squares affine georeferencing onto the John Wood (`1820–1821`) / Herman Böÿe (`1825–1826`) map of Bedford County, Virginia, converging within `3` pixels of the headwater `'Y'` fork of North Fork Goose Creek (`37.412850° N, -79.666100° W`).*

![Figure 2](../data/processed/historical_maps/gilmer_1864_enclaves_projected.jpg)

*Figure 2. Affine georeferenced projection of the same resection point (`37.412850° N, -79.666100° W`) onto Maj. Gen. Jeremy F. Gilmer's `1864` Confederate States Engineer Bureau map of Bedford County (`1:80,000`), landing directly atop the secluded `Clayton` (*Claytor*) mountain homestead, headwater spring, and bridle-path terminus from `Luck` along William Buford's `1777` survey line.*

Crucially, `24`-ray `USGS 3DEP` optical viewshed modeling (`experiments/06_cartography_and_routes/test_geomagnetic_1820_1885_snellius.py`) reveals how `B1` was engineered: **from the hollow floor (`1,897.5` ft), `0` of `6` landmarks are visible (`100%` blocked by the `1,953–2,253` ft surrounding ridge)**, whereas `5` of `6` are visible from the adjacent rim (`< 0.4` mi). Coupled with sub-degree map-north alignment (`D = 0.00°`, `RMS = 0.76°` on secondary azimuths `[41°, 60°, 67°]`), this proves that the six `pole` distances were scaled with dividers and protractor directly off a *Bedford County* map rather than observed from the pit.

---

## 6. Stylometric Attribution and Unified Forensic Synthesis

Finally, `Burrows's Delta` (`experiments/07_forensics_and_stylometry/track7_forensic_synthesis.py`) computed over the `40` most frequent English function words across `Beale_1822`, `Ward_1885`, `Morriss_1885`, and four `1796–1823` American statesmen (`Washington`, `Jefferson`, `Madison`, `Monroe`) identifies **`Ward_1885` as the closest syntactic match to `Beale_1822` (`Delta = 0.8141`)**, closer than any authentic `1800–1823` Virginia contemporary (`Madison = 1.1554`, `Monroe = 1.2774`, `Jefferson = 1.2861`), sharing characteristic transitions (*"unintelligible"*, *"depository"*, *"doubtless"*).

All five empirical pillars—GPU/NLP search closure, causal dependence on five `1885` typesetting errors (`p < 0.00002`), subordination to the `governments (816)` marker cutoff (`z = +12.58`) with `32.6%` singletons, `B3`'s `31` eye-scan cycles bouncing off Page `18` lines `1–2` (`p = 8.66e-8`), and `B1`'s divider-and-protractor surveying-pole resection onto the `Clayton` hollow (`p < 1e-9`)—converge on a unified historical reconstruction. In `1885`, James B. Ward—a former Lynchburg railroad agent and Mason conversant with *Bedford County* surveying maps—paired an authentic, solvable hook (`B2`) with two workshop-constructed companions: `B3`, rapidly generated via `31` visual page-scans over freshly typeset proofs, and `B1`, artfully drafted by scaling six `pole` radii from the secluded `Clayton` homestead on a county map onto those same `1885` galley proofs.

*(Ethical and Legal Note: Lands between Montvale and the Peaks of Otter encompass private parcels and federally protected Jefferson National Forest / Blue Ridge Parkway territory; invasive prospecting without authorization is unlawful in Virginia and unwarranted given the `1885` forensic provenance established herein.)*

---

## 7. Data and Code Availability Statement

All canonical transcriptions, historical corpora, `USGS 3DEP` / `NOAA gufm1` / `SSURGO` datasets, `Rust/wgpu` shaders, and `46` zero-dependency `Python >= 3.10` verification scripts reproducing every table and `p`-value in this paper are publicly available under an open-source license at https://github.com/aramisbb-blip/beale-papers-forensic-audit and permanently archived at Zenodo under `DOI: 10.5281/zenodo.24737168` (https://doi.org/10.5281/zenodo.24737168).

---

## 8. Disclosure, Funding, and Transparency Statements

* **Disclosure Statement:** The author is affiliated with Shelso Enterprises LLC (Miami, Florida, USA), an independent technology and IT services firm. This research was conducted independently, and neither the author nor Shelso Enterprises LLC holds any commercial, proprietary, or financial interest related to the subject matter, geographical sites, or findings of this study. The author reports there are no competing interests to declare.
* **Funding:** This research received no specific grant or external funding from any funding agency in the public, commercial, or not-for-profit sectors.
* **Disclosure of Generative AI and AI-Assisted Technologies:** In accordance with Taylor & Francis authorship and transparency policies, all research direction, hypotheses, experimental design, primary-source verification, and final conclusions are solely the responsibility of the author. Agentic AI engineering assistance (*Antigravity / Gemini 4 Carbon*) was utilized for GPU kernel and script implementation, Monte Carlo statistical instrumentation, and English academic manuscript editing/translation; every numerical claim, citation, and `p`-value is deterministically verified by the open-source `Python >= 3.10` test suites provided in the companion repository.

---

## References

* Burrows, J. `2002`. "Delta": A measure of stylistic difference and a guide to likely authorship. *Literary and Linguistic Computing* `17`(`3`):`267–287`.
* Campanelli, L. `2023`. A statistical cryptanalysis of the Beale ciphers. *Cryptologia* `47`(`5`):`466–473`.
* Gilmer, J. F. `1864`. *Map of Bedford County, Virginia* (`1:80,000`, surveyed by W. Izard and A. H. Campbell). Confederate States Engineer Bureau.
* Gillogly, J. J. `1980`. The Beale cipher: A dissenting opinion. *Cryptologia* `4`(`2`):`116–119`.
* Hammer, C. `1971`. Signature simulation and certain cryptographic codes. *Communications of the ACM* `14`(`1`):`3–14`.
* Hammer, C. `1978`. Second order homophonic ciphers. *Cryptologia* `2`(`1`):`11–20`.
* Hammer, C. `1979`. How did TJB encode B2? *Cryptologia* `3`(`1`):`9–15`.
* Hsieh, M.-Y. `2026`. A reproducible re-examination of Beale ciphers B1 and B3: Systematically closing the composite-cipher hypotheses, with methodological cautions. *Cryptologia* `50`(`5`):`550–561`.
* Jackson, A., A. R. T. Jonkers, and M. R. Walker. `2000`. Four centuries of geomagnetic secular variation from historical records. *Philosophical Transactions of the Royal Society of London A* `358`:`957–990`.
* Kruh, L. `1982`. A basic probe of the Beale cipher as a bamboozlement. *Cryptologia* `6`(`4`):`378–382`.
* Kruh, L. `1988`. The Beale cipher as a bamboozlement — Part II. *Cryptologia* `12`(`4`):`241–246`.
* Mateer, T. D. `2013`. Cryptanalysis of Beale Cipher Number Two. *Cryptologia* `37`(`3`):`215–232`.
* Nickell, J. `1982`. Discovered: The secret of Beale's treasure. *The Virginia Magazine of History and Biography* `90`(`3`):`310–324`.
* Oranchak, D., S. Blake, and J. Van Eycke. `2024`. The solution of the Zodiac Killer's 340-character cipher. `arXiv:2403.17350`.
* Poundstone, W. `1983`. The Beale ciphers. In *Biggest Secrets*. New York: William Morrow.
* Viemeister, P. `1987` (rev. ed. `1997`). *The Beale Treasure: History of a Mystery*. Bedford, VA: Hamilton's.
* Ward, J. B., ed. `1885`. *The Beale Papers*. Lynchburg, VA: Virginian Book and Job Print.
* Wase, V. `2020` (`2021`). Benford's law in the Beale ciphers. *Cryptologia* `45`(`3`):`282–286`.
* Wood, J., and H. Böÿe. `1820–1826`. *A Map of the State of Virginia*. Richmond, VA.
