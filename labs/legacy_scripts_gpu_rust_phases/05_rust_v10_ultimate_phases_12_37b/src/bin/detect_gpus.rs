use wgpu;

async fn run() {
    let instance = wgpu::Instance::default();
    println!("Detecting GPUs...");
    
    let adapters = instance.enumerate_adapters(wgpu::Backends::all());
    
    if adapters.is_empty() {
        println!("No GPUs found!");
        return;
    }

    println!("Found {} adapters:", adapters.len());
    for (i, adapter) in adapters.iter().enumerate() {
        let info = adapter.get_info();
        println!("Adapter {}:", i);
        println!("  Name: {}", info.name);
        println!("  Vendor: {:?}", info.vendor);
        println!("  Device: {:?}", info.device);
        println!("  Backend: {:?}", info.backend);
        println!("  Driver: {}", info.driver);
        println!("  Type: {:?}", info.device_type);
    }
}

fn main() {
    pollster::block_on(run());
}
