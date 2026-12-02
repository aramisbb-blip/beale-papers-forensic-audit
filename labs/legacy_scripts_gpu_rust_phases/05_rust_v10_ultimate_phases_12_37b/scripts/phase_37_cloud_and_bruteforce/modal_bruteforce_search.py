
from pathlib import Path
import modal
import os
import subprocess

# --- 1. Cloud Infrastructure Definitions ---
app = modal.App("beale-bruteforce-search")

# Using a robust NVIDIA-ready image with Vulkan support
image = (
    modal.Image.from_registry("nvidia/opengl:1.2-glvnd-devel-ubuntu22.04", add_python="3.12")
    .apt_install(
        "vulkan-tools", 
        "libvulkan-dev", 
        "build-essential", 
        "curl", 
        "libvulkan1"
    )
    .run_commands("curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh -s -- -y")
    .env({
        "PATH": "/root/.cargo/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin",
        "XDG_RUNTIME_DIR": "/tmp/runtime-root",
        "NVIDIA_DRIVER_CAPABILITIES": "all",
        "NVIDIA_VISIBLE_DEVICES": "all"
    })
    .add_local_dir(str(Path(__file__).resolve().parents[2] / "data"), remote_path="/root/data")
    .add_local_dir(str(Path(__file__).resolve().parents[2] / "src"), remote_path="/root/src")
    .add_local_file(str(Path(__file__).resolve().parents[2] / "Cargo.toml"), remote_path="/root/Cargo.toml")
)

# --- 2. GPU Brute Force Execution ---
@app.function(
    image=image,
    gpu="L40S",
    timeout=10800  # 3 hours max
)
def run_bruteforce_search(threshold=100):
    env = os.environ.copy()
    env["WGPU_BACKEND"] = "all"
    env["NVIDIA_DRIVER_CAPABILITIES"] = "all"
    env["NVIDIA_VISIBLE_DEVICES"] = "all"
    
    print("Environment prepared for L40S brute force attack.")

    # 1. Compile
    print("Compiling Rust Brute Force Engine...")
    subprocess.run(["cargo", "build", "--release", "--bin", "bruteforce_attack"], check=True, cwd="/root")
    
    # 2. Run
    print("Executing Brute Force Attack on NVIDIA L40S...")
    print(f"Target: 1,004,006,004,001 combinations (±500 range, 4-key length)")
    print(f"Threshold: {threshold}")
    
    result = subprocess.run(
        ["/root/target/release/bruteforce_attack", str(threshold)], 
        capture_output=True, 
        text=True,
        cwd="/root",
        env=env
    )
    
    if result.stdout:
        print("--- GPU ENGINE STDOUT ---")
        print(result.stdout)
    if result.stderr:
        print("--- GPU ENGINE STDERR ---")
        print(result.stderr)
            
    hits = []
    for line in (result.stdout or "").splitlines():
        if line.startswith("RESULT:"):
            hits.append(line.replace("RESULT:", "").strip())
            
    print(f"Brute force completed. Found {len(hits)} critical hits.")
    return hits

# --- 3. Local Entrypoint and Result Storage ---
@app.local_entrypoint()
def main(threshold: int = 100):
    print(f"Initiating Modal Brute Force Search (Threshold: {threshold})...")
    results = run_bruteforce_search.remote(threshold)
    
    os.makedirs("results", exist_ok=True)
    out_path = "results/hits_bruteforce_phase37b.txt"
    with open(out_path, "w") as f:
        for hit in results:
            f.write(str(hit) + "\n")
            
    print("-" * 50)
    print(f"BRUTE FORCE SEARCH FINISHED. Leads: {len(results)}")
    print(f"Results saved to: {out_path}")
    print("-" * 50)
