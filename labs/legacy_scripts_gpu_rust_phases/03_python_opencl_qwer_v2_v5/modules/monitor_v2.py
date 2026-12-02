#!/usr/bin/env python3
"""
Name: monitor_v2.py
Version: 2.0.0
Description: System monitor. Collects GPU temperature and load data and sends it to the Buffer.
"""

import socket
import json
import time
import struct
import subprocess
import random
from shared import load_config

class Monitor:
    def __init__(self):
        self.config = load_config()
        self.host = self.config['network']['buffer_host']
        self.port = self.config['network']['buffer_port']
        self.running = True

    def get_gpu_stats(self):
        try:
            # Attempt to use rocm-smi via JSON output if available
            # rocm-smi --showtemp --showuse --json
            result = subprocess.run(['rocm-smi', '--showtemp', '--showuse', '--json'], 
                                  capture_output=True, text=True, timeout=2)
            if result.returncode == 0:
                data = json.loads(result.stdout)
                # Parse specific rocm-smi json format (it varies, so we wrap in try)
                # For safety in this demo, we might fallback to mock if parsing fails
                return data
        except:
            pass
        
        # Fallback / Mock data for demonstration if driver interaction fails
        return {
            "card0": {"temp": f"{random.randint(45, 75)}c", "usage": f"{random.randint(10, 100)}%"}
        }

    def run(self):
    # print(f"[Monitor v2.0.0] Reporting to {self.host}:{self.port}")
        
        while self.running:
            try:
                stats = self.get_gpu_stats()
                
                s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                s.connect((self.host, self.port))
                
                msg = json.dumps({
                    "type": "status",
                    "source": "Monitor",
                    "payload": stats
                }).encode('utf-8')
                
                s.sendall(struct.pack('>I', len(msg)) + msg)
                s.close()
                
                time.sleep(2) # Update every 2 seconds
                
            except Exception as e:
                # print(f"Monitor link error: {e}")
                time.sleep(5)

if __name__ == "__main__":
    Monitor().run()
