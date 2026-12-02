use wgpu::util::DeviceExt;
use anyhow::{Result, Context};
use crate::models::{Manifest, Hit, Evidence, AppConfig, BenchmarkStats};
use crate::data_loader::DataLoader;
use crate::database::Database;
use bytemuck::{Pod, Zeroable};
use std::time::Instant;
use chrono::Local;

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
struct ResultHitRaw {
    score: f32,
    witness_count: u32,
}

pub struct GpuEngine {
    device: wgpu::Device,
    queue: wgpu::Queue,
    compute_pipeline: wgpu::ComputePipeline,
    config: AppConfig,
}

impl GpuEngine {
    pub async fn new(config: &AppConfig) -> Result<Self> {
        let instance = wgpu::Instance::new(wgpu::InstanceDescriptor {
            backends: wgpu::Backends::all(),
            ..Default::default()
        });
        let adapter = instance
            .request_adapter(&wgpu::RequestAdapterOptions {
                power_preference: wgpu::PowerPreference::HighPerformance,
                compatible_surface: None,
                force_fallback_adapter: false,
            })
            .await
            .context("Failed to find an appropriate GPU adapter")?;

        let (device, queue) = adapter
            .request_device(
                &wgpu::DeviceDescriptor {
                    label: Some("Beale Ultimate Engine"),
                    required_features: wgpu::Features::empty(),
                    required_limits: wgpu::Limits::default(),
                },
                None,
            )
            .await
            .context("Failed to create wgpu device")?;

        let shader = device.create_shader_module(wgpu::ShaderModuleDescriptor {
            label: Some("Decipher Shader"),
            source: wgpu::ShaderSource::Wgsl(include_str!("shader.wgsl").into()),
        });

        let compute_pipeline = device.create_compute_pipeline(&wgpu::ComputePipelineDescriptor {
            label: Some("Decipher Pipeline"),
            layout: None,
            module: &shader,
            entry_point: "main",
            compilation_options: Default::default(),
        });

        Ok(Self { 
            device, 
            queue, 
            compute_pipeline,
            config: config.clone(),
        })
    }

