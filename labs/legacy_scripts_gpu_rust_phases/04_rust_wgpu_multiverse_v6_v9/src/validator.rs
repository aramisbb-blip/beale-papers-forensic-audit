#![allow(dead_code)]
// Validator Module - Protocol V8.5 Fuzzy Pulse

#[allow(dead_code)]
pub struct KeywordValidator {
    numeric: Vec<&'static str>,
    units: Vec<&'static str>,
    coordinates: Vec<&'static str>,
    monuments: Vec<&'static str>,
    nouns: Vec<&'static str>,
    directions: Vec<&'static str>,
    verbs: Vec<&'static str>,
    people: Vec<&'static str>,
    times: Vec<&'static str>,
}

impl KeywordValidator {
    pub fn new() -> Self {
        Self {
            numeric: vec![
                "zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine",
                "ten", "eleven", "twelve", "thirteen", "fourteen", "fifteen", "sixteen",
                "seventeen", "eighteen", "nineteen", "twenty", "thirty", "forty", "fifty",
                "sixty", "seventy", "eighty", "ninety", "hundred", "thousand",
            ],
            units: vec![
                "feet", "inches", "inche", "yards", "yard", "miles", "mile", "rods", "paces", 
                "degrees", "chains", "poles", "links", "acres", "perch", "pounds", "weight",
            ],
            coordinates: vec![
                "latitude", "longitude", "meridian", "parallel", "bearing", "course", "variation",
                "perpendicular", "aligned", "staked", "bounded", "seconds", "minutes",
            ],
            monuments: vec![
                "oak", "hickory", "poplar", "chestnut", "cedar", "walnut", "pine", "ash", "elm",
                "maple", "beech", "whiteoak", "rock", "stone", "gap", "creek", "mountain", "ridge",
                "spring", "river", "road", "path", "trail", "buford", "cave", "excavation", "hill",
                "valley", "trees", "tree", "bluff", "branch", "run", "watercourse", "rivulet",
                "stream", "brook", "bed", "bank", "stump", "log", "fence", "clay", "sand", "mud",
                "flat", "summit", "base", "slope", "ground", "encampment", "wagon",
            ],
            directions: vec![
                "north", "south", "east", "west", "northeast", "northwest", "southeast", "southwest",
                "northern", "southern", "eastern", "western", "right", "left", "straight", "side",
                "beside", "opposite", "towards", "beyond", "under", "over", "next", "direction",
                "above", "below", "center", "middle", "corner", "turn",
            ],
            nouns: vec![
                "gold", "silver", "jewels", "jewel", "deposit", "deposited", "buried", "vault", "iron", "pot",
                "pots", "contents", "content", "treasure", "papers", "signed", "bedford", "county", 
                "virginia", "lynchburg", "richmond", "missouri", "st. louis", "stlouis", "santa fe", 
                "santafe", "territory", "party", "fortune", "wealth", "safety", "secure", "hidden", 
                "secret", "depth", "surface", "boxes", "boxe", "casks", "value", "property", "owners", 
                "owner", "letter", "document", "cipher", "key", "number", "statement", "following", 
                "point", "place", "large", "small", "very", "natural", "original", "origin", "search", 
                "find", "discovery", "mining", "expedition", "remains", "coins", "bars", "bullion", 
                "dust", "lid", "sealed", "tied", "canvas", "fine", "pure", "total", "heirs", "behalf", 
                "trust", "friend", "location", "distance", "water",
            ],
            verbs: vec![
                "marked", "buried", "placed", "moved", "carried", "contained", "consists", "filled",
                "covered", "concealed", "secured", "reached", "measured", "starting", "marking",
                "situated", "lies", "stands", "locked", "opened", "wrapped", "packed", "heaped",
                "beginning", "end", "final", "dig", "digging", "mark", "measure", "goto", "begin",
                "start", "transported", "traversed", "meandered", "follow", "stop", "pass", "see",
                "look", "notice", "appear", "dated", "date",
            ],
            people: vec![
                "beale", "samuel", "james", "cole", "william", "miller", "thomas", "morris", "agent",
                "smith", "johnson", "williams", "brown", "jones", "garcia", "miller", "davis", 
                "rodriguez", "martinez", "hernandez", "lopez", "gonzalez", "wilson", "anderson", 
                "thomas", "taylor", "moore", "jackson", "martin", "lee", "perez", "thompson", 
                "white", "harris", "sanchez", "clark", "ramirez", "lewis", "robinson", "walker", 
                "young", "allen", "king", "wright", "scott", "torres", "nguyen", "hill", "flores", 
                "green", "adams", "nelson", "baker", "hall", "rivera", "campbell", "mitchell", 
                "carter", "roberts"
            ],
            times: vec![
                "years", "year", "months", "month", "days", "day",
            ],
        }
    }

    fn check_fuzzy(&self, word: &str, list: &[&str]) -> Option<String> {
        if word.len() < 3 { return None; } // No fuzzy for very short words
        for &target in list {
            if word == target { return Some(target.to_string()); }
            
            // Wildcard match (Hamming distance 1)
            if word.len() == target.len() {
                let mut diffs = 0;
                for (c1, c2) in word.chars().zip(target.chars()) {
                    if c1 != c2 { diffs += 1; }
                    if diffs > 1 { break; }
                }
                if diffs == 1 {
                    return Some(format!("~{}", target)); // Prefix with ~ to indicate fuzzy
                }
            }
        }
        None
    }
    
    pub fn detect_patterns(&self, text: &str) -> Vec<String> {
        let words: Vec<&str> = text.split_whitespace().collect();
        let mut patterns = Vec::new();
        
        // 1. Structural Patterns (Pairs) - Simplified for fuzzy
        for i in 0..words.len().saturating_sub(1) {
            let w1 = words[i].to_lowercase().replace('.', "").replace(',', "");
            let w2 = words[i + 1].to_lowercase().replace('.', "").replace(',', "");
            
            let f1_num = self.check_fuzzy(&w1, &self.numeric);
            let f2_unit = self.check_fuzzy(&w2, &self.units);
            
            if f1_num.is_some() && f2_unit.is_some() {
                patterns.push(format!("[NUM+UNIT] {} {}", f1_num.unwrap(), f2_unit.unwrap()));
            }
        }
        
        // 2. Isolated Fuzzy Keywords
        for word in &words {
            let w = word.to_lowercase().replace('.', "").replace(',', "");
            
            if let Some(m) = self.check_fuzzy(&w, &self.nouns) { patterns.push(format!("[NOUN] {}", m)); }
            else if let Some(m) = self.check_fuzzy(&w, &self.monuments) { patterns.push(format!("[LANDMARK] {}", m)); }
            else if let Some(m) = self.check_fuzzy(&w, &self.coordinates) { patterns.push(format!("[COORD] {}", m)); }
            else if let Some(m) = self.check_fuzzy(&w, &self.directions) { patterns.push(format!("[DIR] {}", m)); }
            else if let Some(m) = self.check_fuzzy(&w, &self.people) { patterns.push(format!("[PERSON] {}", m)); }
            else if let Some(m) = self.check_fuzzy(&w, &self.verbs) { patterns.push(format!("[ACT] {}", m)); }
        }
        
        patterns.dedup();
        patterns
    }
    
    #[allow(dead_code)]
    pub fn calculate_semantic_score(&self, text: &str) -> f32 {
        let patterns = self.detect_patterns(text);
        patterns.len() as f32 * 50.0
    }
}
