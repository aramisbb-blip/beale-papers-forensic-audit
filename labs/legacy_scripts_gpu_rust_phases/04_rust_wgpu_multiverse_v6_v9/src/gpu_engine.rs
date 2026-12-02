// GPU Engine - wgpu Compute Pipeline for Beale Cipher V8.0
// Supports 6 Passes: Norm, Cycl, AddC2, SubC2, C2Key, Explode

use crate::{CipherData, DeciperResult};
use anyhow::Result;
use bytemuck::{Pod, Zeroable};
use std::sync::{Arc, Mutex};
use wgpu::util::DeviceExt;

#[repr(C)]
#[derive(Copy, Clone, Pod, Zeroable)]
struct GpuConfig {
    cipher_len: u32,
    declaration_len: u32,
    marker_count: u32,
    transformation_count: u32,
    pass_id: u32,
    dict_word_count: u32,
    y_offset: u32,
    unused: u32,
}

#[repr(C)]
#[derive(Copy, Clone, Pod, Zeroable)]
struct MarkerData {
    position: u32,
    value: u32,
}

#[repr(C)]
#[derive(Copy, Clone, Pod, Zeroable)]
struct ResultEntry {
    block_id: u32,
    offset: i32,
    score: f32,
    transformation_id: u32,
}

const CUSTOM_KEY_LIST: [i32; 35] = [
    -81, -82, -83, -87, -88, -89, -91, -93, -97, -99, -100, -73, -64, -51, -27, -2, -1, 4, 13, 17, 19, 22, 31, 33, 46, 49, 56, 61, 69, 71, 72, 75, 88, 92, 95
];

#[repr(C)]
#[derive(Copy, Clone, Pod, Zeroable)]
struct DictWord {
    part1: u32,
    part2: u32,
    len: u32,
    unused: u32,
}

const BEALE_WORDS: &[&str] = &[
    "above", "acres", "agent", "aligned", "and", "appear", "ash", "bank", "bars", "base", "beale", "bearing", "bed", "bedford", "beech", "begin", "beginning", "behalf", "below", "beside", "beyond", "bluff", "bounded", "boxe", "boxes", "branch", "brook", "buford", "bullion", "buried", "canvas", "carried", "casks", "cave", "cedar", "center", "chains", "chestnut", "cipher", "clay", "coins", "cole", "concealed", "consists", "contained", "content", "contents", "corner", "county", "course", "covered", "creek", "date", "dated", "day", "days", "degrees", "deposit", "deposited", "depth", "dig", "digging", "direction", "discovery", "distance", "document", "dust", "east", "eastern", "eight", "eighteen", "eighty", "eleven", "elm", "encampment", "end", "excavation", "expedition", "feet", "fence", "fifteen", "fifty", "filled", "final", "find", "fine", "five", "flat", "follow", "following", "fortune", "forty", "four", "fourteen", "friend", "from", "gap", "gold", "goto", "ground", "heaped", "heirs", "hickory", "hidden", "hill", "hundred", "inche", "inches", "iron", "james", "jewel", "jewels", "key", "large", "latitude", "left", "letter", "lid", "lies", "links", "location", "locked", "log", "longitude", "look", "lynchburg", "maple", "mark", "marked", "marking", "meandered", "measure", "measured", "meridian", "middle", "mile", "miles", "miller", "mining", "minutes", "missouri", "month", "months", "morris", "mountain", "moved", "mud", "natural", "next", "nine", "nineteen", "ninety", "north", "northeast", "northern", "northwest", "notice", "number", "oak", "one", "opened", "opposite", "origin", "original", "over", "owner", "owners", "paces", "packed", "papers", "parallel", "party", "pass", "past", "path", "perch", "perpendicular", "pine", "place", "placed", "point", "poles", "poplar", "pot", "pots", "pounds", "property", "pure", "reached", "remains", "richmond", "ridge", "right", "river", "rivulet", "road", "rock", "rods", "run", "safety", "samuel", "sand", "santafe", "sealed", "search", "seconds", "secret", "secure", "secured", "see", "seven", "seventeen", "seventy", "side", "signed", "silver", "situated", "six", "sixteen", "sixty", "slope", "small", "south", "southeast", "southern", "southwest", "spring", "staked", "stands", "start", "starting", "statement", "stlouis", "stone", "stop", "straight", "stream", "stump", "summit", "surface", "ten", "territory", "that", "their", "there", "these", "they", "thirteen", "thirty", "this", "thomas", "thousand", "three", "tied", "total", "towards", "trail", "transported", "traversed", "treasure", "tree", "trees", "trust", "turn", "twelve", "twenty", "two", "under", "valley", "value", "variation", "vault", "very", "virginia", "wagon", "walnut", "warter", "water", "watercourse", "wealth", "weight", "west", "western", "where", "which", "whiteoak", "william", "with", "wrapped", "yard", "yards", "year", "years", "zero",
    "smith", "johnson", "williams", "brown", "jones", "garcia", "miller", "davis", "rodriguez", "martinez", "hernandez", "lopez", "gonzalez", "wilson", "anderson", "thomas", "taylor", "moore", "jackson", "martin", "lee", "perez", "thompson", "white", "harris", "sanchez", "clark", "ramirez", "lewis", "robinson", "walker", "young", "allen", "king", "wright", "scott", "torres", "nguyen", "hill", "flores", "green", "adams", "nelson", "baker", "hall", "rivera", "campbell", "mitchell", "carter", "roberts",
    "eight", "eiht", "eigt", "eighty", "eihty", "ten", "tan", "tat", "fifty", "fifti", "oifs", "forty", "forti", "four", "for", "three", "tree", "five", "fiv",
    "rods", "rodb", "roda", "rots", "paces", "pash", "pases", "yards", "yars", "yardb", "yarts", "feet", "fipc", "feetb", "days", "diaa", "six", "sid",
    "start", "stat", "begin", "begun", "from", "origin", "station", "stati", "buford", "lynch", "peak", "creek", "branch", "bluff", "camp", "encamp",
    "rock", "roc", "rocs", "stone", "ston", "cave", "cavern", "hill", "mountain", "mount", "ridge", "creek", "crek", "stream", "brook", "tree", "tre", "oaks"
];

