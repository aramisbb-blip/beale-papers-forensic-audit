#!/usr/bin/env python3
"""
Name: gpu_decipher_v4.py
Version: 4.4.0
Description: Advanced GPU Decipher using BSRAA. Configurable terminal logging.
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

try:
    import pyopencl as cl
except ImportError:
    print("Error: pyopencl not installed.")
    sys.exit(1)

class GPUWorker(threading.Thread):
    def __init__(self, device_idx, device, patterns, global_total, cipher_data, book_data, config, host, port):
        super().__init__()
        self.device_idx = device_idx
        self.device = device
        self.patterns = patterns
        self.global_total = global_total
        self.cipher = cipher_data
        self.book = book_data
        self.config = config
        self.host = host
        self.port = port
        self.running = True
        self.arch = config['beale_architecture']

    def run(self):
        try:
            ctx = cl.Context([self.device])
            queue = cl.CommandQueue(ctx)
            mf = cl.mem_flags
            
            cipher_g = cl.Buffer(ctx, mf.READ_ONLY | mf.COPY_HOST_PTR, hostbuf=self.cipher)
            book_g = cl.Buffer(ctx, mf.READ_ONLY | mf.COPY_HOST_PTR, hostbuf=self.book)
            
            key_len = self.config['vigenere_settings']['brute_force_ranges']['key_length']
            p_g = cl.Buffer(ctx, mf.READ_ONLY, size=key_len * 4)
            out_g = cl.Buffer(ctx, mf.WRITE_ONLY, self.cipher.nbytes)
            score_g = cl.Buffer(ctx, mf.WRITE_ONLY, self.cipher.nbytes)
            
            # Since kernels are parallel, they don't naturally know "previous" state.
            # We pre-calculate the key-offset for each cipher position.
            marker_threshold = self.arch['marker_threshold']
            offsets = np.zeros(len(self.cipher), dtype=np.int32)
            current_offset = 0
            for i in range(len(self.cipher)):
                if self.cipher[i] > marker_threshold:
                    current_offset = i + 1 # Next char starts key at 0
                    offsets[i] = -1 # Special case for marker itself
                else:
                    offsets[i] = (i - current_offset)
            
            offsets_g = cl.Buffer(ctx, mf.READ_ONLY | mf.COPY_HOST_PTR, hostbuf=offsets)

            # Updated Kernel with pre-calculated offsets for BSRAA
            kernel_src = """
            __kernel void beale_segmented_vigenere(
                __global const int* cipher, 
                __global const int* key, 
                int k_len, 
                __global const int* offsets,
                __global const char* book, 
                __global char* out, 
                __global int* score) 
            {
                int i = get_global_id(0);
                int off = offsets[i];
                
                char let;
                if (off == -1) {
                    let = 42; // Mark as * in text
                } else {
                    int k_val = key[off % k_len];
                    int idx = cipher[i] + k_val;
                    let = (idx >= 0 && idx < 5000) ? book[idx] : 63; 
                }
                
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
            knl = cl.Kernel(prg, "beale_segmented_vigenere")
            
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.connect((self.host, self.port))
            
            num_devs = len(self.config['gpu_settings'].get('devices_to_use', [0]))
            worker_total = self.global_total // num_devs
            
            processed_count = 0
            matches_count = 0
            v_thresh = (self.config['gpu_settings']['vowel_threshold_pct'] / 100.0) * len(self.cipher)
            
            # Initial Status
            msg = json.dumps({"type": "status", "source": "GPU", "payload": {
                "device_id": self.device_idx, "processed": 0, "total": worker_total, "status": "Starting BSRAA"
            }}).encode('utf-8')
            sock.sendall(struct.pack('>I', len(msg)) + msg)

            for pattern in self.patterns:
                if not self.running: break
                
                p_np = np.array(pattern, dtype=np.int32)
                cl.enqueue_copy(queue, p_g, p_np)
                
                knl(queue, self.cipher.shape, None, cipher_g, p_g, np.int32(key_len), offsets_g, book_g, out_g, score_g)
                
                scores = np.empty(len(self.cipher), dtype=np.int32)
                cl.enqueue_copy(queue, scores, score_g)
                
                v_count = np.sum(scores)
                if v_count >= v_thresh:
                    res_bytes = np.empty(len(self.cipher), dtype=np.uint8)
                    cl.enqueue_copy(queue, res_bytes, out_g)
                    text = res_bytes.tobytes().decode('ascii', 'ignore')
                    
                    # Segment markers for the Analyzer
                    segments = []
                    last_m = 0
                    for m_idx in range(len(offsets)):
                        if offsets[m_idx] == -1:
                            segments.append(text[last_m:m_idx])
                            last_m = m_idx + 1
                    segments.append(text[last_m:])
                    
                    payload = {
                        "key": pattern, 
                        "text": text, 
                        "segments": segments,
                        "score": float(v_count),
                        "architecture": "BSRAA"
                    }
                    msg = json.dumps({"type": "candidate", "source": "GPU", "payload": payload}).encode('utf-8')
                    sock.sendall(struct.pack('>I', len(msg)) + msg)
                    matches_count += 1
                
                processed_count += 1
                if processed_count % 500 == 0:
                    status = {"device_id": self.device_idx, "processed": processed_count, "total": worker_total, "matches": matches_count, "status": "Running V4"}
                    msg = json.dumps({"type": "status", "source": "GPU", "payload": status}).encode('utf-8')
                    sock.sendall(struct.pack('>I', len(msg)) + msg)
            
            final_status = {"device_id": self.device_idx, "processed": processed_count, "total": worker_total, "matches": matches_count, "status": "Completed V4"}
            msg = json.dumps({"type": "status", "source": "GPU", "payload": final_status}).encode('utf-8')
            sock.sendall(struct.pack('>I', len(msg)) + msg)
            sock.close()
            
        except Exception as e:
            print(f"GPU Worker {self.device_idx} Error: {e}")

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
    cipher_np = np.array(cipher_list, dtype=np.int32) 
    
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
                    idx_str = row.get('index')
                    if idx_str:
                        idx = int(idx_str)
                        if idx < 5000:
                            char_val = row.get('word') or row.get('init') or row.get('value')
                            if char_val:
                                book[idx] = char_val[0]
                                words_loaded += 1
                except: continue
    log_conf = config.get('beale_architecture', {}).get('terminal_logging', {})
    if log_conf.get('show_gpu_progress', True):
        print(f"[GPU Decipher V4] Loaded {words_loaded} words.")
    book_np = np.array(book, dtype='|S1').view(np.uint8)

    # 3. Handle Pattern Logic memory-efficiently
    if bf_conf.get('use_custom_list'):
        base_list = bf_conf['custom_list']
    else:
        base_list = list(range(bf_conf['range_start'], bf_conf['range_end'] + 1))
    
    key_len = bf_conf['key_length']
    total_patterns = len(base_list) ** key_len
    if log_conf.get('show_gpu_progress', True):
        print(f"[GPU Decipher V4] Total Patterns: {total_patterns:,} | System: BSRAA")

    platform = cl.get_platforms()[0]
    devices = platform.get_devices()
    dev_ids = gpu_conf.get('devices_to_use', [0])
    
    threads = []
    from itertools import islice, product
    for i, d_id in enumerate(dev_ids):
        chunk_size = total_patterns // len(dev_ids)
        start = i * chunk_size
        end = (i + 1) * chunk_size if i < len(dev_ids)-1 else total_patterns
        
        # Generator for this worker's chunk
        worker_gen = islice(product(base_list, repeat=key_len), start, end)
        
        worker = GPUWorker(d_id, devices[d_id], worker_gen, total_patterns, cipher_np, book_np, config, config['network']['buffer_host'], config['network']['buffer_port'])
        threads.append(worker)
        worker.start()

    for t in threads: t.join()

if __name__ == "__main__":
    main()