    pub fn run_sweep(&self, manifest: &Manifest, loader: &DataLoader, db: &mut Database) -> Result<BenchmarkStats> {
        log::info!("Starting Memory-Optimized GPU Sweep...");
        let start_time = Instant::now();
        let mut total_keys_processed = 0u64;
        let mut total_combos = 0u64;
        let mut total_hits = 0u64;

        // Main Loop
        let mut batch_counter = 0;
        let batch_size = self.config.engine.batch_size;
        db.begin_transaction()?;
        
        for cipher_info in &manifest.ciphers {
            let cipher_data = loader.load_cipher(cipher_info)?;
            
            // Upload Cipher Buffer
            let cipher_buf = self.device.create_buffer_init(&wgpu::util::BufferInitDescriptor {
                label: Some(&format!("Cipher {}", cipher_info.id)),
                contents: bytemuck::cast_slice(&cipher_data),
                usage: wgpu::BufferUsages::STORAGE,
            });

            // Iterate Dictionaries (Load on demand to save RAM/VRAM)
            for dict_info in &manifest.dictionaries {
                let blob = loader.load_dict_blob(dict_info)?;
                let offsets = loader.load_dict_offsets(dict_info)?;
                
                // Pad dict blob
                let mut padded_dict_blob = blob.to_vec();
                while padded_dict_blob.len() % 4 != 0 { padded_dict_blob.push(0); }

                let dict_blob_buf = self.device.create_buffer_init(&wgpu::util::BufferInitDescriptor {
                    label: Some(&format!("Dict Blob {}", dict_info.id)),
                    contents: bytemuck::cast_slice(&padded_dict_blob),
                    usage: wgpu::BufferUsages::STORAGE,
                });

                let dict_off_buf = self.device.create_buffer_init(&wgpu::util::BufferInitDescriptor {
                    label: Some(&format!("Dict Offsets {}", dict_info.id)),
                    contents: bytemuck::cast_slice(&offsets),
                    usage: wgpu::BufferUsages::STORAGE,
                });
                
                let dict_word_count = offsets.len() as u32;

                // Iterate Keys
                for key_list_info in &manifest.keys {
                    let key_data = loader.load_key_list(key_list_info)?;
                    if key_data.len() < 4 { continue; }
                    
                    let key_count = u32::from_le_bytes(key_data[0..4].try_into().unwrap());
                    if key_count == 0 { continue; }
                    let meta_size = (key_count * 8) as usize;
                    let meta_bytes = &key_data[4..4 + meta_size];
                    let blob_bytes = &key_data[4 + meta_size..];
                    
                    // Upload Key Buffers
                    let mut padded_key_blob = blob_bytes.to_vec();
                    while padded_key_blob.len() % 4 != 0 { padded_key_blob.push(0); }

                    let key_meta_buf = self.device.create_buffer_init(&wgpu::util::BufferInitDescriptor {
                        label: Some("Key Meta"),
                        contents: meta_bytes,
                        usage: wgpu::BufferUsages::STORAGE,
                    });

                    let key_blob_buf = self.device.create_buffer_init(&wgpu::util::BufferInitDescriptor {
                        label: Some("Key Blob"),
                        contents: bytemuck::cast_slice(&padded_key_blob),
                        usage: wgpu::BufferUsages::STORAGE,
                    });

                    // Execute
                    let hits_in_batch = self.process_batch(
                        &cipher_buf,
                        &dict_blob_buf,
                        &dict_off_buf,
                        &key_meta_buf,
                        &key_blob_buf,
                        cipher_data.len() as u32,
                        dict_word_count,
                        key_count,
                        key_list_info.id.clone(),
                        cipher_info.id.clone(),
                        db
                    )?;
                    
                    total_keys_processed += key_count as u64;
                    total_hits += hits_in_batch as u64;
                    total_combos += key_count as u64; // Keys * 1 Ciphers * 1 Dict setup per loop
                    
                    batch_counter += key_count;
                    if batch_counter >= batch_size {
                        log::info!("Committing batch... (Keys: {})", batch_counter);
                        db.commit_transaction()?;
                        db.begin_transaction()?;
                        batch_counter = 0;
                    }
                }
                // Dictionaries drop here, freeing memory
            }
        }
        
        log::info!("Committing final results to DB...");
        db.commit_transaction()?;
        
        let duration = start_time.elapsed();
        let stats = BenchmarkStats {
            timestamp: Local::now().to_rfc3339(),
            duration_seconds: duration.as_secs_f64(),
            total_keys_processed,
            total_combinations_tested: total_combos, // Actually combos = keys * ciphers loop iterations
            total_hits_found: total_hits,
            throughput_keys_per_sec: total_keys_processed as f64 / duration.as_secs_f64(),
            config: self.config.clone(),
        };
        
        Ok(stats)
    }

