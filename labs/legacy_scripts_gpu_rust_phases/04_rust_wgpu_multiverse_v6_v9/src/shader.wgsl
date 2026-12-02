// WGSL Compute Shader - Beale Cipher V8.5.0 "Fuzzy Pulse"

struct Config {
    cipher_len: u32,
    declaration_len: u32,
    marker_count: u32,
    transformation_count: u32, 
    pass_id: u32,
    dict_word_count: u32,
    y_offset: u32,
    unused: u32,
}

struct DictWord {
    part1: u32,
    part2: u32,
    len: u32,
    unused: u32,
}

struct Marker {
    position: u32,
    value: u32,
}

struct ResultEntry {
    block_id: u32,
    offset: i32,
    score: f32,
    transformation_id: u32, // Packed: [8:mode][8:perm][16:trans]
}

@group(0) @binding(0) var<uniform> config: Config;
@group(0) @binding(1) var<storage, read> cipher: array<u32>;
@group(0) @binding(2) var<storage, read> declaration: array<u32>;
@group(0) @binding(3) var<storage, read> markers: array<Marker>;
@group(0) @binding(4) var<storage, read_write> results: array<ResultEntry>;
@group(0) @binding(5) var<storage, read> custom_list: array<i32>;
@group(0) @binding(6) var<storage, read> dictionary: array<DictWord>;
@group(0) @binding(7) var<storage, read> long_keys: array<i32>;
@group(0) @binding(8) var<storage, read> key_descriptors: array<vec2<u32>>;

// 1. Digit Permutation (24 variants)
fn get_permuted_marker(val: u32, perm_id: u32) -> vec4<u32> {
    let d1 = (val / 1000u) % 10u;
    let d2 = (val / 100u) % 10u;
    let d3 = (val / 10u) % 10u;
    let d4 = val % 10u;
    
    // Lexicographical permutations of (0,1,2,3) indices
    switch perm_id {
        case 0u:  { return vec4<u32>(d1, d2, d3, d4); }
        case 1u:  { return vec4<u32>(d1, d2, d4, d3); }
        case 2u:  { return vec4<u32>(d1, d3, d2, d4); }
        case 3u:  { return vec4<u32>(d1, d3, d4, d2); }
        case 4u:  { return vec4<u32>(d1, d4, d2, d3); }
        case 5u:  { return vec4<u32>(d1, d4, d3, d2); }
        case 6u:  { return vec4<u32>(d2, d1, d3, d4); }
        case 7u:  { return vec4<u32>(d2, d1, d4, d3); }
        case 8u:  { return vec4<u32>(d2, d3, d1, d4); }
        case 9u:  { return vec4<u32>(d2, d3, d4, d1); }
        case 10u: { return vec4<u32>(d2, d4, d1, d3); }
        case 11u: { return vec4<u32>(d2, d4, d3, d1); }
        case 12u: { return vec4<u32>(d3, d1, d2, d4); }
        case 13u: { return vec4<u32>(d3, d1, d4, d2); }
        case 14u: { return vec4<u32>(d3, d2, d1, d4); }
        case 15u: { return vec4<u32>(d3, d2, d4, d1); }
        case 16u: { return vec4<u32>(d3, d4, d1, d2); }
        case 17u: { return vec4<u32>(d3, d4, d2, d1); }
        case 18u: { return vec4<u32>(d4, d1, d2, d3); }
        case 19u: { return vec4<u32>(d4, d1, d3, d2); }
        case 20u: { return vec4<u32>(d4, d2, d1, d3); }
        case 21u: { return vec4<u32>(d4, d2, d3, d1); }
        case 22u: { return vec4<u32>(d4, d3, d1, d2); }
        default:  { return vec4<u32>(d4, d3, d2, d1); }
    }
}

