#!/usr/bin/env python3
"""
Name: web_server_v2.py
Version: 2.0.0
Description: Web Interface Server. Serves the Dashboard and proxies Buffer status to the frontend.
"""

import http.server
import socketserver
import json
import socket
import struct
import os
from shared import load_config

CONFIG = load_config()
BUFFER_HOST = CONFIG['network']['buffer_host']
BUFFER_PORT = CONFIG['network']['buffer_port']
WEB_PORT = CONFIG['network']['web_port']

class RequestHandler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/api/stats':
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            
            # Fetch from Buffer
            try:
                s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                s.connect((BUFFER_HOST, BUFFER_PORT))
                req = json.dumps({"type": "get_state", "source": "Web"}).encode('utf-8')
                s.sendall(struct.pack('>I', len(req)) + req)
                
                # Recv
                header = s.recv(4)
                if header:
                    length = struct.unpack('>I', header)[0]
                    data = b''
                    while len(data) < length:
                        packet = s.recv(length - len(data))
                        if not packet: break
                        data += packet
                    state = json.loads(data.decode('utf-8'))
                    self.wfile.write(json.dumps(state['payload']).encode('utf-8'))
                s.close()
            except Exception as e:
                self.wfile.write(json.dumps({"error": str(e)}).encode('utf-8'))
                
        else:
            # Serve Static Files from 'web' dir
            # Adjust path to serve from correct root
            if self.path == '/':
                self.path = '/templates/index.html'
            return http.server.SimpleHTTPRequestHandler.do_GET(self)

    def log_message(self, format, *args):
        # Override to suppress terminal logs for every request
        pass

def run():
    # Change dir to 03_python_opencl_qwer_v2_v5/web so relative paths work (or handle inside handler)
    os.chdir(os.path.join(os.path.dirname(__file__), "..", "web"))
    
    socketserver.TCPServer.allow_reuse_address = True
    with socketserver.TCPServer(("", WEB_PORT), RequestHandler) as httpd:
        # print(f"[Web Server v2.0.0] Serving at port {WEB_PORT}")
        httpd.serve_forever()

if __name__ == "__main__":
    run()