    fn process_batch(
        &self,
        cipher_buf: &wgpu::Buffer,
        dict_blob_buf: &wgpu::Buffer,
        dict_off_buf: &wgpu::Buffer,
        key_meta_buf: &wgpu::Buffer,
        key_blob_buf: &wgpu::Buffer,
        cipher_len: u32,
        dict_word_count: u32,
        key_count: u32,
        key_src: String,
        cipher_id: String,
        db: &mut Database
    ) -> Result<usize> {
        let mut hits_count = 0;
        let config = Config {
            cipher_len,
            dict_word_count,
            key_count,
            threshold: self.config.engine.threshold,
            reset_threshold: self.config.engine.reset_threshold,
        };

        let config_buf = self.device.create_buffer_init(&wgpu::util::BufferInitDescriptor {
            label: Some("Config"),
            contents: bytemuck::bytes_of(&config),
            usage: wgpu::BufferUsages::UNIFORM,
        });

        let result_size = (key_count as usize * std::mem::size_of::<ResultHitRaw>()) as u64;
        let result_buf = self.device.create_buffer(&wgpu::BufferDescriptor {
            label: Some("Results"),
            size: result_size,
            usage: wgpu::BufferUsages::STORAGE | wgpu::BufferUsages::COPY_SRC,
            mapped_at_creation: false,
        });

        let bind_group0 = self.device.create_bind_group(&wgpu::BindGroupDescriptor {
            label: Some("BG0"),
            layout: &self.compute_pipeline.get_bind_group_layout(0),
            entries: &[
                wgpu::BindGroupEntry { binding: 0, resource: config_buf.as_entire_binding() },
                wgpu::BindGroupEntry { binding: 1, resource: cipher_buf.as_entire_binding() },
                wgpu::BindGroupEntry { binding: 2, resource: dict_blob_buf.as_entire_binding() },
                wgpu::BindGroupEntry { binding: 3, resource: dict_off_buf.as_entire_binding() },
            ],
        });

        let bind_group1 = self.device.create_bind_group(&wgpu::BindGroupDescriptor {
            label: Some("BG1"),
            layout: &self.compute_pipeline.get_bind_group_layout(1),
            entries: &[
                wgpu::BindGroupEntry { binding: 0, resource: key_meta_buf.as_entire_binding() },
                wgpu::BindGroupEntry { binding: 1, resource: key_blob_buf.as_entire_binding() },
            ],
        });

        let bind_group2 = self.device.create_bind_group(&wgpu::BindGroupDescriptor {
            label: Some("BG2"),
            layout: &self.compute_pipeline.get_bind_group_layout(2),
            entries: &[
                wgpu::BindGroupEntry { binding: 0, resource: result_buf.as_entire_binding() },
            ],
        });

        let mut encoder = self.device.create_command_encoder(&wgpu::CommandEncoderDescriptor { label: None });
        {
            let mut cpass = encoder.begin_compute_pass(&wgpu::ComputePassDescriptor { label: None, timestamp_writes: None });
            cpass.set_pipeline(&self.compute_pipeline);
            cpass.set_bind_group(0, &bind_group0, &[]);
            cpass.set_bind_group(1, &bind_group1, &[]);
            cpass.set_bind_group(2, &bind_group2, &[]);
            cpass.dispatch_workgroups((key_count + 255) / 256, 1, 1);
        }

        let staging_buf = self.device.create_buffer(&wgpu::BufferDescriptor {
            label: Some("Staging"),
            size: result_size,
            usage: wgpu::BufferUsages::MAP_READ | wgpu::BufferUsages::COPY_DST,
            mapped_at_creation: false,
        });
        encoder.copy_buffer_to_buffer(&result_buf, 0, &staging_buf, 0, result_size);
        self.queue.submit(Some(encoder.finish()));

        let slice = staging_buf.slice(..);
        let (tx, rx) = futures_intrusive::channel::shared::oneshot_channel();
        slice.map_async(wgpu::MapMode::Read, move |v| tx.send(v).unwrap());
        self.device.poll(wgpu::Maintain::Wait);

        let hits = pollster::block_on(async {
            let mut count = 0;
            if let Some(Ok(())) = rx.receive().await {
                let data = slice.get_mapped_range();
                let results: &[ResultHitRaw] = bytemuck::cast_slice(&data);
                
                for (idx, hit) in results.iter().enumerate() {
                    if hit.score > config.threshold {
                        // Batch insert handled by Database transaction
                        let h = Hit {
                            key_id: format!("{}:{}", key_src, idx),
                            cipher_block: cipher_id.clone(),
                            algorithm: "V10_ACROSTIC_A1".to_string(), // Tagging the variant
                            score: hit.score,
                            witness_count: hit.witness_count,
                            full_text: "PENDING".to_string(), // Reconstruction deferred
                            evidence: vec![],
                        };
                        db.save_hit(&h).unwrap();
                        count += 1;
                    }
                }
            }
            count
        });

        Ok(hits)

    }
}
