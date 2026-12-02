#!/usr/bin/env python3
"""
Name: cpu_analyzer_v3.py
Version: 3.1.3
Description: High-performance analyzer with word position tracking and multi-instance support.
"""

import socket
import json
import time
import struct
import os
import csv
import re
from datetime import datetime
from shared import load_config

class Analyzer:
    def __init__(self):
        self.config = load_config()
        self.host = self.config['network']['buffer_host']
        self.port = self.config['network']['buffer_port']
        self.out_dir = self.config['paths'].get('output_dir', 'results/')
        os.makedirs(self.out_dir, exist_ok=True)
        
        self.results_file = os.path.join(self.out_dir, f"hits_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{os.getpid()}.csv")
        self.init_csv()
        
        # Load keywords from config
        self.keywords = set(self.config.get('analyzer_settings', {}).get('keywords', [
            "gold", "silver", "beale", "treasure", "buried"
        ]))
        self.running = True

    def init_csv(self):
        with open(self.results_file, 'w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(['timestamp', 'key', 'score', 'words_found', 'word_positions', 'text'])

    def connect_buffer(self):
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(5)
        s.connect((self.host, self.port))
        return s

    def analyze(self, text):
        text_lower = text.lower()
        found_data = {}
        total_score = 0
        for k in self.keywords:
            # Find all occurrences of the keyword
            positions = [m.start() for m in re.finditer(re.escape(k), text_lower)]
            if positions:
                found_data[k] = positions
                total_score += len(positions)
        return total_score, found_data

    def run(self):
        processed = 0
        print(f"[Analyzer] Monitoring for results... Results will be saved to {self.results_file}")
        
        while self.running:
            try:
                sock = self.connect_buffer()
                
                # Report presence immediately
                msg = json.dumps({
                    "type": "status", "source": "Analyzer", 
                    "payload": {"analyzer_id": os.getpid(), "processed": processed, "active_count": 1}
                }).encode('utf-8')
                sock.sendall(struct.pack('>I', len(msg)) + msg)

                # Fetch Job
                req = json.dumps({"type": "get_job", "source": "Analyzer"}).encode('utf-8')
                sock.sendall(struct.pack('>I', len(req)) + req)
                
                header = sock.recv(4)
                if not header: 
                    sock.close()
                    continue
                length = struct.unpack('>I', header)[0]
                resp_data = b''
                while len(resp_data) < length:
                    packet = sock.recv(length - len(resp_data))
                    if not packet: break
                    resp_data += packet
                
                resp = json.loads(resp_data.decode('utf-8'))
                
                if resp['type'] == 'job':
                    cand = resp['payload']
                    score, word_map = self.analyze(cand['text'])
                    
                    if score > 0:
                        words = list(word_map.keys())
                        pos_str = "|".join([f"{w}:{','.join(map(str, p))}" for w, p in word_map.items()])
                        print(f"\n[PROMISING RESULT] Key: {cand['key']} | Score: {score} | Words: {words}")
                        
                        with open(self.results_file, 'a', newline='') as f:
                            csv.writer(f).writerow([
                                datetime.now().isoformat(), cand['key'], score, "|".join(words), pos_str, cand['text']
                            ])
                        
                        report = json.dumps({
                            "type": "analysis_result", "source": "Analyzer", "payload": {"found_words": words}
                        }).encode('utf-8')
                        sock.sendall(struct.pack('>I', len(report)) + report)
                    
                    processed += 1
                else:
                    status = resp.get('status')
                    if status == "SHUTDOWN":
                        print("[Analyzer] Tasks completed. Self-terminating.")
                        self.running = False
                    else:
                        time.sleep(1)
                
                sock.close()
                
            except Exception as e:
                print(f"[Analyzer Error] {e}")
                time.sleep(2)

if __name__ == "__main__":
    Analyzer().run()