pub async fn run_gpu_search(
    cipher1: CipherData,
    cipher2: CipherData,
    decl_doi: Vec<u32>,
    decl_c2: Vec<u32>,
    results: Arc<Mutex<Vec<DeciperResult>>>,
    progress: Arc<Mutex<(u64, u64)>>,
) -> Result<()> {
    log::info!("🔧 Initializing GPU Engine V8.4 (The Wide Net)...");
    
    // 1. Setup GPU Context
    let instance = wgpu::Instance::new(wgpu::InstanceDescriptor {
        backends: wgpu::Backends::all(),
        ..Default::default()
    });
    
    let adapter = instance
        .request_adapter(&wgpu::RequestAdapterOptions {
            power_preference: wgpu::PowerPreference::HighPerformance,
            ..Default::default()
        })
        .await
        .expect("Failed to find GPU adapter");
    
    log::info!("🎮 GPU: {}", adapter.get_info().name);
    
    let (device, queue) = adapter
        .request_device(
            &wgpu::DeviceDescriptor {
                label: Some("Beale GPU"),
                required_features: wgpu::Features::empty(),
                required_limits: wgpu::Limits::default(),
            },
            None,
        )
        .await?;
    
    let shader = device.create_shader_module(wgpu::ShaderModuleDescriptor {
        label: Some("Beale Shader"),
        source: wgpu::ShaderSource::Wgsl(include_str!("shader.wgsl").into()),
    });

    // 2. Prepare Passes
    // Pass 0: Norm, 1: Cycl, 2: AddC2, 3: SubC2, 4: C2Key, 5: Expl, 6: Expl2, 7: UserBrute, 8: Neighborhood
    let total_combs_per_pass = 11u64 * 24 * 32 * 32 * 200; // ~54M
    let user_brute_combs = 35u64.pow(4) * 3; // ~4.5M
    let neighborhood_combs = 23u64.pow(4) * 3; // ~840k
    let sniper_focus_combs = 31u64.pow(4) * 3; // ~2.7M
    let lexicon_combs = 1000u64 * 3; 
    let marker_key_combs = 40u64 * 3; 
    let total_passes = 12;
    let total_all_passes = (total_combs_per_pass * 7) + user_brute_combs + neighborhood_combs + sniper_focus_combs + lexicon_combs + marker_key_combs;
    
    {
        let mut p = progress.lock().unwrap();
        *p = (0, total_all_passes);
    }
    
    let mut current_progress = 0u64;

    // --- PASS EXECUTION FILTER ---
    // INTENSIVE SEARCH: Only running Pass 11 (MarkerKey) for deep cleaning.
    let active_passes = vec![11]; 

    for pass_id in 0..total_passes {
        if !active_passes.contains(&(pass_id as i32)) {
            log::info!("⏭️  Skipping Pass {}: Not yielding meaningful results.", pass_id);
            continue;
        }

        let pass_name = match pass_id {
            0 => "Norm", 1 => "Cycl", 2 => "AddC2", 3 => "SubC2", 4 => "C2Key", 5 => "Expl", 6 => "Expl2", 7 => "UserBrute", 8 => "Neighborhood", 9 => "SniperFocus", 10 => "Lexicon", 11 => "MarkerKey", _ => "?"
        };
        log::info!("🔄 Starting Pass {}/12: [{}]", pass_id + 1, pass_name);
        
        // --- DATA PREPARATION PER PASS ---
        let mut active_numbers: Vec<u32> = Vec::new();
        let mut active_dict: Vec<u32> = decl_doi.clone(); // Default to DOI
        
        match pass_id {
            0 => { // Norm
                active_numbers = cipher1.numbers.clone();
            },
            1 => { // Cyclic Shift (+3 left)
                if cipher1.numbers.len() > 3 {
                    active_numbers.extend_from_slice(&cipher1.numbers[3..]);
                    active_numbers.extend_from_slice(&cipher1.numbers[0..3]);
                } else { active_numbers = cipher1.numbers.clone(); }
            },
            2 => { // Add C2 (C1 + C2)
                let len = cipher1.numbers.len().min(cipher2.numbers.len());
                for i in 0..len {
                    active_numbers.push(cipher1.numbers[i] + cipher2.numbers[i]);
                }
                // Handle remaining? Just truncate for now.
            },
            3 => { // Sub C2 (Abs(C1 - C2))
                let len = cipher1.numbers.len().min(cipher2.numbers.len());
                for i in 0..len {
                     let n1 = cipher1.numbers[i] as i32;
                     let n2 = cipher2.numbers[i] as i32;
                     active_numbers.push((n1 - n2).abs() as u32);
                }
            },
            4 => { // C2 Key (Use C2 Deciphered Text as Dict)
                active_numbers = cipher1.numbers.clone();
                active_dict = decl_c2.clone(); // Swap Dictionary
            },
            5 => { // Explode Markers (1701 -> 1, 7, 0, 1)
                for &n in &cipher1.numbers {
                    if n > 1320 {
                        let s = n.to_string();
                        for c in s.chars() {
                            if let Some(d) = c.to_digit(10) {
                                active_numbers.push(d);
                            }
                        }
                    } else {
                        active_numbers.push(n);
                    }
                }
            },
            6 => { // Explode Pairs (1701 -> 17, 1) or simplified (17, 01)
                for &n in &cipher1.numbers {
                    if n > 1320 {
                        let s = n.to_string();
                        if s.len() >= 2 {
                             // Split into halves approx
                             let mid = s.len() / 2;
                             let (s1, s2) = s.split_at(mid);
                             if let Ok(v1) = s1.parse::<u32>() { active_numbers.push(v1); }
                             if let Ok(v2) = s2.parse::<u32>() { active_numbers.push(v2); }
                        } else {
                            active_numbers.push(n);
                        }
                    } else {
                        active_numbers.push(n);
                    }
                }
            },
            7 => { // UserBrute - Full Cipher, no markers (effectively one big block)
                active_numbers = cipher1.numbers.clone();
            },
            9 => { // Sniper Focus - Targeting top candidate [92, 95, -88, -1] with +/- 20 range
                active_numbers = cipher1.numbers.clone();
            },
            10 => { // Long-Word Lexicon
                active_numbers = cipher1.numbers.clone();
            },
            11 => { // Marker Key Hypothesis
                active_numbers = cipher1.numbers.clone();
            }
            _ => {}
        }
        
        // Recalculate Markers for the transformed cipher
        let mut active_markers: Vec<(usize, u32)> = Vec::new();
        // For Pass 5 & 6 (Explode), markers are transformed.
        
        if pass_id == 7 {
            // Treat the whole cipher as ONE block for UserBrute
            // active_markers remains empty, which means main.rs reconstructor will need to handle block_id=0
            // Wait, reconstruct_text expects block boundaries. 
            // If active_markers is empty, block_id 0 will cover 0 to cipher.len().
        } else if pass_id >= 5 && pass_id < 7 {
             // Artificial markers every 50 numbers
             let step = 50;
             for i in (step..active_numbers.len()).step_by(step) {
                 active_markers.push((i, 9999)); // Dummy marker value
             }
        } else {
            // Standard detection
             for (i, &val) in active_numbers.iter().enumerate() {
                if val > 1320 { 
                    active_markers.push((i, val));
                }
            }
        }
        
        // Safety Fallback
        if active_numbers.is_empty() { active_numbers.push(0); }
        
        // --- GPU BUFFERS ---
        let mut conf = GpuConfig {
            cipher_len: active_numbers.len() as u32,
            declaration_len: active_dict.len() as u32,
            marker_count: active_markers.len() as u32,
            transformation_count: 32,
            pass_id: pass_id as u32,
            dict_word_count: BEALE_WORDS.len() as u32,
            y_offset: 0,
            unused: 0,
        };
        
        let config_buffer = device.create_buffer_init(&wgpu::util::BufferInitDescriptor {
            label: Some("Config"),
            contents: bytemuck::cast_slice(&[conf]),
            usage: wgpu::BufferUsages::UNIFORM | wgpu::BufferUsages::COPY_DST,
        });
        
        let cipher_buffer = device.create_buffer_init(&wgpu::util::BufferInitDescriptor {
            label: Some("Cipher"),
            contents: bytemuck::cast_slice(&active_numbers),
            usage: wgpu::BufferUsages::STORAGE, // ReadOnly in shader
        });
        
        let declaration_buffer = device.create_buffer_init(&wgpu::util::BufferInitDescriptor {
            label: Some("Declaration"),
            contents: bytemuck::cast_slice(&active_dict),
            usage: wgpu::BufferUsages::STORAGE,
        });
        
        let mut markers_upload: Vec<MarkerData> = active_markers
            .iter()
            .map(|&(pos, val)| MarkerData { position: pos as u32, value: val })
            .collect();
            
        if markers_upload.is_empty() { markers_upload.push(MarkerData { position: 0, value: 0 }); }
        
        let marker_buffer = device.create_buffer_init(&wgpu::util::BufferInitDescriptor {
            label: Some("Markers"),
            contents: bytemuck::cast_slice(&markers_upload),
            usage: wgpu::BufferUsages::STORAGE,
        });
        
        let buffer_size = (std::mem::size_of::<ResultEntry>() * 50000) as u64; // Increased buffer size
        let results_buffer = device.create_buffer(&wgpu::BufferDescriptor {
            label: Some("Results"),
            size: buffer_size,
            usage: wgpu::BufferUsages::STORAGE | wgpu::BufferUsages::COPY_SRC,
            mapped_at_creation: false,
        });

        let staging_buffer = device.create_buffer(&wgpu::BufferDescriptor {
            label: Some("Staging"),
            size: buffer_size,
            usage: wgpu::BufferUsages::MAP_READ | wgpu::BufferUsages::COPY_DST,
            mapped_at_creation: false,
        });

        let custom_list_buffer = device.create_buffer_init(&wgpu::util::BufferInitDescriptor {
            label: Some("Custom List"),
            contents: bytemuck::cast_slice(&CUSTOM_KEY_LIST),
            usage: wgpu::BufferUsages::STORAGE,
        });

        // Pack dictionary words
        let mut packed_dict = Vec::new();
        for word in BEALE_WORDS {
            let bytes = word.as_bytes();
            let mut p1 = 0u32;
            let mut p2 = 0u32;
            for i in 0..4 {
                if i < bytes.len() {
                    p1 |= (bytes[i] as u32) << (24 - i * 8);
                }
            }
            for i in 4..8 {
                if i < bytes.len() {
                    p2 |= (bytes[i] as u32) << (24 - (i - 4) * 8);
                }
            }
            packed_dict.push(DictWord { part1: p1, part2: p2, len: word.len() as u32, unused: 0 });
        }

        let dict_buffer = device.create_buffer_init(&wgpu::util::BufferInitDescriptor {
            label: Some("Dict"),
            contents: bytemuck::cast_slice(&packed_dict),
            usage: wgpu::BufferUsages::STORAGE,
        });

        // --- Pass 10: Long-Word Lexicon Keys ---
        let mut long_keys: Vec<i32> = Vec::new();
        let mut key_descriptors: Vec<[u32; 2]> = Vec::new();
        
        if pass_id == 10 {
            let base_words = [
                "THOMASBEALE", "SAMUELMORRIS", "ROBERTMORRIS", "BEDFORD", "VIRGINIA", "LYNCHBURG", 
                "JEFFERSON", "WASHINGTON", "MISSOURI", "STLOUIS", "SANTAFE", "TREASURE", 
                "GOLD", "SILVER", "JEWELS", "DECLARATION", "INDEPENDENCE", "LIBERTY", "OMAHA", 
                "STATION", "PATH", "ROCK", "HILL", "CREEK", "BRANCH", "PIT"
            ];
            
            for word in &base_words {
                let bytes = word.as_bytes();
                
                // 1. ASCII format
                key_descriptors.push([long_keys.len() as u32, bytes.len() as u32]);
                for &b in bytes { long_keys.push(b as i32); }
                
                // 2. Alphabet position (A=1)
                key_descriptors.push([long_keys.len() as u32, bytes.len() as u32]);
                for &b in bytes { long_keys.push((b as i32 - 64)); }
                
                // 3. Negative Alphabet position
                key_descriptors.push([long_keys.len() as u32, bytes.len() as u32]);
                for &b in bytes { long_keys.push(-(b as i32 - 64)); }

                // 4. Case variation (lower)
                let low = word.to_lowercase();
                let low_bytes = low.as_bytes();
                key_descriptors.push([long_keys.len() as u32, low_bytes.len() as u32]);
                for &b in low_bytes { long_keys.push(b as i32); }
            }
        }
        
        if pass_id == 11 {
            let markers = vec![1701, 1629, 2018, 2160, 1780, 1496, 1817, 1431, 1706, 2906];
            let mut digits = Vec::new();
            for m in &markers {
                digits.push((m / 1000) % 10);
                digits.push((m / 100) % 10);
                digits.push((m / 10) % 10);
                digits.push(m % 10);
            }

            // Strategy 1: Sequential Digits as offsets
            key_descriptors.push([long_keys.len() as u32, digits.len() as u32]);
            for &d in &digits { long_keys.push(d as i32); }
            
            // Strategy 3: Bigrams (Pairs) - Base Key
            let mut pairs = Vec::new();
            for m in &markers {
                pairs.push(m / 100);
                pairs.push(m % 100);
            }
            
            // Strategy 2: Acrostic (1=O, 2=T...) alphabet positions
            let digit_map = [26, 15, 20, 20, 6, 6, 19, 19, 5, 14];
            let acrostic_key: Vec<i32> = digits.iter().map(|&d| digit_map[d as usize]).collect();

            // 1. Base Acrostic
            key_descriptors.push([long_keys.len() as u32, acrostic_key.len() as u32]);
            for &k in &acrostic_key { long_keys.push(k); }

            // 2. Base Bigrams
            key_descriptors.push([long_keys.len() as u32, pairs.len() as u32]);
            for &p in &pairs { long_keys.push(p as i32); }

            // 3. INTENSIVE: Acrostic Neighborhood (+/- 2 on the mapping)
            // This tests if 'S' is 18 instead of 19, etc.
            for shift in -2..=2 {
                if shift == 0 { continue; }
                key_descriptors.push([long_keys.len() as u32, acrostic_key.len() as u32]);
                for &k in &acrostic_key { long_keys.push(k + shift); }
            }

            // 4. INTENSIVE: Bigram Neighborhood (+/- 10)
            for shift in -10..=10 {
                if shift == 0 { continue; }
                key_descriptors.push([long_keys.len() as u32, pairs.len() as u32]);
                for &p in &pairs { long_keys.push(p as i32 + shift); }
            }
            
            // 5. INTENSIVE: Acrostic + Bigram "Hybrids"
            // Alternate between acrostic letter and bigram value
            let mut hybrid = Vec::new();
            for i in 0..pairs.len() {
                hybrid.push(acrostic_key[i % acrostic_key.len()]);
                hybrid.push(pairs[i] as i32);
            }
            key_descriptors.push([long_keys.len() as u32, hybrid.len() as u32]);
            for &h in &hybrid { long_keys.push(h); }
        }
        
        if long_keys.is_empty() {
             long_keys.push(0);
             key_descriptors.push([0, 0]);
        }

        let long_keys_buffer = device.create_buffer_init(&wgpu::util::BufferInitDescriptor {
            label: Some("Long Keys"),
            contents: bytemuck::cast_slice(&long_keys),
            usage: wgpu::BufferUsages::STORAGE,
        });
        
        let key_desc_buffer = device.create_buffer_init(&wgpu::util::BufferInitDescriptor {
            label: Some("Key Desc"),
            contents: bytemuck::cast_slice(&key_descriptors),
            usage: wgpu::BufferUsages::STORAGE,
        });
        
        // Bind Group (Recreated per pass because buffers changed)
        let bind_group_layout = device.create_bind_group_layout(&wgpu::BindGroupLayoutDescriptor {
            label: Some("Layout"),
            entries: &[
                wgpu::BindGroupLayoutEntry { binding: 0, visibility: wgpu::ShaderStages::COMPUTE, ty: wgpu::BindingType::Buffer { ty: wgpu::BufferBindingType::Uniform, has_dynamic_offset: false, min_binding_size: None }, count: None },
                wgpu::BindGroupLayoutEntry { binding: 1, visibility: wgpu::ShaderStages::COMPUTE, ty: wgpu::BindingType::Buffer { ty: wgpu::BufferBindingType::Storage { read_only: true }, has_dynamic_offset: false, min_binding_size: None }, count: None },
                wgpu::BindGroupLayoutEntry { binding: 2, visibility: wgpu::ShaderStages::COMPUTE, ty: wgpu::BindingType::Buffer { ty: wgpu::BufferBindingType::Storage { read_only: true }, has_dynamic_offset: false, min_binding_size: None }, count: None },
                wgpu::BindGroupLayoutEntry { binding: 3, visibility: wgpu::ShaderStages::COMPUTE, ty: wgpu::BindingType::Buffer { ty: wgpu::BufferBindingType::Storage { read_only: true }, has_dynamic_offset: false, min_binding_size: None }, count: None },
                wgpu::BindGroupLayoutEntry { binding: 4, visibility: wgpu::ShaderStages::COMPUTE, ty: wgpu::BindingType::Buffer { ty: wgpu::BufferBindingType::Storage { read_only: false }, has_dynamic_offset: false, min_binding_size: None }, count: None },
                wgpu::BindGroupLayoutEntry { binding: 5, visibility: wgpu::ShaderStages::COMPUTE, ty: wgpu::BindingType::Buffer { ty: wgpu::BufferBindingType::Storage { read_only: true }, has_dynamic_offset: false, min_binding_size: None }, count: None },
                wgpu::BindGroupLayoutEntry { binding: 6, visibility: wgpu::ShaderStages::COMPUTE, ty: wgpu::BindingType::Buffer { ty: wgpu::BufferBindingType::Storage { read_only: true }, has_dynamic_offset: false, min_binding_size: None }, count: None },
                wgpu::BindGroupLayoutEntry { binding: 7, visibility: wgpu::ShaderStages::COMPUTE, ty: wgpu::BindingType::Buffer { ty: wgpu::BufferBindingType::Storage { read_only: true }, has_dynamic_offset: false, min_binding_size: None }, count: None },
                wgpu::BindGroupLayoutEntry { binding: 8, visibility: wgpu::ShaderStages::COMPUTE, ty: wgpu::BindingType::Buffer { ty: wgpu::BufferBindingType::Storage { read_only: true }, has_dynamic_offset: false, min_binding_size: None }, count: None },
            ],
        });
        
        let bind_group = device.create_bind_group(&wgpu::BindGroupDescriptor {
            label: Some("Bind Group"),
            layout: &bind_group_layout,
            entries: &[
                wgpu::BindGroupEntry { binding: 0, resource: config_buffer.as_entire_binding() },
                wgpu::BindGroupEntry { binding: 1, resource: cipher_buffer.as_entire_binding() },
                wgpu::BindGroupEntry { binding: 2, resource: declaration_buffer.as_entire_binding() },
                wgpu::BindGroupEntry { binding: 3, resource: marker_buffer.as_entire_binding() },
                wgpu::BindGroupEntry { binding: 4, resource: results_buffer.as_entire_binding() },
                wgpu::BindGroupEntry { binding: 5, resource: custom_list_buffer.as_entire_binding() },
                wgpu::BindGroupEntry { binding: 6, resource: dict_buffer.as_entire_binding() },
                wgpu::BindGroupEntry { binding: 7, resource: long_keys_buffer.as_entire_binding() },
                wgpu::BindGroupEntry { binding: 8, resource: key_desc_buffer.as_entire_binding() },
            ],
        });
        
        let pipeline_layout = device.create_pipeline_layout(&wgpu::PipelineLayoutDescriptor {
            label: Some("Pipeline Layout"),
            bind_group_layouts: &[&bind_group_layout],
            push_constant_ranges: &[],
        });
        
        let compute_pipeline = device.create_compute_pipeline(&wgpu::ComputePipelineDescriptor {
            label: Some("Compute Pipeline"),
            layout: Some(&pipeline_layout),
            module: &shader,
            entry_point: "main",
        });

        // Execute
        let total_passes_combs = if pass_id == 7 { 3_001_250.0f32 * 1.5 } // Approx for 3 modes
                                 else if pass_id == 8 { 559_682.0f32 * 1.5 } 
                                 else if pass_id == 9 { 1_847_042.0f32 * 1.5 } 
                                 else if pass_id == 10 { key_descriptors.len() as f32 * 3.0 } 
                                 else if pass_id == 11 { key_descriptors.len() as f32 * 3.0 }
                                 else { 54_067_200.0f32 }; 
        
        // 2D Dispatch with TDR Safety (Slicing)
        let workgroup_size = 256.0f32;
        let max_x_workgroups = 32768.0f32; // Large enough for most passes
        let threads_per_row = max_x_workgroups * workgroup_size;
        
        let total_y_workgroups = (total_passes_combs / threads_per_row).ceil() as u32;
        let chunk_size = 1u32; // Set to 1 to be ultra-safe for TDR
        
        for y_start in (0..total_y_workgroups).step_by(chunk_size as usize) {
            let y_count = (total_y_workgroups - y_start).min(chunk_size);
            
            // Update config with current offset
            conf.y_offset = y_start;
            queue.write_buffer(&config_buffer, 0, bytemuck::cast_slice(&[conf]));
            
            let mut encoder = device.create_command_encoder(&wgpu::CommandEncoderDescriptor { label: None });
            {
                let mut compute_pass = encoder.begin_compute_pass(&wgpu::ComputePassDescriptor { label: None, timestamp_writes: None });
                compute_pass.set_pipeline(&compute_pipeline);
                compute_pass.set_bind_group(0, &bind_group, &[]);
                compute_pass.dispatch_workgroups(max_x_workgroups as u32, y_count, 1);
            }
            queue.submit(Some(encoder.finish()));
            device.poll(wgpu::Maintain::Wait); // Wait for each chunk to finish
        }
        
        // Final copy back
        let mut encoder = device.create_command_encoder(&wgpu::CommandEncoderDescriptor { label: None });
        encoder.copy_buffer_to_buffer(&results_buffer, 0, &staging_buffer, 0, buffer_size);
        queue.submit(Some(encoder.finish()));
        // Readback
        let slice = staging_buffer.slice(..);
        let (tx, rx) = tokio::sync::oneshot::channel();
        slice.map_async(wgpu::MapMode::Read, move |v| { tx.send(v).ok(); });
        device.poll(wgpu::Maintain::Wait);
        
        if let Ok(Ok(())) = rx.await {
            let data = slice.get_mapped_range();
            let raw_results: &[ResultEntry] = bytemuck::cast_slice(&data);
            let mut final_results = results.lock().unwrap();
            let validator = crate::validator::KeywordValidator::new();
            
            for r in raw_results {
                if r.score > 0.0 {
                    let packed = r.transformation_id;
                    let mode_id = (packed >> 24) & 0xFF;
                    let perm_id = (packed >> 16) & 0xFF;
                    let trans_id = packed & 0xFFFF;

                    let reconstructed_text = if pass_id == 7 {
                        // Decode Pass 7: idx maps to custom list
                        let mode_id = (packed >> 24) & 0xFF; // Mode 0: No markers, Mode 1: With markers
                        let k1 = CUSTOM_KEY_LIST[((packed >> 18) & 0x3F) as usize];
                        let k2 = CUSTOM_KEY_LIST[((packed >> 12) & 0x3F) as usize];
                        let k3 = CUSTOM_KEY_LIST[((packed >> 6) & 0x3F) as usize];
                        let k4 = CUSTOM_KEY_LIST[(packed & 0x3F) as usize];
                        
                        let mut txt = String::new();
                        let key = [k1, k2, k3, k4];
                        
                        if mode_id == 0 {
                            // Without markers
                            for (i, &num) in active_numbers.iter().enumerate() {
                                let shifted = (num as i32) + key[i % 4];
                                if shifted >= 0 && shifted < active_dict.len() as i32 {
                                    if let Some(ch) = std::char::from_u32(active_dict[shifted as usize]) {
                                        txt.push(ch);
                                    }
                                } else { txt.push('?'); }
                            }
                        } else {
                            // With markers
                            let mut key_idx = 0;
                            for &num in &active_numbers {
                                if num > 1320 {
                                    txt.push(' '); // Marker separator
                                    key_idx = 0; // Reset key on marker? Or continue? Likely restart
                                } else {
                                    let shifted = (num as i32) + key[key_idx % 4];
                                    if shifted >= 0 && shifted < active_dict.len() as i32 {
                                        if let Some(ch) = std::char::from_u32(active_dict[shifted as usize]) {
                                            txt.push(ch);
                                        }
                                    } else { txt.push('?'); }
                                    key_idx += 1;
                                }
                            }
                        }
                        txt
                    } else if pass_id == 8 {
                        // Decode Pass 8: Neighborhood (+/- 11)
                        let mode_id = (packed >> 24) & 0xFF;
                        let k1 = ((packed >> 18) & 0x3F) as i32 + 92 - 11;
                        let k2 = ((packed >> 12) & 0x3F) as i32 + 95 - 11;
                        let k3 = ((packed >> 6) & 0x3F) as i32 + (-88) - 11;
                        let k4 = (packed & 0x3F) as i32 + (-1) - 11;
                        
                        let mut txt = String::new();
                        let key = [k1, k2, k3, k4];
                        let mut key_idx = 0;
                        for &num in &active_numbers {
                            if mode_id == 1 && num > 1320 {
                                txt.push(' ');
                                key_idx = 0;
                            } else {
                                let shifted = (num as i32) + key[key_idx % 4];
                                if shifted >= 0 && shifted < active_dict.len() as i32 {
                                    if let Some(ch) = std::char::from_u32(active_dict[shifted as usize]) {
                                        txt.push(ch);
                                    }
                                } else { txt.push('?'); }
                                key_idx += 1;
                            }
                        }
                        txt
                    } else if pass_id == 9 {
                        // Decode Pass 9: Sniper Focus (+/- 15)
                        let mode_id = (packed >> 24) & 0xFF;
                        let k1 = ((packed >> 18) & 0x3F) as i32 + 92 - 15;
                        let k2 = ((packed >> 12) & 0x3F) as i32 + 95 - 15;
                        let k3 = ((packed >> 6) & 0x3F) as i32 + (-88) - 15;
                        let k4 = (packed & 0x3F) as i32 + (-1) - 15;
                        
                        let mut txt = String::new();
                        let key = [k1, k2, k3, k4];
                        let mut key_idx = 0;
                        for &num in &active_numbers {
                            if mode_id == 1 && num > 1320 {
                                txt.push(' ');
                                key_idx = 0;
                            } else {
                                let shifted = (num as i32) + key[key_idx % 4];
                                if shifted >= 0 && shifted < active_dict.len() as i32 {
                                    if let Some(ch) = std::char::from_u32(active_dict[shifted as usize]) {
                                        txt.push(ch);
                                    }
                                } else { txt.push('?'); }
                                key_idx += 1;
                            }
                        }
                        txt
                    } else if pass_id == 10 || pass_id == 11 {
                        // Lexicon or MarkerKey Reconstruction
                        let mode_id = (packed >> 24) & 0xFF;
                        let desc_idx = packed & 0xFFFF;
                        format!("[MATCH_{}]", desc_idx)
                    } else {
                        reconstruct_text(
                            &active_numbers, 
                            &active_dict, 
                            &active_markers, 
                            r.block_id as usize,
                            mode_id,
                            trans_id,
                            perm_id,
                            r.offset
                        )
                    };
                    
                    if r.score > 1000.0 {
                        log::info!("💎 HIGH SCORE HIT: {} | PackedID: {:08X} | Text: {:.50}...", r.score, packed, reconstructed_text);
                    }
                    
                    let patterns = validator.detect_patterns(&reconstructed_text);
                    
                    final_results.push(DeciperResult {
                        block_id: r.block_id as usize,
                        marker_value: 0,
                        offset: r.offset,
                        transformation_id: packed, 
                        score: r.score,
                        text: format!("[{}] {}", pass_name, reconstructed_text), 
                        patterns_found: patterns,
                    });
                }
            }
        }
        staging_buffer.unmap();
                    let current_pass_combs = match pass_id {
                        7 => user_brute_combs,
                        8 => neighborhood_combs,
                        9 => sniper_focus_combs,
                        10 => lexicon_combs,
                        11 => marker_key_combs,
                        _ => total_combs_per_pass,
                    };
                    current_progress += current_pass_combs;
        {
            let mut p = progress.lock().unwrap();
            *p = (current_progress, total_all_passes);
        }
    }
    
    log::info!("✅ All GPU Multiverse-Passes complete.");
    Ok(())
}

