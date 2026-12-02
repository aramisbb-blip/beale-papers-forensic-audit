#!/usr/bin/env python3
"""
Name: gpu_decipher_v3.py
Version: 3.1.2
Description: GPU Decipher module. Sends progress data (total/processed) and handles
             completion signals.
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

    def run(self):
        try:
            ctx = cl.Context([self.device])
            queue = cl.CommandQueue(ctx)
            mf = cl.mem_flags
            
            cipher_g = cl.Buffer(ctx, mf.READ_ONLY | mf.COPY_HOST_PTR, hostbuf=self.cipher)
            book_g = cl.Buffer(ctx, mf.READ_ONLY | mf.COPY_HOST_PTR, hostbuf=self.book)
            p_g = cl.Buffer(ctx, mf.READ_ONLY, size=len(self.cipher)*4) # Max key len * 4? No, key length is small.
            # Wait, k is only k_len long. 
            key_len = len(self.patterns[0]) if self.patterns else 4
            p_g = cl.Buffer(ctx, mf.READ_ONLY, size=key_len * 4)
            
            out_g = cl.Buffer(ctx, mf.WRITE_ONLY, self.cipher.nbytes)
            score_g = cl.Buffer(ctx, mf.WRITE_ONLY, self.cipher.nbytes)
            
            kernel_src = """
            __kernel void vigenere_check(__global const int* c, __global const int* k, 
                                         int k_len, __global const char* b, 
                                         __global char* out, __global int* score) {
                int i = get_global_id(0);
                int idx = c[i] + k[i % k_len];
                char let = (idx >= 0 && idx < 5000) ? b[idx] : 63; 
                out[i] = let;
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
            
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.connect((self.host, self.port))
            
            total_patterns = len(self.patterns)
            processed_count = 0
            matches_count = 0
            v_thresh = (self.config['gpu_settings']['vowel_threshold_pct'] / 100.0) * len(self.cipher)
            
            # Initial Status
            msg = json.dumps({"type": "status", "source": "GPU", "payload": {
                "device_id": self.device_idx, "processed": 0, "total": total_patterns, "status": "Starting"
            }}).encode('utf-8')
            sock.sendall(struct.pack('>I', len(msg)) + msg)

            for i, pattern in enumerate(self.patterns):
                if not self.running: break
                
                p_np = np.array(pattern, dtype=np.int32)
                cl.enqueue_copy(queue, p_g, p_np)
                
                knl(queue, self.cipher.shape, None, cipher_g, p_g, np.int32(len(pattern)), book_g, out_g, score_g)
                
                scores = np.empty(len(self.cipher), dtype=np.int32)
                cl.enqueue_copy(queue, scores, score_g)
                
                v_count = np.sum(scores)
                if v_count >= v_thresh:
                    res_bytes = np.empty(len(self.cipher), dtype=np.uint8)
                    cl.enqueue_copy(queue, res_bytes, out_g)
                    text = res_bytes.tobytes().decode('ascii', 'ignore')
                    
                    payload = {"key": pattern, "text": text, "score": float(v_count)}
                    msg = json.dumps({"type": "candidate", "source": "GPU", "payload": payload}).encode('utf-8')
                    sock.sendall(struct.pack('>I', len(msg)) + msg)
                    matches_count += 1
                
                # Debug output for user feedback in terminal
                if i % 100000 == 0 and i > 0:
                    res_bytes = np.empty(min(30, len(self.cipher)), dtype=np.uint8)
                    cl.enqueue_copy(queue, res_bytes, out_g)
                    sample = res_bytes.tobytes().decode('ascii', 'ignore')
                    # Just to show it's alive in terminal if needed
                    # print(f"GPU {self.device_idx} | Progress: {i}/{total_patterns} | Sample: {sample}...")
                
                processed_count += 1
                if i % 500 == 0:
                    status = {"device_id": self.device_idx, "processed": processed_count, "total": total_patterns, "matches": matches_count, "status": "Running"}
                    msg = json.dumps({"type": "status", "source": "GPU", "payload": status}).encode('utf-8')
                    sock.sendall(struct.pack('>I', len(msg)) + msg)
            
            final_status = {"device_id": self.device_idx, "processed": processed_count, "total": total_patterns, "matches": matches_count, "status": "Completed"}
            msg = json.dumps({"type": "status", "source": "GPU", "payload": final_status}).encode('utf-8')
            sock.sendall(struct.pack('>I', len(msg)) + msg)
            sock.close()
        except Exception as e:
            print(f"GPU Worker {self.device_idx} Error: {e}")
        except Exception as e:
            print(f"GPU Worker Error: {e}")

def main():
    config = load_config()
    gpu_conf = config['gpu_settings']
    bf_conf = config['vigenere_settings']['brute_force_ranges']
    
    # 1. Load Cipher
    cipher_path = config['paths']['cipher_file']
    if not os.path.exists(cipher_path): return
    with open(cipher_path, 'r') as f:
        content = f.read()
        raw = re.sub(r'[^0-9,]', '', content).split(',')
        cipher_list = [int(n) for n in raw if n]
    cipher_np = np.array(cipher_list[:200], dtype=np.int32) # Standard length for BF
    
    # 2. Load Dictionary
    dict_path = config['paths']['dictionary_file']
    import csv
    book = ["?"] * 5000
    words_loaded = 0
    if os.path.exists(dict_path):
        with open(dict_path, 'r') as f:
            reader = csv.DictReader(f)
            for row in reader:
                try:
                    idx_val = row.get('index')
                    if idx_val is None: continue
                    idx = int(idx_val)
                    if idx < 5000:
                        char_val = row.get('word') or row.get('init') or row.get('value')
                        if char_val:
                            book[idx] = char_val[0]
                            words_loaded += 1
                except: continue
    print(f"[GPU Decipher] Loaded {words_loaded} words from dictionary.")
    book_np = np.array(book, dtype='|S1').view(np.uint8)

    # 3. Generate Patterns
    bf_conf = config['vigenere_settings']['brute_force_ranges']
    patterns = []
    if bf_conf['use_custom_list']:
        patterns = [list(p) for p in itertools.product(bf_conf['custom_list'], repeat=bf_conf['key_length'])]
    else:
        r = range(bf_conf['range_start'], bf_conf['range_end'] + 1)
        patterns = [list(p) for p in itertools.product(r, repeat=bf_conf['key_length'])]
    
    total_patterns = len(patterns)
    print(f"[GPU Decipher] Total patterns to test: {total_patterns}")

    platform = cl.get_platforms()[0]
    devices = platform.get_devices()
    dev_ids = gpu_conf.get('devices_to_use', [0])
    
    threads = []
    for i, d_id in enumerate(dev_ids):
        # Split patterns among workers
        chunk_start = i * (total_patterns // len(dev_ids))
        chunk_end = (i + 1) * (total_patterns // len(dev_ids)) if i < len(dev_ids)-1 else total_patterns
        worker_patterns = patterns[chunk_start:chunk_end]
        
        worker = GPUWorker(d_id, devices[d_id], worker_patterns, cipher_np, book_np, config, config['network']['buffer_host'], config['network']['buffer_port'])
        threads.append(worker)
        worker.start()

    for t in threads:
        t.join()

if __name__ == "__main__":
    main()
