use wgpu::util::DeviceExt;
use bytemuck::{Pod, Zeroable};
use std::fs;
use std::path::Path;

#[repr(C)]
#[derive(Copy, Clone, Pod, Zeroable, Debug)]
struct Config {
    cipher_len: u32,
    dict_word_count: u32,
    total_combinations: u32,
    threshold: f32,
}

#[repr(C)]
#[derive(Copy, Clone, Pod, Zeroable, Debug)]
struct ResultHit {
    score: f32,
    witness_count: u32,
    key_0: i32,
    key_1: i32,
    key_2: i32,
    key_3: i32,
}

async fn run_bruteforce_attack(threshold_input: f32) {
    println!("Initializing Brute Force Attack Engine (Phase 37b)...");
    
    // 1. WGPU Setup
    let instance = wgpu::Instance::new(wgpu::InstanceDescriptor {
        backends: wgpu::Backends::all(),
        ..Default::default()
    });
    
    let adapters = instance.enumerate_adapters(wgpu::Backends::all());
    let adapter = adapters.iter().find(|a| a.get_info().name.to_lowercase().contains("nvidia"))
        .or_else(|| adapters.first())
        .expect("No GPU adapters found");
        
    println!("Selected Adapter: {:?}", adapter.get_info());
    
    let (device, queue) = adapter.request_device(&wgpu::DeviceDescriptor {
        label: Some("Brute Force Engine"),
        required_features: wgpu::Features::empty(),
        required_limits: wgpu::Limits {
            max_storage_buffer_binding_size: 1024 * 1024 * 1024, // 1GB
            ..Default::default()
        },
    }, None).await.unwrap();

    // 2. Load Central Block (218 values)
    let cipher_path = "data/cache/beale_cipher1_central_block.bin";
    let cipher_bytes = fs::read(cipher_path).expect("Central block missing");
    let cipher_data: Vec<u32> = cipher_bytes.chunks_exact(4).map(|c| u32::from_le_bytes(c.try_into().unwrap())).collect();
    
    println!("Central block loaded: {} values", cipher_data.len());
    println!("First 20 values: {:?}", &cipher_data[..20.min(cipher_data.len())]);
    
    // 3. Load Dictionary
    let dict_blob = fs::read("data/cache/declaration_of_independence_without_names_blob.bin").expect("Dict Blob missing");
    let dict_offsets_bytes = fs::read("data/cache/declaration_of_independence_without_names_offsets.bin").expect("Dict Offsets missing");
    let dict_offsets: Vec<u32> = dict_offsets_bytes.chunks_exact(4).map(|c| u32::from_le_bytes(c.try_into().unwrap())).collect();
    
    let mut padded_dict_blob = dict_blob.clone();
    while padded_dict_blob.len() % 4 != 0 { padded_dict_blob.push(0); }

    // 4. Prepare base cipher (first 20 values for key generation)
    let base_cipher: Vec<u32> = cipher_data[..20.min(cipher_data.len())].to_vec();
    let mut padded_base = bytemuck::cast_slice::<u32, u8>(&base_cipher).to_vec();
    while padded_base.len() < 80 { padded_base.push(0); } // Ensure 20 u32s

    // 5. Calculate total combinations
    let total_combinations: u64 = 1001u64.pow(4); // 1,004,006,004,001
    println!("Total combinations to test: {}", total_combinations);
    
    // 6. Process in batches (GPU memory limit: 256MB max buffer)
    // ResultHit = 24 bytes, so 10M results = 240MB (safe)
    let batch_size: u32 = 10_000_000; // 10M per batch
    let num_batches = ((total_combinations + batch_size as u64 - 1) / batch_size as u64) as u32;
    
    println!("Processing in {} batches of {} combinations each", num_batches, batch_size);

    // 7. Create buffers (reusable)
    let b_cipher = device.create_buffer_init(&wgpu::util::BufferInitDescriptor { 
        label: Some("Cipher"), 
        contents: bytemuck::cast_slice(&cipher_data), 
        usage: wgpu::BufferUsages::STORAGE 
    });
    
    let b_dict_blob = device.create_buffer_init(&wgpu::util::BufferInitDescriptor { 
        label: Some("DictBlob"), 
        contents: &padded_dict_blob, 
        usage: wgpu::BufferUsages::STORAGE 
    });
    
    let b_dict_off = device.create_buffer_init(&wgpu::util::BufferInitDescriptor { 
        label: Some("DictOff"), 
        contents: bytemuck::cast_slice(&dict_offsets), 
        usage: wgpu::BufferUsages::STORAGE 
    });
    
    let b_base_cipher = device.create_buffer_init(&wgpu::util::BufferInitDescriptor {
        label: Some("BaseCipher"),
        contents: &padded_base,
        usage: wgpu::BufferUsages::STORAGE
    });

    // 8. Load shader and create explicit pipeline layout
    let shader_source = std::fs::read_to_string("src/bruteforce_shader.wgsl").unwrap();
    let shader = device.create_shader_module(wgpu::ShaderModuleDescriptor { 
        label: None, 
        source: wgpu::ShaderSource::Wgsl(shader_source.into()) 
    });
    
    // Create explicit bind group layouts
    let bg_layout_0 = device.create_bind_group_layout(&wgpu::BindGroupLayoutDescriptor {
        label: Some("BG Layout 0"),
        entries: &[
            wgpu::BindGroupLayoutEntry {
                binding: 0,
                visibility: wgpu::ShaderStages::COMPUTE,
                ty: wgpu::BindingType::Buffer {
                    ty: wgpu::BufferBindingType::Uniform,
                    has_dynamic_offset: false,
                    min_binding_size: None,
                },
                count: None,
            },
            wgpu::BindGroupLayoutEntry {
                binding: 1,
                visibility: wgpu::ShaderStages::COMPUTE,
                ty: wgpu::BindingType::Buffer {
                    ty: wgpu::BufferBindingType::Storage { read_only: true },
                    has_dynamic_offset: false,
                    min_binding_size: None,
                },
                count: None,
            },
            wgpu::BindGroupLayoutEntry {
                binding: 2,
                visibility: wgpu::ShaderStages::COMPUTE,
                ty: wgpu::BindingType::Buffer {
                    ty: wgpu::BufferBindingType::Storage { read_only: true },
                    has_dynamic_offset: false,
                    min_binding_size: None,
                },
                count: None,
            },
            wgpu::BindGroupLayoutEntry {
                binding: 3,
                visibility: wgpu::ShaderStages::COMPUTE,
                ty: wgpu::BindingType::Buffer {
                    ty: wgpu::BufferBindingType::Storage { read_only: true },
                    has_dynamic_offset: false,
                    min_binding_size: None,
                },
                count: None,
            },
        ],
    });
    
    let bg_layout_1 = device.create_bind_group_layout(&wgpu::BindGroupLayoutDescriptor {
        label: Some("BG Layout 1"),
        entries: &[
            wgpu::BindGroupLayoutEntry {
                binding: 0,
                visibility: wgpu::ShaderStages::COMPUTE,
                ty: wgpu::BindingType::Buffer {
                    ty: wgpu::BufferBindingType::Storage { read_only: false },
                    has_dynamic_offset: false,
                    min_binding_size: None,
                },
                count: None,
            },
        ],
    });
    
    let pipeline_layout = device.create_pipeline_layout(&wgpu::PipelineLayoutDescriptor {
        label: Some("Pipeline Layout"),
        bind_group_layouts: &[&bg_layout_0, &bg_layout_1],
        push_constant_ranges: &[],
    });
    
    let pipeline = device.create_compute_pipeline(&wgpu::ComputePipelineDescriptor {
        label: None, 
        layout: Some(&pipeline_layout), 
        module: &shader, 
        entry_point: "main", 
        compilation_options: Default::default()
    });

    // 9. Process batches
    let mut all_hits: Vec<(f32, i32, i32, i32, i32)> = Vec::new();
    
    for batch_idx in 0..num_batches {
        let start_idx = batch_idx as u64 * batch_size as u64;
        let end_idx = ((batch_idx + 1) as u64 * batch_size as u64).min(total_combinations);
        let current_batch_size = (end_idx - start_idx) as u32;
        
        if batch_idx % 10 == 0 {
            println!("Processing batch {}/{} (combinations {} to {})", 
                     batch_idx + 1, num_batches, start_idx, end_idx);
        }
        
        // Create config for this batch
        let config = Config {
            cipher_len: cipher_data.len() as u32,
            dict_word_count: dict_offsets.len() as u32,
            total_combinations: current_batch_size,
            threshold: threshold_input,
        };
        
        let b_config = device.create_buffer_init(&wgpu::util::BufferInitDescriptor { 
            label: Some("Config"), 
            contents: bytemuck::bytes_of(&config), 
            usage: wgpu::BufferUsages::UNIFORM 
        });
        
        // Create results buffer
        let result_size = (current_batch_size as u64) * std::mem::size_of::<ResultHit>() as u64;
        let b_results = device.create_buffer(&wgpu::BufferDescriptor { 
            label: Some("Results"), 
            size: result_size, 
            usage: wgpu::BufferUsages::STORAGE | wgpu::BufferUsages::COPY_SRC, 
            mapped_at_creation: false 
        });
        
        // Create bind groups
        let bg0 = device.create_bind_group(&wgpu::BindGroupDescriptor {
            label: None, 
            layout: &bg_layout_0,
            entries: &[
                wgpu::BindGroupEntry { binding: 0, resource: b_config.as_entire_binding() },
                wgpu::BindGroupEntry { binding: 1, resource: b_cipher.as_entire_binding() },
                wgpu::BindGroupEntry { binding: 2, resource: b_dict_blob.as_entire_binding() },
                wgpu::BindGroupEntry { binding: 3, resource: b_dict_off.as_entire_binding() },
            ]
        });
        
        let bg1 = device.create_bind_group(&wgpu::BindGroupDescriptor {
            label: None, 
            layout: &bg_layout_1,
            entries: &[
                wgpu::BindGroupEntry { binding: 0, resource: b_results.as_entire_binding() },
            ]
        });
        
        // Dispatch
        let mut encoder = device.create_command_encoder(&wgpu::CommandEncoderDescriptor { label: None });
        {
            let mut cpass = encoder.begin_compute_pass(&wgpu::ComputePassDescriptor::default());
            cpass.set_pipeline(&pipeline);
            cpass.set_bind_group(0, &bg0, &[]);
            cpass.set_bind_group(1, &bg1, &[]);
            let groups = (current_batch_size + 255) / 256;
            cpass.dispatch_workgroups(groups, 1, 1);
        }
        
        let b_staging = device.create_buffer(&wgpu::BufferDescriptor { 
            label: None, 
            size: result_size, 
            usage: wgpu::BufferUsages::MAP_READ | wgpu::BufferUsages::COPY_DST, 
            mapped_at_creation: false 
        });
        
        encoder.copy_buffer_to_buffer(&b_results, 0, &b_staging, 0, result_size);
        queue.submit(Some(encoder.finish()));
        
        let (tx, rx) = futures_intrusive::channel::shared::oneshot_channel();
        let slice = b_staging.slice(..);
        slice.map_async(wgpu::MapMode::Read, move |v| tx.send(v).unwrap());
        device.poll(wgpu::Maintain::Wait);
        rx.receive().await.unwrap().unwrap();
        
        let data = slice.get_mapped_range();
        let results: &[ResultHit] = bytemuck::cast_slice(&data);
        
        // Collect hits above threshold
        for hit in results.iter() {
            if hit.score > threshold_input {
                all_hits.push((hit.score, hit.key_0, hit.key_1, hit.key_2, hit.key_3));
            }
        }
        
        drop(data);
        b_staging.unmap();
    }
    
    // 10. Report results
    println!("\n=== BRUTE FORCE ATTACK COMPLETE ===");
    println!("Total hits above threshold {}: {}", threshold_input, all_hits.len());
    
    if !all_hits.is_empty() {
        all_hits.sort_by(|a, b| b.0.partial_cmp(&a.0).unwrap());
        println!("\nTop 20 candidates:");
        for (i, (score, k0, k1, k2, k3)) in all_hits.iter().take(20).enumerate() {
            println!("RESULT: Rank={} Score={:.1} Key=[{}, {}, {}, {}]", 
                     i + 1, score, k0, k1, k2, k3);
        }
    }
}

fn main() {
    let args: Vec<String> = std::env::args().collect();
    let threshold = if args.len() > 1 {
        args[1].parse::<f32>().unwrap_or(100.0)
    } else {
        100.0
    };
    
    pollster::block_on(run_bruteforce_attack(threshold));
}
