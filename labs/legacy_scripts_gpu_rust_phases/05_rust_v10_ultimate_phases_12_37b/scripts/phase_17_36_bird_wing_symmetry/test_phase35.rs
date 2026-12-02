fn digit_sum(n: u32) -> i32 {
    let mut s = 0;
    let mut cur = n;
    while cur > 0 {
        s += (cur % 10) as i32;
        cur /= 10;
    }
    s
}

fn main() {
    let cipher_str = std::fs::read_to_string("data/curated/beale_cipher1.txt").unwrap();
    let cipher: Vec<u32> = cipher_str.trim().split(',').map(|s| s.parse().unwrap()).collect();
    
    let doi_str = std::fs::read_to_string("data/dictionaries/doi_no_apostrophe_with_names.txt").unwrap();
    let doi: Vec<String> = doi_str.lines().map(|s| s.to_lowercase()).collect();
    let dict_len = doi.len() as i32;

    // Define Blocks
    // L1: 0-2 (MS: 1701)
    // L2: 4-7 (MS: 1629)
    // L3: 9-32 (MS: 2018)
    // L4: 34-169 (MS: 2160? or 1780?)
    // Central: 172-389 (MS: 1780? or 2160?)
    // R1: 392-441 (MS: 1431)
    // R2: 443-453 (MS: 1706)
    // R3: 455-494 (MS: 2906)
    // R4: 496-519 (MS: ?)
    
    let ms_1701 = digit_sum(1701);
    let ms_1629 = digit_sum(1629);
    let ms_2018 = digit_sum(2018);
    let ms_2160 = digit_sum(2160);
    let ms_1780 = digit_sum(1780);
    let ms_1496 = digit_sum(1496);
    let ms_1817 = digit_sum(1817);
    let ms_1431 = digit_sum(1431);
    let ms_1706 = digit_sum(1706);
    let ms_2906 = digit_sum(2906);

    println!("Testing formula: (Central - Right) + Left");
    
    for i in 0..218 {
        let ci = 172 + i;
        let li = (i % 170); // Full Left Wing
        let ri = 392 + (i % 128); // Full Right Wing
        
        let mut c_val = cipher[ci] as i32;
        let mut l_val = cipher[li] as i32;
        let mut r_val = cipher[ri] as i32;
        
        // Apply MS Corrections
        // Mapping index to MS
        let get_l_ms = |idx| {
            if idx <= 2 { ms_1701 }
            else if idx <= 7 { ms_1629 }
            else if idx <= 32 { ms_2018 }
            else { ms_2160 }
        };
        
        let get_r_ms = |idx| {
            if idx <= 441 { ms_1431 }
            else if idx <= 453 { ms_1706 }
            else if idx <= 494 { ms_2906 }
            else { 0 }
        };
        
        c_val -= ms_1780; // Assuming 1780 is the marker for the central block
        l_val -= get_l_ms(li);
        r_val -= get_r_ms(ri);
        
        let result = (c_val - r_val) + l_val;
        let word_idx = (result - 1).rem_euclid(dict_len);
        let word = &doi[word_idx as usize];
        
        println!("{}: {} -> {}", i, result, word);
    }
}
