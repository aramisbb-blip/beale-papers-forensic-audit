import socket, json, zlib, struct, os, sys, time, curses, csv, re
from datetime import datetime

class CPUAnalyzer:
    def __init__(self, config_path):
        with open(config_path, 'r') as f:
            self.config = json.load(f)
        
        self.version = "7.5.0 - Dynamic Match"
        # Normalize to lowercase for consistent comparisons
        self.keywords = sorted(list(set([k.lower() for k in self.config['cpu_analyzer']['keywords']])))
        self.folder = "final_results"
        self.master_csv = f"{self.folder}/master_results.csv"
        self.terminate_on_shutdown = self.config['cpu_analyzer'].get('terminate_on_shutdown', True)
        
        if not os.path.exists(self.folder): os.makedirs(self.folder)
        self.init_master_csv()
        
        self.metrics = {
            "received": 0, "positive": 0, "non_positive": 0, 
            "conn_failures": 0, "start_time": datetime.now(),
            "keyword_counts": {} # Populated dynamically only when matches occur
        }
        self.logs = []
        self.scroll_pos = 0
        self.pad = None 

    def init_master_csv(self):
        if not os.path.exists(self.master_csv):
            with open(self.master_csv, 'w', newline='') as f:
                writer = csv.writer(f)
                writer.writerow(["TIMESTAMP", "KEY USED", "KEYWORDS", "POS", "DATA"])

    def add_log(self, message):
        ts = datetime.now().strftime("%H:%M:%S")
        self.logs.append(f"[{ts}] {message}")
        if len(self.logs) > 30: self.logs.pop(0)

    def save_match(self, data_pkg, matches_found):
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        text_content = data_pkg['text'].replace("\n", " ").replace("\r", "")
        # Offset can now be a list [X, Y, Z]; convert to a clean string
        key_used = str(data_pkg['offset']).replace(" ", "")
        kw_str = "|".join([m[0] for m in matches_found])
        pos_str = "|".join([str(m[1]) for m in matches_found])
        
        try:
            with open(self.master_csv, 'a', newline='') as f:
                writer = csv.writer(f)
                writer.writerow([ts, key_used, kw_str, pos_str, text_content])
        except: pass

    def draw_static_ui(self, stdscr):
        h, w = stdscr.getmaxyx()
        stdscr.erase()
        stdscr.box()
        title = f" BEALE ANALYZER {self.version} "
        stdscr.addstr(0, (w - len(title)) // 2, title, curses.A_BOLD)
        
        stdscr.addstr(2, 4, "--- GLOBAL METRICS ---", curses.A_UNDERLINE)
        stdscr.addstr(10, 4, "--- SYSTEM LOG ---", curses.A_UNDERLINE)
        # Label for dynamic list
        stdscr.addstr(2, w // 2 + 2, "--- ACTIVE MATCHES ONLY ---", curses.A_UNDERLINE)
        stdscr.refresh()

    def update_dynamic_ui(self, stdscr):
        h, w = stdscr.getmaxyx()
        col_w = w // 2
        
        # Global metrics
        stdscr.addstr(4, 4, f"Packets Received: {self.metrics['received']:<10}")
        stdscr.addstr(5, 4, f"Positive Matches: {self.metrics['positive']:<10}", curses.color_pair(1))
        stdscr.addstr(6, 4, f"Conn Failures:    {self.metrics['conn_failures']:<10}", curses.color_pair(2))
        stdscr.addstr(7, 4, f"Running since:    {str(datetime.now()-self.metrics['start_time']).split('.')[0]}")

        # System logs
        for i, log in enumerate(self.logs[-10:]):
            if 12 + i < h - 1:
                stdscr.addstr(12 + i, 4, log[:col_w-6].ljust(col_w-6))

        # Dynamic keywords panel (count > 0 only)
        active_keywords = [(k, v) for k, v in self.metrics['keyword_counts'].items() if v > 0]
        active_keywords.sort(key=lambda x: x[1], reverse=True) # Sort by frequency

        visible_rows = h - 6
        # Re-initialize Pad if new matches appear
        self.pad = curses.newpad(max(len(active_keywords) + 1, 100), col_w - 5)
        
        for i, (kw, cnt) in enumerate(active_keywords):
            try:
                self.pad.addstr(i, 0, f"{kw.upper()[:15]:<15}: {cnt:<5}", curses.color_pair(1))
            except: pass

        max_scroll = max(0, len(active_keywords) - visible_rows)
        self.scroll_pos = max(0, min(self.scroll_pos, max_scroll))
        
        try:
            self.pad.refresh(self.scroll_pos, 0, 4, col_w + 2, 4 + visible_rows, w - 4)
        except: pass
        
        stdscr.refresh()

    def recv_exact(self, sock, n):
        data = b''
        while len(data) < n:
            chunk = sock.recv(n - len(data))
            if not chunk: return None
            data += chunk
        return data

    def start_curses(self, stdscr):
        curses.start_color()
        curses.init_pair(1, curses.COLOR_GREEN, curses.COLOR_BLACK)
        curses.init_pair(2, curses.COLOR_RED, curses.COLOR_BLACK)
        curses.curs_set(0)
        stdscr.nodelay(True)
        stdscr.keypad(True)
        
        self.draw_static_ui(stdscr)
        
        while True:
            try:
                sock = socket.socket()
                sock.settimeout(5)
                sock.connect((self.config['network']['buffer_ip'], self.config['network']['analyzer_port']))
                self.add_log("Connected to Buffer.")
                
                while True:
                    ch = stdscr.getch()
                    if ch == curses.KEY_UP: self.scroll_pos -= 1
                    elif ch == curses.KEY_DOWN: self.scroll_pos += 1
                    elif ch == ord('q'): return

                    self.update_dynamic_ui(stdscr)
                    
                    sock.sendall(b"GET")
                    header = self.recv_exact(sock, 4)
                    if not header: break

                    if header == b"DATA":
                        size_raw = self.recv_exact(sock, 4)
                        size = struct.unpack('>I', size_raw)[0]
                        payload = self.recv_exact(sock, size)
                        self.metrics['received'] += 1
                        
                        data_pkg = json.loads(zlib.decompress(payload).decode('utf-8'))
                        # Force lowercase for search while preserving original text for saving
                        text_to_search = data_pkg['text'].lower()
                        
                        matches = []
                        # Optimized search: run regex only if the word is present
                        for kw in self.keywords:
                            if kw in text_to_search:
                                for m in re.finditer(re.escape(kw), text_to_search):
                                    matches.append((kw, m.start()))
                                    self.metrics['keyword_counts'][kw] = self.metrics['keyword_counts'].get(kw, 0) + 1
                        
                        if matches:
                            self.metrics['positive'] += 1
                            self.save_match(data_pkg, matches)
                            self.add_log(f"Match found: {matches[0][0].upper()}")
                    
                    elif header == b"EMPT":
                        self.recv_exact(sock, 1) 
                        time.sleep(0.1)
                    
                    elif header == b"SHUT":
                        if self.terminate_on_shutdown: return
                        self.add_log("Task Complete.")
                        while True: 
                            if stdscr.getch() == ord('q'): return
                            time.sleep(0.5)

            except Exception as e:
                self.metrics['conn_failures'] += 1
                self.add_log(f"Error: {str(e)[:20]}")
                time.sleep(2)

    def start(self):
        curses.wrapper(self.start_curses)

if __name__ == "__main__":
    if len(sys.argv) > 1:
        CPUAnalyzer(sys.argv[1]).start()
    else:
        print("Usage: python analyzer.py config.json")