// 2. Expanded Transformation Logic (32 variants)
fn apply_transformation(digits: vec4<u32>, trans_id: u32) -> i32 {
    let d1 = i32(digits.x);
    let d2 = i32(digits.y);
    let d3 = i32(digits.z);
    let d4 = i32(digits.w);
    
    switch trans_id {
        // Arithmetic (0-15)
        case 0u: { return d1 + d4; }
        case 1u: { return abs(d1 - d4); }
        case 2u: { return d1 * d4; }
        case 3u: { return (d1 + d2) - (d3 + d4); }
        case 4u: { return d1 + d2 + d3 + d4; }
        case 5u: { return (d1 * 10) + d4; }
        case 6u: { return (d4 * 10) + d1; }
        case 7u: { return abs(d2 - d3); }
        case 8u: { return d2 + d3; }
        case 9u: { return (d1 + d4) * 2; }
        case 10u: { return (d1 + d4) / 2; }
        case 11u: { return (d1 * d2) + (d3 * d4); }
        case 12u: { return (d1 + d4) % 26; }
        case 13u: { return d1; }
        case 14u: { return d4; }
        case 15u: { return (d1 + d2 + d3 + d4) / 4; }
        
        // Bitwise / Advanced (16-31)
        case 16u: { return d1 ^ d4; }
        case 17u: { return d1 | d4; }
        case 18u: { return d1 & d4; }
        case 19u: { return (d1 << 1) ^ d4; }
        case 20u: { return (d1 + d2) ^ (d3 + d4); }
        case 21u: { return (d1 * d4) ^ 0xFF; }
        case 22u: { return d1 ^ d2 ^ d3 ^ d4; }
        case 23u: { return (d1 << 2) + d4; }
        case 24u: { return (d1 + d4) ^ 20; } // XOR with Block ID approx
        case 25u: { return abs(d1 - d2) + abs(d3 - d4); }
        case 26u: { return max(d1, d4) - min(d1, d4); }
        case 27u: { return (d1 + d2 + d3 + d4) ^ 0x0F; }
        case 28u: { return d1 ^ 95; } // The 95 Anchor XOR
        case 29u: { return d4 ^ 95; }
        case 30u: { return (d1 + d4) ^ 95; }
        default:  { return 0; }
    }
}

