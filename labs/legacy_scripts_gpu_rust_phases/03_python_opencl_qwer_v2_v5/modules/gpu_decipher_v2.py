#!/usr/bin/env python3
"""
Name: gpu_decipher_v2.py
Version: 2.0.0
Description: GPU-accelerated Vigenere breaker using PyOpenCL.
             Connects to Buffer Server to send candidates.
"""

import sys
import socket
import json
import time
import struct
import threading
import itertools
import numpy as np
import re
import os
from shared import load_config

# OpenCL Setup
os.environ['PYOPENCL_NO_CACHE'] = '1'
os.environ['PYOPENCL_COMPILER_OUTPUT'] = '0'

try:
    import pyopencl as cl
except ImportError:
    print("Error: pyopencl not installed.")
    sys.exit(1)

class GPUWorker(threading.Thread):
    def __init__(self, device_idx, device, patterns, cipher_data, book_data, config, host, port):
        super().__init__()
        self.device_idx = device_idx
        self.device = device
        self.patterns = patterns
        self.cipher = cipher_data
        self.book = book_data
        self.config = config
        self.host = host
        self.port = port
        self.running = True
        
    def diff_ms(self, start):
        return int((time.time() - start) * 1000)

    def run(self):
        try:
            ctx = cl.Context([self.device])
            queue = cl.CommandQueue(ctx)
            mf = cl.mem_flags
            
            # Prepare Memory
            cipher_g = cl.Buffer(ctx, mf.READ_ONLY | mf.COPY_HOST_PTR, hostbuf=self.cipher)
            book_g = cl.Buffer(ctx, mf.READ_ONLY | mf.COPY_HOST_PTR, hostbuf=self.book)
            out_g = cl.Buffer(ctx, mf.WRITE_ONLY, self.cipher.nbytes)
            score_g = cl.Buffer(ctx, mf.WRITE_ONLY, self.cipher.nbytes)
            
            kernel_src = """
            __kernel void vigenere_check(__global const int* c, __global const int* k, 
                                         int k_len, __global const char* b, 
                                         __global char* out, __global int* score) {
                int i = get_global_id(0);
                int idx = c[i] + k[i % k_len];
                // Handle negative/positive wrapping if book doesn't cover it? 
                // Original script assumed index is valid or checked bounds in python, 
                // but here we just clamp or ensure book is large enough.
                // Original used: char let = (idx >= 0 && idx < 5000) ? b[idx] : 63;
                
                char let = (idx >= 0 && idx < 5000) ? b[idx] : 63; 
                out[i] = let;
                
                // Vowels check (a, e, i, o, u, A, E, I, O, U)
                if (let == 97 || let == 101 || let == 105 || let == 111 || let == 117 || 
                    let == 65 || let == 69 || let == 73 || let == 79 || let == 85) {
                    score[i] = 1;
                } else {
                    score[i] = 0;
                }
            }
            """
            prg = cl.Program(ctx, kernel_src).build()
            knl = cl.Kernel(prg, "vigenere_check")
            
            # Connect to Buffer
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.connect((self.host, self.port))
            
            total_patterns = len(self.patterns)
            processed_count = 0
            matches_count = 0
            
            v_thresh_pct = self.config['gpu_settings']['vowel_threshold_pct']
            v_thresh = (v_thresh_pct / 100.0) * len(self.cipher)
            
            for i, pattern in enumerate(self.patterns):
                if not self.running: break
                
                p_np = np.array(pattern, dtype=np.int32)
                p_g = cl.Buffer(ctx, mf.READ_ONLY | mf.COPY_HOST_PTR, hostbuf=p_np)
                
                knl(queue, self.cipher.shape, None, cipher_g, p_g, np.int32(len(pattern)), book_g, out_g, score_g)
                
                # Check score (sum of vowels)
                # We can do reduction on GPU for speed, but for simplicity read back score array
                scores = np.empty(len(self.cipher), dtype=np.int32)
                cl.enqueue_copy(queue, scores, score_g)
                
                if np.sum(scores) >= v_thresh:
                    # Retrieve Text
                    res_bytes = np.empty(len(self.cipher), dtype=np.uint8) # or char
                    cl.enqueue_copy(queue, res_bytes, out_g)
                    text = res_bytes.tobytes().decode('ascii', 'ignore')
                    
                    # Create Payload
                    payload = {
                        "key": pattern,
                        "text": text,
                        "score": float(np.sum(scores))
                    }
                    msg = json.dumps({"type": "candidate", "source": "GPU", "payload": payload}).encode('utf-8')
                    sock.sendall(struct.pack('>I', len(msg)) + msg)
                    matches_count += 1
                
                processed_count += 1
                
                # Send Heartbeat/Status every N iterations
                if i % 100 == 0:
                    status = {
                        "device_id": self.device_idx,
                        "processed": processed_count,
                        "total": total_patterns,
                        "matches": matches_count,
                        "status": "Running"
                    }
                    msg = json.dumps({"type": "status", "source": "GPU", "payload": status}).encode('utf-8')
                    try:
                        sock.sendall(struct.pack('>I', len(msg)) + msg)
                    except BrokenPipeError:
                        break # Reconnect or exit
            
            # Final Status
            status = {"device_id": self.device_idx, "processed": processed_count, "matches": matches_count, "status": "Completed"}
            msg = json.dumps({"type": "status", "source": "GPU", "payload": status}).encode('utf-8')
            sock.sendall(struct.pack('>I', len(msg)) + msg)
            sock.close()
            
        except Exception as e:
            print(f"GPU Worker {self.device_idx} Error: {e}")
            # Try valid attempt to notify buffer
            try:
                err_msg = json.dumps({"type": "status", "source": "GPU", "payload": {"device_id": self.device_idx, "status": "Error"}}).encode("utf-8")
                sock.sendall(struct.pack('>I', len(err_msg)) + err_msg)
            except:
                pass

