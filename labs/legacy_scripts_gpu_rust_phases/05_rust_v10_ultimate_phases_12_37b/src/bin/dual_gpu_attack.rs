use wgpu::util::DeviceExt;
use bytemuck::{Pod, Zeroable};
use std::fs::{OpenOptions, File};
use std::io::{Read, Write};
use std::time::{Instant, Duration};
use tokio::sync::mpsc;

#[repr(C)]
#[derive(Copy, Clone, Pod, Zeroable)]
struct Config {
    dict_len: u32,
    threshold: u32,
    k0: i32,
    k1: i32,
    k2: i32,
}

#[repr(C)]
#[derive(Copy, Clone, Pod, Zeroable, Debug)]
struct ResultItem {
    score: u32,
    k_v: [i32; 5],
}

struct ScoreMessage {
    score: u32,
    k0: i32,
    k1: i32,
    k2: i32,
    k_v: [i32; 5],
}

fn digit_sum(n: u32) -> i32 {
    let mut s = 0;
    let mut cur = n;
    while cur > 0 { s += (cur % 10) as i32; cur /= 10; }
    s
}

fn load_high_score() -> u32 {
    let path = "results/high_score_phase36.txt";
    if let Ok(mut file) = File::open(path) {
        let mut contents = String::new();
        if file.read_to_string(&mut contents).is_ok() {
            if let Some(line) = contents.lines().next() {
                if let Some(score_part) = line.split('|').next() {
                    if let Some(score_str) = score_part.split(':').last() {
                        return score_str.trim().parse().unwrap_or(0);
                    }
                }
            }
        }
    }
    0
}

fn load_checkpoint(idx: usize) -> Option<(i32, i32, i32)> {
    let path = format!("results/checkpoint_phase36_gpu_{}.txt", idx);
    let mut file = File::open(&path).ok()?;
    let mut contents = String::new();
    file.read_to_string(&mut contents).ok()?;
    let parts: Vec<i32> = contents.trim().split(',').filter_map(|s| s.parse().ok()).collect();
    if parts.len() == 3 { Some((parts[0], parts[1], parts[2])) } else { None }
}

fn save_checkpoint(idx: usize, k0: i32, k1: i32, k2: i32) {
    let _ = std::fs::create_dir_all("results");
    let path = format!("results/checkpoint_phase36_gpu_{}.txt", idx);
    let mut file = File::create(&path).unwrap();
    write!(file, "{},{},{}", k0, k1, k2).unwrap();
}

