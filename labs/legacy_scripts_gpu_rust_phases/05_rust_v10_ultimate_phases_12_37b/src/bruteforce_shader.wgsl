// ============================================================================
// BEALE V10 ULTIMATE - BRUTE FORCE SHADER (Phase 37b)
// GPU Kernel for exhaustive key search with ±500 range per position
// ============================================================================

struct Config {
    cipher_len: u32,
    dict_word_count: u32,
    total_combinations: u32,
    threshold: f32,
}

struct ResultHit {
    score: f32,
    witness_count: u32,
    key_0: i32,
    key_1: i32,
    key_2: i32,
    key_3: i32,
}

@group(0) @binding(0) var<uniform> config: Config;
@group(0) @binding(1) var<storage, read> cipher: array<u32>;
@group(0) @binding(2) var<storage, read> dict_blob: array<u32>;
@group(0) @binding(3) var<storage, read> dict_offsets: array<u32>;
@group(1) @binding(0) var<storage, read_write> results: array<ResultHit>;

// Hardcoded base cipher values (first 4 of central block: [99, 35, 18, 21])
const BASE_0: i32 = 99;
const BASE_1: i32 = 35;
const BASE_2: i32 = 18;
const BASE_3: i32 = 21;

// Convert global index to 4-element key with ±500 range
fn index_to_key(idx: u32) -> array<i32, 4> {
    let range = 1001u;
    var temp = idx;
    
    let offset3 = i32((temp % range)) - 500;
    temp = temp / range;
    let offset2 = i32((temp % range)) - 500;
    temp = temp / range;
    let offset1 = i32((temp % range)) - 500;
    temp = temp / range;
    let offset0 = i32((temp % range)) - 500;
    
    return array<i32, 4>(
        BASE_0 + offset0,
        BASE_1 + offset1,
        BASE_2 + offset2,
        BASE_3 + offset3
    );
}

// Decipher using 4-element key (repeating pattern)
fn decipher(key: array<i32, 4>) -> array<u32, 256> {
    var plaintext: array<u32, 256>;
    
    for (var i = 0u; i < min(config.cipher_len, 256u); i++) {
        let cipher_val = i32(cipher[i]);
        
        // Manual modulo for key access (avoid dynamic indexing)
        var key_val: i32;
        let mod_idx = i % 4u;
        if (mod_idx == 0u) {
            key_val = key[0];
        } else if (mod_idx == 1u) {
            key_val = key[1];
        } else if (mod_idx == 2u) {
            key_val = key[2];
        } else {
            key_val = key[3];
        }
        
        let dict_idx = cipher_val - key_val;
        
        if (dict_idx >= 0 && dict_idx < i32(config.dict_word_count)) {
            plaintext[i] = u32(dict_idx);
        } else {
            plaintext[i] = 0xFFFFFFFFu; // Invalid marker
        }
    }
    
    return plaintext;
}

// Score plaintext for English patterns (pass plaintext by reference via storage)
fn score_plaintext(plaintext: array<u32, 256>) -> f32 {
    var score = 0.0;
    
    // Count valid words (not 0xFFFFFFFF)
    var valid_count = 0u;
    var invalid_count = 0u;
    
    // Check first 20 positions for validity
    for (var i = 0u; i < min(20u, config.cipher_len); i++) {
        var word_idx: u32;
        
        // Manual array access to avoid dynamic indexing
        if (i == 0u) { word_idx = plaintext[0]; }
        else if (i == 1u) { word_idx = plaintext[1]; }
        else if (i == 2u) { word_idx = plaintext[2]; }
        else if (i == 3u) { word_idx = plaintext[3]; }
        else if (i == 4u) { word_idx = plaintext[4]; }
        else if (i == 5u) { word_idx = plaintext[5]; }
        else if (i == 6u) { word_idx = plaintext[6]; }
        else if (i == 7u) { word_idx = plaintext[7]; }
        else if (i == 8u) { word_idx = plaintext[8]; }
        else if (i == 9u) { word_idx = plaintext[9]; }
        else if (i == 10u) { word_idx = plaintext[10]; }
        else if (i == 11u) { word_idx = plaintext[11]; }
        else if (i == 12u) { word_idx = plaintext[12]; }
        else if (i == 13u) { word_idx = plaintext[13]; }
        else if (i == 14u) { word_idx = plaintext[14]; }
        else if (i == 15u) { word_idx = plaintext[15]; }
        else if (i == 16u) { word_idx = plaintext[16]; }
        else if (i == 17u) { word_idx = plaintext[17]; }
        else if (i == 18u) { word_idx = plaintext[18]; }
        else { word_idx = plaintext[19]; }
        
        if (word_idx != 0xFFFFFFFFu) {
            valid_count++;
            
            // Check for target keywords (approximate indices)
            if (word_idx >= 440u && word_idx <= 460u) { score += 50.0; } // "GOLD" range
            if (word_idx >= 1090u && word_idx <= 1110u) { score += 50.0; } // "TREASURE" range
        } else {
            invalid_count++;
        }
    }
    
    // Reward valid sequences
    score += f32(valid_count) * 10.0;
    
    // Penalize invalid indices
    score -= f32(invalid_count) * 20.0;
    
    return score;
}

@compute @workgroup_size(256)
fn main(@builtin(global_invocation_id) global_id: vec3<u32>) {
    let idx = global_id.x;
    
    if (idx >= config.total_combinations) {
        return;
    }
    
    // Generate key from index
    let key = index_to_key(idx);
    
    // Decipher
    let plaintext = decipher(key);
    
    // Score
    let score = score_plaintext(plaintext);
    
    // Store result
    results[idx].score = score;
    results[idx].key_0 = key[0];
    results[idx].key_1 = key[1];
    results[idx].key_2 = key[2];
    results[idx].key_3 = key[3];
}