// Helper: Reconstruct logic (appended here or kept from previous)
// NOTE: I need to redefine it since I'm overwriting the file
fn reconstruct_text(
    cipher: &[u32],
    declaration: &[u32],
    markers: &[(usize, u32)],
    block_id: usize,
    mode_id: u32,
    trans_id: u32,
    perm_id: u32,
    offset_base: i32,
) -> String {
    // 1. Determine Block Range
    let mut block_start = 0;
    for i in 0..block_id {
        if i < markers.len() {
            block_start = markers[i].0 + 1;
        }
    }
    
    let mut block_end = cipher.len();
    if block_id < markers.len() {
        block_end = markers[block_id].0;
    }
    
    if block_start >= block_end {
        return String::from("");
    }

    // 2. Get Marker Digits
    let marker_val = if block_id > 0 && block_id <= markers.len() {
        markers[block_id - 1].1
    } else {
        1500 
    };
    
    let d1 = (marker_val / 1000) % 10;
    let d2 = (marker_val / 100) % 10;
    let d3 = (marker_val / 10) % 10;
    let d4 = marker_val % 10;
    
    // Permutation Logic
    let digits = match perm_id {
        0 => [d1, d2, d3, d4],
        1 => [d1, d2, d4, d3],
        2 => [d1, d3, d2, d4],
        _ => [d4, d3, d2, d1], 
    };
    
    // 3. Transformation Logic (Base Offset)
    let p1 = digits[0] as i32;
    let p2 = digits[1] as i32;
    let p3 = digits[2] as i32;
    let p4 = digits[3] as i32;

    let trans_offset = match trans_id {
        0 => p1 + p4,
        1 => (p1 - p4).abs(),
        2 => p1 * p4,
        3 => (p1 + p2) - (p3 + p4),
        4 => p1 + p2 + p3 + p4,
        _ => 0, 
    };
    
    // 4. Decipher Loop
    let mut result = String::new();
    let header_seed_sum = 303;
    let header_seed_xor = 71 ^ 194 ^ 38;
    
    let mut key_idx = 0;
    for (i, &cipher_val) in cipher[block_start..block_end].iter().enumerate() {
        let idx_in_block = i as u32;
        let global_idx = block_start as u32 + idx_in_block;
        
        let mut c_val = cipher_val;
        if mode_id == 1 && cipher_val > 1320 {
            result.push(' ');
            key_idx = 0;
            continue;
        }
        if mode_id == 2 && cipher_val > 1320 {
            c_val = cipher_val % declaration.len() as u32;
        }

        let mut final_offset = trans_offset + offset_base - 100;
        
        match mode_id {
            1 => final_offset += digits[key_idx % 4] as i32,
            2 => { /* Continue without extra additive shift for now or as requested */ }
            16 => final_offset += global_idx as i32,
            18 => final_offset += idx_in_block as i32,
            _ => {},
        }
        key_idx += 1;
        
        let shifted = (c_val as i32) + final_offset;
        
        if shifted >= 0 && shifted < declaration.len() as i32 {
            if let Some(c) = std::char::from_u32(declaration[shifted as usize]) {
                result.push(c);
            }
        } else {
            result.push('?');
        }
    }
    
    result
}