async fn run_gpu(adapter_idx: usize, k0_range: Vec<i32>, throttle: bool, tx: mpsc::UnboundedSender<ScoreMessage>) {
    let instance = wgpu::Instance::default();
    let adapters = instance.enumerate_adapters(wgpu::Backends::all());
    if adapter_idx >= adapters.len() || (adapter_idx == 2 && adapters[adapter_idx].get_info().device_type == wgpu::DeviceType::Cpu) { return; }
    let adapter = &adapters[adapter_idx];
    println!("GPU {} [{}]: Starting Phase 36 (Acrostics)", adapter_idx, adapter.get_info().name);
    
    let (device, queue) = adapter.request_device(&wgpu::DeviceDescriptor::default(), None).await.unwrap();

    let cipher_str = std::fs::read_to_string("data/curated/beale_cipher1.txt").expect("C1 missing");
    let cipher: Vec<u32> = cipher_str.trim().split(',').map(|s| s.parse().unwrap()).collect();
    let doi_str = std::fs::read_to_string("data/dictionaries/doi_no_apostrophe_with_names.txt").expect("DOI missing");
    let doi_first_letters: Vec<u32> = doi_str.lines().filter(|l| !l.trim().is_empty()).map(|l| (l.trim().to_lowercase().chars().next().unwrap_or(' ') as u32) - 97).collect();
    let dict_len = doi_first_letters.len() as u32;

    let ms_1780 = digit_sum(1780);
    let ms_1701 = digit_sum(1701);
    let ms_1629 = digit_sum(1629);
    let ms_2018 = digit_sum(2018);
    let ms_2160 = digit_sum(2160);
    let ms_1431 = digit_sum(1431);
    let ms_1706 = digit_sum(1706);
    let ms_2906 = digit_sum(2906);

    let mut base_values = [0i32; 218];
    let mut l_map = [0u32; 218];
    let mut r_map = [0u32; 218];
    for i in 0..218 {
        let ci = 172 + i; let li = i % 170; let ri = 392 + (i % 128);
        let l_ms = if li <= 2 { ms_1701 } else if li <= 7 { ms_1629 } else if li <= 32 { ms_2018 } else { ms_2160 };
        let r_ms = if ri <= 441 { ms_1431 } else if ri <= 453 { ms_1706 } else if ri <= 494 { ms_2906 } else { 0 };
        base_values[i] = (cipher[ci] as i32 - ms_1780) - (cipher[ri] as i32 - r_ms) + (cipher[li] as i32 - l_ms);
        l_map[i] = if li <= 2 { 0 } else if li <= 7 { 1 } else if li <= 32 { 2 } else { 3 };
        r_map[i] = if ri <= 441 { 4 } else if ri <= 453 { 5 } else if ri <= 494 { 6 } else { 7 };
    }

    let b_base = device.create_buffer_init(&wgpu::util::BufferInitDescriptor { label: None, contents: bytemuck::cast_slice(&base_values), usage: wgpu::BufferUsages::STORAGE });
    let b_lmap = device.create_buffer_init(&wgpu::util::BufferInitDescriptor { label: None, contents: bytemuck::cast_slice(&l_map), usage: wgpu::BufferUsages::STORAGE });
    let b_rmap = device.create_buffer_init(&wgpu::util::BufferInitDescriptor { label: None, contents: bytemuck::cast_slice(&r_map), usage: wgpu::BufferUsages::STORAGE });
    let b_letters = device.create_buffer_init(&wgpu::util::BufferInitDescriptor { label: None, contents: bytemuck::cast_slice(&doi_first_letters), usage: wgpu::BufferUsages::STORAGE });
    
    let shader_source = std::fs::read_to_string("src/dual_gpu_shader.wgsl").expect("Shader missing");
    let shader = device.create_shader_module(wgpu::ShaderModuleDescriptor { label: None, source: wgpu::ShaderSource::Wgsl(shader_source.into()) });
    let pipeline = device.create_compute_pipeline(&wgpu::ComputePipelineDescriptor { label: None, layout: None, module: &shader, entry_point: "main_phase36", compilation_options: Default::default() });

    let checkpoint = load_checkpoint(adapter_idx);
    let (mut start_idx_k0, mut start_idx_k1) = (0, -26);
    if let Some((c_k0, c_k1, _)) = checkpoint {
        if let Some(pos) = k0_range.iter().position(|&x| x == c_k0) {
            println!("GPU {}: Resuming Phase 36 at k0={}, k1={}", adapter_idx, c_k0, c_k1);
            start_idx_k0 = pos; start_idx_k1 = c_k1;
        }
    }

    for i_k0 in start_idx_k0..k0_range.len() {
        let k0 = k0_range[i_k0];
        let k1_range = if i_k0 == start_idx_k0 { start_idx_k1..=26 } else { -26..=26 };
        for k1 in k1_range {
            let loop_start = Instant::now();
            for k2 in -26..=26 {
                let config = Config { dict_len, threshold: 12, k0, k1, k2 };
                let b_config = device.create_buffer_init(&wgpu::util::BufferInitDescriptor { label: None, contents: bytemuck::bytes_of(&config), usage: wgpu::BufferUsages::UNIFORM });
                let b_res = device.create_buffer(&wgpu::BufferDescriptor { label: None, size: 24000, usage: wgpu::BufferUsages::STORAGE | wgpu::BufferUsages::COPY_SRC, mapped_at_creation: false });
                let b_cnt = device.create_buffer(&wgpu::BufferDescriptor { label: None, size: 4, usage: wgpu::BufferUsages::STORAGE | wgpu::BufferUsages::COPY_SRC | wgpu::BufferUsages::COPY_DST, mapped_at_creation: false });
                queue.write_buffer(&b_cnt, 0, bytemuck::bytes_of(&0u32));

                let bg0 = device.create_bind_group(&wgpu::BindGroupDescriptor { layout: &pipeline.get_bind_group_layout(0), entries: &[
                    wgpu::BindGroupEntry { binding: 0, resource: b_config.as_entire_binding() },
                    wgpu::BindGroupEntry { binding: 1, resource: b_base.as_entire_binding() },
                    wgpu::BindGroupEntry { binding: 2, resource: b_lmap.as_entire_binding() },
                    wgpu::BindGroupEntry { binding: 3, resource: b_rmap.as_entire_binding() },
                ], label: None });
                let bg1 = device.create_bind_group(&wgpu::BindGroupDescriptor { layout: &pipeline.get_bind_group_layout(1), entries: &[wgpu::BindGroupEntry { binding: 0, resource: b_letters.as_entire_binding() }], label: None });
                let bg2 = device.create_bind_group(&wgpu::BindGroupDescriptor { layout: &pipeline.get_bind_group_layout(2), entries: &[
                    wgpu::BindGroupEntry { binding: 0, resource: b_res.as_entire_binding() },
                    wgpu::BindGroupEntry { binding: 1, resource: b_cnt.as_entire_binding() },
                ], label: None });

                let mut enc = device.create_command_encoder(&wgpu::CommandEncoderDescriptor::default());
                {
                    let mut cp = enc.begin_compute_pass(&wgpu::ComputePassDescriptor::default());
                    cp.set_pipeline(&pipeline);
                    cp.set_bind_group(0, &bg0, &[]);
                    cp.set_bind_group(1, &bg1, &[]);
                    cp.set_bind_group(2, &bg2, &[]);
                    cp.dispatch_workgroups((148877 + 255) / 256, 1, 1);
                }
                
                let b_cnt_staging = device.create_buffer(&wgpu::BufferDescriptor { label: None, size: 4, usage: wgpu::BufferUsages::MAP_READ | wgpu::BufferUsages::COPY_DST, mapped_at_creation: false });
                let b_res_staging = device.create_buffer(&wgpu::BufferDescriptor { label: None, size: 24000, usage: wgpu::BufferUsages::MAP_READ | wgpu::BufferUsages::COPY_DST, mapped_at_creation: false });
                enc.copy_buffer_to_buffer(&b_cnt, 0, &b_cnt_staging, 0, 4);
                enc.copy_buffer_to_buffer(&b_res, 0, &b_res_staging, 0, 24000);
                queue.submit(Some(enc.finish()));
                
                let slice = b_cnt_staging.slice(..);
                let (itx, irx) = futures_intrusive::channel::shared::oneshot_channel();
                slice.map_async(wgpu::MapMode::Read, move |v| itx.send(v).unwrap());
                device.poll(wgpu::Maintain::Wait);
                
                if let Some(Ok(())) = irx.receive().await {
                    let count = {
                        let count_raw = slice.get_mapped_range();
                        let c = u32::from_ne_bytes(count_raw[..4].try_into().unwrap());
                        c
                    };
                    b_cnt_staging.unmap();
                    
                    if count > 0 {
                        let slice2 = b_res_staging.slice(..);
                        let (itx2, irx2) = futures_intrusive::channel::shared::oneshot_channel();
                        slice2.map_async(wgpu::MapMode::Read, move |v| itx2.send(v).unwrap());
                        device.poll(wgpu::Maintain::Wait);
                        if let Some(Ok(())) = irx2.receive().await {
                            {
                                let data = slice2.get_mapped_range();
                                let results: &[ResultItem] = bytemuck::cast_slice(&data);
                                for i in 0..(count as usize).min(1000) {
                                    let r = results[i];
                                    let _ = tx.send(ScoreMessage { score: r.score, k0, k1, k2, k_v: r.k_v });

                                    if r.score >= 12 {
                                        let mut file = OpenOptions::new().append(true).create(true).open("results/hits_phase36.txt").expect("Could not open hits file");
                                        let line = format!("Score: {} | Key: [{},{},{},{},{},{},{},{}]\n", r.score, k0, k1, k2, r.k_v[0], r.k_v[1], r.k_v[2], r.k_v[3], r.k_v[4]);
                                        file.write_all(line.as_bytes()).unwrap();
                                    }
                                }
                            }
                            b_res_staging.unmap();
                        }
                    }
                }
                if throttle { tokio::time::sleep(Duration::from_millis(15)).await; }
            }
            save_checkpoint(adapter_idx, k0, k1, 26);
            println!("GPU {}: k0={}, k1={} - {:.2}s", adapter_idx, k0, k1, loop_start.elapsed().as_secs_f64());
            if throttle { tokio::time::sleep(Duration::from_millis(50)).await; }
        }
    }
}