// Decipher with Running Key and Seed support (Modes 0-7)
fn decipher_number_advanced(
    cipher_num: u32, 
    base_offset: i32, 
    decl_len: u32, 
    mode: u32, 
    idx: u32, 
    digits: vec4<u32>,
    block_start: u32,
    block_id: u32,
    marker_val: u32
) -> u32 {
    // --- Cyclic Shift Logic ---
    // If rotation is active, we read the cipher array with a +3 offset, wrapping around.
    // This effectively deletes indices 0,1,2 from the start and appends them to the end.
    
    // HOWEVER: We are passed `cipher_num` directly in the loop below. We need to handle this upstream 
    // inside the loop, OR we need the actual index `cipher_idx` passed here to read from array.
    // The previous design passed `cipher_num`. Let's assume we change call signature to pass `cipher_idx`.
    // Wait, the main loop reads `cipher[cipher_idx]`. Let's apply logic there instead for cleaner code.
    
    // Reverting signature change here, will handle in main loop.
    
    var final_offset = base_offset;
    
    // --- Pre-calculated Seeds ---
    // 1. Header Seed (First 3 nums of Doc1: 71, 194, 38 -> Sum: 303)
    let header_seed_sum = 303; 
    let header_seed_xor = 71 ^ 194 ^ 38; 
    
    // 2. Block Feedback Seed (First 4 nums of THIS block)
    // We read them directly from global cipher array safely
    var block_seed_sum = 0;
    var block_seed_xor = 0;
    if idx >= 4u { // Only valid if we are past the header of the block to prevent self-reference loops?
                   // Actually, hypothesis says "combine with 4 first numbers to form key for the block"
                   // This implies the key is static for the block based on its first 4 nums.
        let b0 = i32(cipher[block_start + 0u]);
        let b1 = i32(cipher[block_start + 1u]);
        let b2 = i32(cipher[block_start + 2u]);
        let b3 = i32(cipher[block_start + 3u]);
        block_seed_sum = b0 + b1 + b2 + b3;
        block_seed_xor = b0 ^ b1 ^ b2 ^ b3;
    }

    // --- Fusion Logic (Adjacent Markers) ---
    // Check if previous marker exists and is adjacent in the cipher sequence
    // Note: markers array stores just position/value. We need to check if markers[b-1].pos + 1 == markers[b].pos?
    // Simplified: For blocks starting with 2160, 1780 etc, we'd need to pass marker adjacency info. 
    // BUT, we can simulate Fusion by just peeking at the previous marker value if block_id > 1.
    
    var prev_marker_val = 0u;
    if block_id >= 2u && block_id <= config.marker_count {
        prev_marker_val = markers[block_id - 2u].value;
    }

    // --- Mode Logic 8-15 (Fusion & Advanced) ---
    switch mode {
        case 0u: { /* Static */ }
        case 1u: { /* RunKey */ final_offset += i32(digits[idx % 4u]); }
        case 2u: { final_offset += header_seed_sum; }
        case 3u: { final_offset = final_offset ^ header_seed_xor; }
        case 4u: { final_offset += block_seed_sum; }
        case 5u: { final_offset = final_offset ^ block_seed_xor; }
        case 6u: { final_offset += header_seed_sum + block_seed_sum; }
        case 7u: { final_offset = final_offset ^ header_seed_xor ^ block_seed_xor; }
        
        // --- NEW FUSION MODES ---
        case 8u: { /* Fusion ADD (Curr + Prev Marker) */
            // If valid prev marker exists, add its influence
            if prev_marker_val > 0u {
                final_offset += i32(prev_marker_val % 100u); // Add last 2 digits of prev
            }
        }
        case 9u: { /* Fusion DIFF */
            if prev_marker_val > 0u {
                final_offset -= i32(prev_marker_val % 100u);
            }
        }
        case 10u: { /* Fusion XOR */
            if prev_marker_val > 0u {
                final_offset = final_offset ^ i32(prev_marker_val);
            }
        }
        case 11u: { /* Modulo 1322 (Sanity Check) */
            // This is actually a transformation logic change, but we can simulate it by
            // assuming the input 'digits' were derived from Mod1322 val. 
            // Since 'digits' are passed in, we can't change them here easily for *this* number.
            // Improve: Apply strict offset based on MOD of the marker itself
            // Just apply a fixed offset shift for high markers
            if marker_val > 1322u {
                final_offset += i32(marker_val % 1322u);
            }
        }
        case 12u: { /* High Number Bias */
            if marker_val > 2000u {
                final_offset += 100;
            }
        }
        case 13u: { /* Twin Resonance (2160 & 1780 specific) */
            if marker_val == 1780u || marker_val == 1817u {
               final_offset += 322; // Magic number resonance
            }
        }
        case 14u: { /* Reverse Block Feedback */
            // Use LAST 4 digits of block? (Not implemented, fallback to static)
        }
        // --- POSITIONAL INFLUENCE MODES (16-23) ---
        case 16u: { /* Global Pos SUM */
            final_offset += i32(idx + block_start); // Absolute index in doc
        }
        case 17u: { /* Global Pos XOR */
            final_offset = final_offset ^ i32(idx + block_start);
        }
        case 18u: { /* Block Pos SUM */
            final_offset += i32(idx); // Relative index in block (0, 1, 2...)
        }
        case 19u: { /* Block Pos Squared */
            final_offset += i32(idx * idx);
        }
        case 20u: { /* Scaled Global Pos */
            final_offset += i32((idx + block_start) * (marker_val % 10u));
        }
        case 21u: { /* Reverse Block Pos */
            // Assume block len approx 50? Just invert idx sign
            final_offset -= i32(idx);
        }
        case 22u: { /* Alternating Pos */
            if (idx % 2u) == 0u { final_offset += i32(idx); } else { final_offset -= i32(idx); }
        }
        case 23u: { /* Pos + Seed Combo */
            final_offset += i32(idx) + header_seed_sum;
        }
        
        default: {}
    }
    
    let shifted = i32(cipher_num) + final_offset;
    if shifted < 0 || shifted >= i32(decl_len) {
        return 63u; // '?'
    }
    return declaration[u32(shifted)];
}

// Simplified keyword matching
fn is_keyword(c: u32) -> bool {
    return c == 103u || c == 115u || c == 116u || c == 102u || 
           c == 110u || c == 100u || c == 109u || c == 111u;
}

// Comprehensive Word Sniper - Checks against the full 200+ word dictionary
fn score_against_dictionary(c1: u32, c2: u32, c3: u32, c4: u32, c5: u32, c6: u32, c7: u32, c8: u32) -> f32 {
    var total_score = 0.0;
    
    // Pack current window into dict parts
    let p1 = (c1 << 24u) | (c2 << 16u) | (c3 << 8u) | c4;
    let p2 = (c5 << 24u) | (c6 << 16u) | (c7 << 8u) | c8;
    
    for (var i = 0u; i < config.dict_word_count; i++) {
        let d = dictionary[i];
        
        // OPTIMIZATION: Highly effective first-letter bail out
        if (p1 & 0xFF000000u) != (d.part1 & 0xFF000000u) { continue; }
        
        let d_len = d.len;
        
        // Exact match check (up to 8 chars)
        if d_len == 3u {
            let mask = 0xFFFFFF00u;
            if (p1 & mask) == (d.part1 & mask) { total_score += 150.0; }
        } else if d_len == 4u {
            if p1 == d.part1 { total_score += 200.0; }
        } else if d_len == 5u {
            let mask = 0xFF000000u;
            if p1 == d.part1 && (p2 & mask) == (d.part2 & mask) { total_score += 250.0; }
        } else if d_len == 6u {
            let mask = 0xFFFF0000u;
            if p1 == d.part1 && (p2 & mask) == (d.part2 & mask) { total_score += 300.0; }
        } else if d_len == 7u {
            let mask = 0xFFFFFF00u;
            if p1 == d.part1 && (p2 & mask) == (d.part2 & mask) { total_score += 350.0; }
        } else if d_len == 8u {
            if p1 == d.part1 && p2 == d.part2 { total_score += 400.0; }
        }
    }
    return total_score;
}