def main():
    config = load_config()
    gpu_conf = config['gpu_settings']
    bf_conf = config['vigenere_settings']['brute_force_ranges']
    
    # Load Data
    cipher_path = config['paths']['cipher_file']
    dict_path = config['paths']['dictionary_file']
    
    # 1. Load Cipher
    if not os.path.exists(cipher_path):
        print(f"Cipher file not found: {cipher_path}")
        return
    with open(cipher_path, 'r') as f:
        content = f.read()
        raw = re.sub(r'[^0-9,]', '', content).split(',')
        cipher_list = [int(n) for n in raw if n]
    # For testing, grab first 200 ints just like old config implies or full?
    # Old config: target_ranges [{"start_pos": 1, "length": 200}]
    # We will just take the first 500 for speed in demo or full.
    # User said "generic decipher attempt". Let's use full or similar to old.
    cipher_np = np.array(cipher_list[:500], dtype=np.int32)
    
    # 2. Load Dictionary
    import csv
    book = ["?"] * 5000
    if os.path.exists(dict_path):
        with open(dict_path, 'r') as f:
            reader = csv.DictReader(f)
            for row in reader:
                try:
                    idx = int(row['index'])
                    if idx < 5000:
                        w = row['value'] if 'value' in row else row['word'] # Handle v1/v2 naming
                        book[idx] = w[0] if w else '?'
                except: pass
    book_np = np.array(book, dtype='|S1').view(np.uint8)

    # 3. Generate Patterns
    if bf_conf['use_custom_list']:
        pool = bf_conf['custom_list']
        patterns = [list(p) for p in itertools.product(pool, repeat=bf_conf['key_length'])]
    else:
        r = range(bf_conf['range_start'], bf_conf['range_end'] + 1)
        patterns = [list(p) for p in itertools.product(r, repeat=bf_conf['key_length'])]
    
    print(f"[GPU Decipher v2.0.0] Generated {len(patterns)} keys.")

    # 4. Init GPU Workers
    platform = cl.get_platforms()[0]
    devices = platform.get_devices()
    requested_ids = gpu_conf['devices_to_use']
    
    threads = []
    
    # Distribute work
    chunk_size = len(patterns) // len(requested_ids)
    
    for i, dev_id in enumerate(requested_ids):
        if dev_id >= len(devices):
            print(f"Device ID {dev_id} not found.")
            continue
            
        start = i * chunk_size
        end = (i + 1) * chunk_size if i < len(requested_ids) - 1 else len(patterns)
        worker_patterns = patterns[start:end]
        
        worker = GPUWorker(dev_id, devices[dev_id], worker_patterns, 
                           cipher_np, book_np, config, 
                           config['network']['buffer_host'], 
                           config['network']['buffer_port'])
        threads.append(worker)
        worker.start()
        print(f"Started Worker for GPU {dev_id}")

    for t in threads:
        t.join()
        
    print("All GPU tasks completed.")

if __name__ == "__main__":
    main()
