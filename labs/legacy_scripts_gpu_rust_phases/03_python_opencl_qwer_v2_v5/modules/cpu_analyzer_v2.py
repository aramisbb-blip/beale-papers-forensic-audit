#!/usr/bin/env python3
"""
Name: cpu_analyzer_v2.py
Version: 2.0.0
Description: Post-processing module. Fetches candidates from Buffer and scores them based on English keyword presence.
"""

import socket
import json
import time
import struct
from shared import load_config

class Analyzer:
    def __init__(self):
        self.config = load_config()
        self.host = self.config['network']['buffer_host']
        self.port = self.config['network']['buffer_port']
        # Keywords from config (hardcoded fallback if missing, but we assume config has them or we use a set)
        self.keywords = {"the", "and", "that", "have", "for", "with", "you", "this", "gold", "silver", "beale", "treasure", "buried"}
        self.running = True

    def connect_buffer(self):
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.connect((self.host, self.port))
        return s

    def send_request(self, sock, req):
        msg = json.dumps(req).encode('utf-8')
        sock.sendall(struct.pack('>I', len(msg)) + msg)

    def recv_response(self, sock):
        header = sock.recv(4)
        if not header: return None
        length = struct.unpack('>I', header)[0]
        data = b''
        while len(data) < length:
            packet = sock.recv(length - len(data))
            if not packet: break
            data += packet
        return json.loads(data.decode('utf-8'))

    def analyze(self, text):
        # ROI Analysis
        text_lower = text.lower()
        score = 0
        found = []
        for k in self.keywords:
            if k in text_lower:
                score += 1
                found.append(k)
        return score, found

    def run(self):
        print(f"[Analyzer v2.0.0] Connecting to {self.host}:{self.port}")
        processed_count = 0
        
        while self.running:
            try:
                sock = self.connect_buffer()
                
                # 1. Ask for job
                self.send_request(sock, {"type": "get_job", "source": "Analyzer"})
                resp = self.recv_response(sock)
                
                if resp and resp['type'] == 'job':
                    cand = resp['payload']
                    score, keywords = self.analyze(cand['text'])
                    
                    if score > 0:
                        print(f"[HIT] Score: {score} | Keywords: {keywords} | Key: {cand['key']}")
                        # We could send this back to buffer as a "Confirmed Result" if needed
                    
                    processed_count += 1
                else:
                    time.sleep(1) # Wait if no jobs
                
                # 2. Update Status
                if processed_count % 10 == 0:
                    self.send_request(sock, {
                        "type": "status", 
                        "source": "Analyzer", 
                        "payload": {"status": "Active", "processed": processed_count}
                    })

                sock.close()
                
            except ConnectionRefusedError:
                print("Buffer not reachable. Retrying...")
                time.sleep(5)
            except Exception as e:
                print(f"Analyzer Error: {e}")
                time.sleep(1)

if __name__ == "__main__":
    Analyzer().run()