@compute @workgroup_size(256)
fn main(@builtin(global_invocation_id) global_id: vec3<u32>) {
    let row_stride = 8388608u; // 32768 * 256
    let thread_id = global_id.x + ((global_id.y + config.y_offset) * row_stride);

    if config.pass_id == 10u || config.pass_id == 11u {
        // --- PASS 10 & 11: LEXICON & MARKER KEY ---
        let num_descriptors = arrayLength(&key_descriptors);
        if thread_id >= num_descriptors * 3u { return; }
        
        let desc_id = thread_id / 3u;
        let mode_id = thread_id % 3u;
        let desc = key_descriptors[desc_id];
        
        let k_start = desc.x;
        let k_len = desc.y;
        
        var score = 0.0;
        var w = array<u32, 8>(0u, 0u, 0u, 0u, 0u, 0u, 0u, 0u);
        
        var key_idx = 0u;
        for (var i = 0u; i < config.cipher_len; i++) {
            let val = cipher[i];
            var c = 0u;
            
            if mode_id == 1u && val > 1320u {
                c = 32u; // Space
                key_idx = 0u; // Reset
            } else {
                var c_val = val;
                if mode_id == 2u && val > 1320u {
                    c_val = val % config.declaration_len;
                }
                
                let offset = long_keys[k_start + (key_idx % k_len)];
                let shifted = i32(c_val) + offset;
                if shifted >= 0 && shifted < i32(config.declaration_len) {
                    c = declaration[u32(shifted)];
                } else {
                    c = 63u; // '?'
                }
                key_idx += 1u;
            }
            
            if c == 101u || c == 116u { score += 1.0; }
            for (var j = 0u; j < 7u; j++) { w[j] = w[j+1]; }
            w[7] = c;
            if i >= 7u {
                score += score_against_dictionary(w[0], w[1], w[2], w[3], w[4], w[5], w[6], w[7]);
            }
        }
        
        if score >= 150.0 {
            let result_idx = thread_id % 50000u;
            let packed_id = (mode_id << 24u) | desc_id;
            results[result_idx] = ResultEntry(0u, 0, score, packed_id);
        }
        return;
    }
    
    if config.pass_id == 7u {
        // --- PASS 7: USER CUSTOM BRUTE FORCE ---
        // 35^4 * 2 modes = 3,001,250 combinations
        let c_size = 35u;
        let total_brute = c_size * c_size * c_size * c_size;
        
        if thread_id >= (total_brute * 3u) { return; }
        
        let mode_id = thread_id / total_brute;
        var temp = thread_id % total_brute;
        
        let k4_idx = (temp % c_size); temp /= c_size;
        let k3_idx = (temp % c_size); temp /= c_size;
        let k2_idx = (temp % c_size); temp /= c_size;
        let k1_idx = (temp % c_size);
        
        let key = vec4<i32>(custom_list[k1_idx], custom_list[k2_idx], custom_list[k3_idx], custom_list[k4_idx]);
        
        var score = 0.0;
        var w = array<u32, 8>(0u, 0u, 0u, 0u, 0u, 0u, 0u, 0u);
        
        var key_idx = 0u;
        for (var i = 0u; i < config.cipher_len; i++) {
            let num = cipher[i];
            
            var c_num = num;
            if mode_id == 1u && num > 1320u {
                key_idx = 0u; // Reset on marker
                continue;
            }
            if mode_id == 2u && num > 1320u {
                c_num = num % config.declaration_len; // Treat marker as a valid index
            }
            
            let current_k = key[key_idx % 4u];
            let shifted = i32(c_num) + current_k;
            
            if shifted >= 0 && shifted < i32(config.declaration_len) {
                let c = declaration[u32(shifted)];
                if c == 101u || c == 116u { score += 1.0; }
                
                // Shift window
                for (var j = 0u; j < 7u; j++) { w[j] = w[j+1]; }
                w[7] = c;
                
                if key_idx >= 7u {
                    score += score_against_dictionary(w[0], w[1], w[2], w[3], w[4], w[5], w[6], w[7]);
                }
            }
            key_idx += 1u;
        }
        
        if score > 250.0 { 
            let result_idx = thread_id % 50000u;
            let packed_id = (mode_id << 24u) | (k1_idx << 18u) | (k2_idx << 12u) | (k3_idx << 6u) | k4_idx;
            results[result_idx] = ResultEntry(0u, 0, score, packed_id);
        }
        return;
    }

    if config.pass_id == 8u {
        // --- PASS 8: NEIGHBORHOOD BRUTE FORCE ---
        // Range +/- 11 from base key [92, 95, -88, -1]
        let c_size = 23u;
        let total_brute = c_size * c_size * c_size * c_size;
        
        if thread_id >= (total_brute * 3u) { return; }
        
        let mode_id = thread_id / total_brute;
        var temp = thread_id % total_brute;
        
        let k4_off = (temp % c_size); temp /= c_size;
        let k3_off = (temp % c_size); temp /= c_size;
        let k2_off = (temp % c_size); temp /= c_size;
        let k1_off = (temp % c_size);
        
        // Base keys: 92, 95, -88, -1
        let key = vec4<i32>(
            i32(k1_off) + 92 - 11,
            i32(k2_off) + 95 - 11,
            i32(k3_off) + (-88) - 11,
            i32(k4_off) + (-1) - 11
        );
        
        var score = 0.0;
        var w = array<u32, 8>(0u, 0u, 0u, 0u, 0u, 0u, 0u, 0u);
        
        var key_idx = 0u;
        for (var i = 0u; i < config.cipher_len; i++) {
            let num = cipher[i];
            var c_num = num;
            if mode_id == 1u && num > 1320u {
                key_idx = 0u; // Reset
                continue;
            }
            if mode_id == 2u && num > 1320u {
                c_num = num % config.declaration_len;
            }
            
            let current_k = key[key_idx % 4u];
            let shifted = i32(c_num) + current_k;
            
            if shifted >= 0 && shifted < i32(config.declaration_len) {
                let c = declaration[u32(shifted)];
                if c == 101u || c == 116u { score += 1.0; }
                
                for (var j = 0u; j < 7u; j++) { w[j] = w[j+1]; }
                w[7] = c;
                
                if key_idx >= 7u {
                    score += score_against_dictionary(w[0], w[1], w[2], w[3], w[4], w[5], w[6], w[7]);
                }
            }
            key_idx += 1u;
        }
        
        if score > 250.0 {
            let result_idx = thread_id % 50000u;
            // Pack: [8:mode][6:k1_off][6:k2_off][6:k3_off][6:k4_off]
            let packed_id = (mode_id << 24u) | (k1_off << 18u) | (k2_off << 12u) | (k3_off << 6u) | k4_off;
            results[result_idx] = ResultEntry(0u, 0, score, packed_id);
        }
        return;
    }

    if config.pass_id == 9u {
        // --- PASS 9: SNIPER FOCUS ---
        // Range +/- 15 from base key [92, 95, -88, -1]
        let c_size = 31u;
        let total_brute = c_size * c_size * c_size * c_size;
        
        if thread_id >= (total_brute * 3u) { return; }
        
        let mode_id = thread_id / total_brute;
        var temp = thread_id % total_brute;
        
        let k4_off = (temp % c_size); temp /= c_size;
        let k3_off = (temp % c_size); temp /= c_size;
        let k2_off = (temp % c_size); temp /= c_size;
        let k1_off = (temp % c_size);
        
        let key = vec4<i32>(
            i32(k1_off) + 92 - 15,
            i32(k2_off) + 95 - 15,
            i32(k3_off) + (-88) - 15,
            i32(k4_off) + (-1) - 15
        );
        
        var score = 0.0;
        var w = array<u32, 8>(0u, 0u, 0u, 0u, 0u, 0u, 0u, 0u);
        
        var key_idx = 0u;
        for (var i = 0u; i < config.cipher_len; i++) {
            let num = cipher[i];
            var c_num = num;
            if mode_id == 1u && num > 1320u {
                key_idx = 0u;
                continue;
            }
            if mode_id == 2u && num > 1320u {
                c_num = num % config.declaration_len;
            }
            
            let current_k = key[key_idx % 4u];
            let shifted = i32(c_num) + current_k;
            
            if shifted >= 0 && shifted < i32(config.declaration_len) {
                let c = declaration[u32(shifted)];
                if c == 101u || c == 116u { score += 1.0; }
                
                for (var j = 0u; j < 7u; j++) { w[j] = w[j+1]; }
                w[7] = c;
                
                if key_idx >= 7u {
                    score += score_against_dictionary(w[0], w[1], w[2], w[3], w[4], w[5], w[6], w[7]);
                }
            }
            key_idx += 1u;
        }
        
        if score > 300.0 {
            let result_idx = thread_id % 50000u;
            // Pack: [8:mode][6:k1_off][6:k2_off][6:k3_off][6:k4_off]
            let packed_id = (mode_id << 24u) | (k1_off << 18u) | (k2_off << 12u) | (k3_off << 6u) | k4_off;
            results[result_idx] = ResultEntry(0u, 0, score, packed_id);
        }
        return;
    }

    // Constants
    let c_offsets = 200u;
    let c_modes = 32u;
    let c_trans = 32u;
    let c_perms = 24u;
    let c_blocks = 11u;
    
    let total_combs = c_blocks * c_perms * c_trans * c_modes * c_offsets;
    
    if thread_id >= total_combs {
        return;
    }
    
    // Decode thread_id
    var temp = thread_id;
    let offset_id = temp % c_offsets;
    temp /= c_offsets;
    
    let mode_id = temp % c_modes;
    temp /= c_modes;
    
    let trans_id = temp % c_trans;
    temp /= c_trans;
    
    let perm_id = temp % c_perms;
    temp /= c_perms;
    
    let block_id = temp;
    
    // --- (Standard Block Boundary Calculation) ---
    var block_start = 0u;
    for (var i = 0u; i < block_id; i++) {
        if i < config.marker_count { block_start = markers[i].position + 1u; }
    }
    var block_end = config.cipher_len;
    if block_id < config.marker_count { block_end = markers[block_id].position; }
    
    let block_len = block_end - block_start;
    if block_len == 0u { return; }
    
    // --- (Logic Application) ---
    var marker_val = 1500u; 
    if block_id > 0u && block_id <= config.marker_count {
        marker_val = markers[block_id - 1u].value;
    }
    
    // 1. Get Permuted Digits
    let digits = get_permuted_marker(marker_val, perm_id);
    
    // 2. Apply Transformation
    let base_offset = apply_transformation(digits, trans_id);
    let offset = base_offset + i32(offset_id) - 100;
    
    // 3. Score (Dictionary Enhanced)
    var score = 0.0;
    var w = array<u32, 8>(0u, 0u, 0u, 0u, 0u, 0u, 0u, 0u);
    
    for (var i = 0u; i < block_len; i++) {
        let cipher_idx = block_start + i;
        if cipher_idx >= config.cipher_len { break; }
        
        let c = decipher_number_advanced(cipher[cipher_idx], offset, config.declaration_len, mode_id, i, digits, block_start, block_id, marker_val);
        
        if c == 101u || c == 116u { score += 1.0; } // e, t
        
        // Window
        for (var j = 0u; j < 7u; j++) { w[j] = w[j+1]; }
        w[7] = c;
        
        if i >= 7u {
            score += score_against_dictionary(w[0], w[1], w[2], w[3], w[4], w[5], w[6], w[7]);
        }
    }
    
    // V8.5 Update: Fuzzy-Friendly Penalty
    var penalty = 0.0;
    for (var i = 0u; i < block_len; i++) {
        let cipher_idx = block_start + i;
        let final_off = offset; 
        let shifted = i32(cipher[cipher_idx]) + final_off;
        if shifted < 0 || shifted >= i32(config.declaration_len) {
            penalty += 3.0; // Reduced to allow minor errors
        }
    }
    score -= penalty;
    
    // V8.5 Update: Fuzzy Sensitivity Threshold
    // We only report if the score is somewhat decent
    if score >= 200.0 { 
        let result_idx = thread_id % 50000u;
        
        // Packing ID: [8:mode][16:trans][8:perm] - slightly modified for better packing
        let packed_id = (mode_id << 24u) | (perm_id << 16u) | u32(trans_id);
        
        results[result_idx] = ResultEntry(
            block_id,
            offset,
            score,
            packed_id
        );
    }
}