async fn high_score_observer(mut rx: mpsc::UnboundedReceiver<ScoreMessage>) {
    let mut current_max = load_high_score();
    if current_max > 0 {
        println!("--- Initialized High Score from disk: {} points ---", current_max);
    }
    
    while let Some(msg) = rx.recv().await {
        if msg.score > current_max {
            current_max = msg.score;
            let mut h_file = File::create("results/high_score_phase36.txt").unwrap();
            let content = format!("Final Score: {} | Key: [{},{},{},{},{},{},{},{}]", 
                current_max, msg.k0, msg.k1, msg.k2, msg.k_v[0], msg.k_v[1], msg.k_v[2], msg.k_v[3], msg.k_v[4]);
            h_file.write_all(content.as_bytes()).unwrap();
            println!("*** ACROSTIC RECORD: {} points ***", current_max);
        }
    }
}

#[tokio::main]
async fn main() {
    let _ = std::fs::create_dir_all("results");
    let (tx, rx) = mpsc::unbounded_channel();

    println!("--- PHASE 36: ACROSTIC ATTACK (PRODUCER-CONSUMER MODE) ---");
    
    let observer = tokio::spawn(high_score_observer(rx));
    
    let g0 = tokio::spawn(run_gpu(0, (-26..0).collect(), true, tx.clone()));
    let g1 = tokio::spawn(run_gpu(1, (0..=26).collect(), false, tx.clone()));
    
    let _ = tokio::join!(g0, g1);
    drop(tx);
    let _ = observer.await;
}
