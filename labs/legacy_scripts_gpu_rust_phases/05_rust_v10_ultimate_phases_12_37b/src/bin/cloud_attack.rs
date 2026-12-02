use wgpu::util::DeviceExt;
use bytemuck::{Pod, Zeroable};
use std::time::Instant;
use std::fs;
use std::path::Path;
// use walkdir::WalkDir; // Using fully qualified name in code

#[repr(C)]
#[derive(Copy, Clone, Pod, Zeroable, Debug)]
struct Config {
    cipher_len: u32,
    dict_word_count: u32,
    key_count: u32,
    threshold: f32,
    reset_threshold: u32,
}

#[repr(C)]
#[derive(Copy, Clone, Pod, Zeroable, Debug)]
struct KeyMetadata {
    offset: u32,
    len: u32,
}

#[repr(C)]
#[derive(Copy, Clone, Pod, Zeroable, Debug)]
struct ResultHit {
    score: f32,
    witness_count: u32,
}

async fn run_cloud_attack(threshold_input: f32) {
    println!("Initializing Cloud Attack Engine (Generic)...");
    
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
        label: Some("Cloud Engine"),
        required_features: wgpu::Features::empty(),
        required_limits: wgpu::Limits {
            max_storage_buffer_binding_size: 1024 * 1024 * 1024, // 1GB
            ..Default::default()
        },
    }, None).await.unwrap();

    // 2. Load Common Data (Cipher & Dict)
    // Using Cipher 1
    let cipher_path = "data/cache/beale_cipher1.bin";
    let cipher_bytes = fs::read(cipher_path).expect("Cipher missing");
    let cipher_data: Vec<u32> = cipher_bytes.chunks_exact(4).map(|c| u32::from_le_bytes(c.try_into().unwrap())).collect();
    
    // Using Standard DOI
    let dict_blob = fs::read("data/cache/declaration_of_independence_without_names_blob.bin").expect("Dict Blob missing");
    let dict_offsets_bytes = fs::read("data/cache/declaration_of_independence_without_names_offsets.bin").expect("Dict Offsets missing");
    let dict_offsets: Vec<u32> = dict_offsets_bytes.chunks_exact(4).map(|c| u32::from_le_bytes(c.try_into().unwrap())).collect();
    
    let mut padded_dict_blob = dict_blob.clone();
    while padded_dict_blob.len() % 4 != 0 { padded_dict_blob.push(0); }

    // 3. Prepare Common Buffers
    let b_cipher = device.create_buffer_init(&wgpu::util::BufferInitDescriptor { label: Some("Cipher"), contents: bytemuck::cast_slice(&cipher_data), usage: wgpu::BufferUsages::STORAGE });
    let b_dict_blob = device.create_buffer_init(&wgpu::util::BufferInitDescriptor { label: Some("DictBlob"), contents: &padded_dict_blob, usage: wgpu::BufferUsages::STORAGE });
    let b_dict_off = device.create_buffer_init(&wgpu::util::BufferInitDescriptor { label: Some("DictOff"), contents: bytemuck::cast_slice(&dict_offsets), usage: wgpu::BufferUsages::STORAGE });

    // 4. Pipeline Setup
    let shader_source = std::fs::read_to_string("src/cloud_shader.wgsl").unwrap();
    let shader = device.create_shader_module(wgpu::ShaderModuleDescriptor { label: None, source: wgpu::ShaderSource::Wgsl(shader_source.into()) });
    let pipeline = device.create_compute_pipeline(&wgpu::ComputePipelineDescriptor {
        label: None, layout: None, module: &shader, entry_point: "main", compilation_options: Default::default()
    });
    
    // Binding 0 in group 0 is CONFIG. We create it per key-file loop.
    // So we don't create bg0 here.
    // Binding 0 in group 0 is CONFIG. We need to create it per sweep? Or update it?
    // Let's create it per key-file loop.

    // 5. Iterate Key Files
    let cache_dir = Path::new("data/cache");
    let mut total_keys = 0;
    
    // Use WalkDir to recursively find all files in subdirectories
    for entry in walkdir::WalkDir::new(cache_dir).into_iter().filter_map(|e| e.ok()) {
        let path = entry.path();
        let name = path.file_name().unwrap_or_default().to_str().unwrap_or_default();
        
        if name.ends_with("_keys.bin") {
            println!("Processing Key File: {}", name);
            
            let key_file_bytes = fs::read(&path).unwrap();
            let key_count = u32::from_le_bytes(key_file_bytes[0..4].try_into().unwrap());
            if key_count == 0 { continue; }
            
            let meta_size = (key_count as usize) * 8;
            let meta_bytes = &key_file_bytes[4..4+meta_size];
            let blob_bytes = &key_file_bytes[4+meta_size..];
            
            let mut padded_key_blob = blob_bytes.to_vec();
            while padded_key_blob.len() % 4 != 0 { padded_key_blob.push(0); }
            
            // Upload Config
            let config = Config {
                cipher_len: cipher_data.len() as u32,
                dict_word_count: dict_offsets.len() as u32,
                key_count,
                threshold: threshold_input,
                reset_threshold: 0,
            };
            let b_config = device.create_buffer_init(&wgpu::util::BufferInitDescriptor { label: Some("Config"), contents: bytemuck::bytes_of(&config), usage: wgpu::BufferUsages::UNIFORM });
            
            // Re-create BG0 with new Config
            let bg0_actual = device.create_bind_group(&wgpu::BindGroupDescriptor {
                label: None, layout: &pipeline.get_bind_group_layout(0),
                entries: &[
                    wgpu::BindGroupEntry { binding: 0, resource: b_config.as_entire_binding() },
                    wgpu::BindGroupEntry { binding: 1, resource: b_cipher.as_entire_binding() },
                    wgpu::BindGroupEntry { binding: 2, resource: b_dict_blob.as_entire_binding() },
                    wgpu::BindGroupEntry { binding: 3, resource: b_dict_off.as_entire_binding() },
                ]
            });

            // Upload Keys
            let b_key_meta = device.create_buffer_init(&wgpu::util::BufferInitDescriptor { label: Some("KeyMeta"), contents: meta_bytes, usage: wgpu::BufferUsages::STORAGE });
            let b_key_blob = device.create_buffer_init(&wgpu::util::BufferInitDescriptor { label: Some("KeyBlob"), contents: &padded_key_blob, usage: wgpu::BufferUsages::STORAGE });
            
            let result_size = (key_count as u64) * std::mem::size_of::<ResultHit>() as u64;
            let b_results = device.create_buffer(&wgpu::BufferDescriptor { label: Some("Results"), size: result_size, usage: wgpu::BufferUsages::STORAGE | wgpu::BufferUsages::COPY_SRC, mapped_at_creation: false });

            let bg1 = device.create_bind_group(&wgpu::BindGroupDescriptor {
                label: None, layout: &pipeline.get_bind_group_layout(1),
                entries: &[
                    wgpu::BindGroupEntry { binding: 0, resource: b_key_meta.as_entire_binding() },
                    wgpu::BindGroupEntry { binding: 1, resource: b_key_blob.as_entire_binding() },
                ]
            });
            
            let bg2 = device.create_bind_group(&wgpu::BindGroupDescriptor {
                label: None, layout: &pipeline.get_bind_group_layout(2),
                entries: &[
                    wgpu::BindGroupEntry { binding: 0, resource: b_results.as_entire_binding() },
                ]
            });

            // Dispatch
            let mut encoder = device.create_command_encoder(&wgpu::CommandEncoderDescriptor { label: None });
            {
                let mut cpass = encoder.begin_compute_pass(&wgpu::ComputePassDescriptor::default());
                cpass.set_pipeline(&pipeline);
                cpass.set_bind_group(0, &bg0_actual, &[]);
                cpass.set_bind_group(1, &bg1, &[]);
                cpass.set_bind_group(2, &bg2, &[]);
                let groups = (key_count + 255) / 256;
                cpass.dispatch_workgroups(groups, 1, 1);
            }
            
            let b_staging = device.create_buffer(&wgpu::BufferDescriptor { label: None, size: result_size, usage: wgpu::BufferUsages::MAP_READ | wgpu::BufferUsages::COPY_DST, mapped_at_creation: false });
            encoder.copy_buffer_to_buffer(&b_results, 0, &b_staging, 0, result_size);
            queue.submit(Some(encoder.finish()));
            
            let (tx, rx) = futures_intrusive::channel::shared::oneshot_channel();
            let slice = b_staging.slice(..);
            slice.map_async(wgpu::MapMode::Read, move |v| tx.send(v).unwrap());
            device.poll(wgpu::Maintain::Wait);
            rx.receive().await.unwrap().unwrap();
            
            let data = slice.get_mapped_range();
            let results: &[ResultHit] = bytemuck::cast_slice(&data);
            
            for (i, hit) in results.iter().enumerate() {
                if hit.score > threshold_input {
                    println!("RESULT: File={} KeyIdx={} Score={:.1} Witnesses={}", name, i, hit.score, hit.witness_count);
                }
            }
            
            total_keys += key_count;
        }
    }
    
    println!("Total Keys Scanned: {}", total_keys);
}

fn main() {
    let args: Vec<String> = std::env::args().collect();
    let threshold = if args.len() > 2 {
        args[2].parse::<f32>().unwrap_or(800.0)
    } else {
        800.0
    };
    
    pollster::block_on(run_cloud_attack(threshold));
}
