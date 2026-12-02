// Beale V10 Ultimate - Compute Shader (WGSL)
// Ultra-High Performance Decipherment Engine (Multi-Key Support)

struct Config {
    cipher_len: u32,
    dict_word_count: u32,
    key_count: u32,
    threshold: f32,
    reset_threshold: u32,
};

struct KeyMetadata {
    offset: u32,
    len: u32,
};

@group(0) @binding(0) var<uniform> config: Config;
@group(0) @binding(1) var<storage, read> cipher_data: array<u32>;
@group(0) @binding(2) var<storage, read> dict_blob: array<u32>;
@group(0) @binding(3) var<storage, read> dict_offsets: array<u32>;

// Key Storage Area
@group(1) @binding(0) var<storage, read> key_meta: array<KeyMetadata>;
@group(1) @binding(1) var<storage, read> key_blob: array<u32>;

struct ResultHit {
    score: f32,
    witness_count: u32,
};

@group(2) @binding(0) var<storage, read_write> results: array<ResultHit>;

@compute @workgroup_size(256)
fn main(@builtin(global_invocation_id) global_id: vec3<u32>) {
    let key_id = global_id.x;
    
    if (key_id >= config.key_count) {
        return;
    }

    let k_meta = key_meta[key_id];
    let k_offset = k_meta.offset;
    let k_len = k_meta.len;
    
    if (k_len == 0u) { return; }

    var score: f32 = 0.0;
    var witness_count: u32 = 0u;
    var prev_char: u32 = 0u;

    var g_match: u32 = 0u;
    var t_match: u32 = 0u;

    var key_ptr: u32 = 0u;

    for (var i: u32 = 0u; i < config.cipher_len; i = i + 1u) {
        let cipher_val = cipher_data[i];
        
        // Key Reset Logic (Legacy Theory)
        if (config.reset_threshold > 0u && cipher_val > config.reset_threshold) {
             key_ptr = 0u;
        }

        let k_idx = k_offset + (key_ptr % k_len);
        let k_word = key_blob[k_idx / 4u];
        let shift = (k_word >> (8u * (k_idx % 4u))) & 0xFFu;
        
        if (cipher_val < shift) {
            score = score - 5.0;
            g_match = 0u; t_match = 0u;
            // Note: Even if we fail to decipher, we increment ptr unless it's a reset marker
            key_ptr = key_ptr + 1u;
            continue;
        }
        
        let word_idx = cipher_val - shift;
        
        if (word_idx >= config.dict_word_count) {
            score = score - 5.0;
            g_match = 0u; t_match = 0u;
            key_ptr = key_ptr + 1u;
            continue;
        }
        
        let blob_idx = dict_offsets[word_idx];
        let b_word = dict_blob[blob_idx / 4u];
        let char_code = (b_word >> (8u * (blob_idx % 4u))) & 0xFFu;
        
        // --- GOLD matcher ---
        if (g_match == 0u && char_code == 103u) { g_match = 1u; } // g
        else if (g_match == 1u && char_code == 111u) { g_match = 2u; } // o
        else if (g_match == 2u && char_code == 108u) { g_match = 3u; } // l
        else if (g_match == 3u && char_code == 100u) { g_match = 0u; witness_count = witness_count + 1u; score = score + 500.0; } 
        else { g_match = 0u; }

        // --- TREASURE matcher (Partial: T-R-E-A) ---
        if (t_match == 0u && char_code == 116u) { t_match = 1u; } // t
        else if (t_match == 1u && char_code == 114u) { t_match = 2u; } // r
        else if (t_match == 2u && char_code == 101u) { t_match = 3u; } // e
        else if (t_match == 3u && char_code == 97u) { t_match = 0u; witness_count = witness_count + 1u; score = score + 400.0; }
        else { t_match = 0u; }

        // Basic Linguistic Scoring
        if (char_code == 97u || char_code == 101u || char_code == 105u || char_code == 111u || char_code == 117u) {
            score = score + 2.0;
        }

        // Common Digrams
        if (prev_char == 116u && char_code == 104u) { score = score + 30.0; } // th
        if (prev_char == 104u && char_code == 101u) { score = score + 25.0; } // he
        if (prev_char == 105u && char_code == 110u) { score = score + 20.0; } // in
        if (prev_char == 101u && char_code == 114u) { score = score + 15.0; } // er
        if (prev_char == 97u && char_code == 110u) { score = score + 15.0; } // an

        prev_char = char_code;
        key_ptr = key_ptr + 1u;
    }

    results[key_id].score = score;
    results[key_id].witness_count = witness_count;
}

