import sys, os, socket, json, numpy as np, zlib, struct, time, threading, itertools, re
import warnings
import curses
from datetime import datetime

# --- OPENCL & WARNINGS SILENCE ---
os.environ['PYOPENCL_NO_CACHE'] = '1'
os.environ['PYOPENCL_COMPILER_OUTPUT'] = '0'
warnings.filterwarnings("ignore")

import pyopencl as cl

class VigenereGPUWorker(threading.Thread):
    def __init__(self, device_id, patterns, cipher_segment, book_chars, config, stats_callback):
        super().__init__()
        self.device_id = device_id
        self.patterns = patterns
        self.cipher_segment = cipher_segment
        self.book_chars = book_chars
        self.config = config
        self.stats_callback = stats_callback

    def run(self):
        try:
            platforms = cl.get_platforms()
            devs = platforms[0].get_devices()
            ctx = cl.Context(devices=[devs[self.device_id]])
            queue = cl.CommandQueue(ctx)
            mf = cl.mem_flags
            
            c_g = cl.Buffer(ctx, mf.READ_ONLY | mf.COPY_HOST_PTR, hostbuf=self.cipher_segment)
            b_g = cl.Buffer(ctx, mf.READ_ONLY | mf.COPY_HOST_PTR, hostbuf=self.book_chars)
            t_g = cl.Buffer(ctx, mf.WRITE_ONLY, self.cipher_segment.nbytes)
            s_g = cl.Buffer(ctx, mf.WRITE_ONLY, self.cipher_segment.nbytes)

            kernel_str = """
            __kernel void vigenere_filter(__global const int* c, __global const int* k, 
                                         int k_len, __global const char* b, 
                                         __global char* out, __global int* vowel_map) {
                int i = get_global_id(0);
                int idx = c[i] + k[i % k_len];
                char let = (idx >= 0 && idx < 5000) ? b[idx] : 63; 
                out[i] = let;
                vowel_map[i] = (let == 97 || let == 101 || let == 105 || let == 111 || let == 117 || 
                                let == 65 || let == 69 || let == 73 || let == 79 || let == 85) ? 1 : 0;
            }
            """
            
            prg = cl.Program(ctx, kernel_str).build()
            knl = cl.Kernel(prg, "vigenere_filter")
            self.stats_callback(self.device_id, "status", "Processing")

            sock = socket.socket()
            sock.connect((self.config['network']['buffer_ip'], self.config['network']['producer_port']))
            v_thresh = (self.config['gpu_settings']['vowel_threshold_pct'] / 100.0) * len(self.cipher_segment)

            for idx, pattern in enumerate(self.patterns):
                pattern_np = np.array(pattern, dtype=np.int32)
                k_g = cl.Buffer(ctx, mf.READ_ONLY | mf.COPY_HOST_PTR, hostbuf=pattern_np)
                
                knl(queue, self.cipher_segment.shape, None, c_g, k_g, np.int32(len(pattern)), b_g, t_g, s_g)
                
                vmap_res = np.empty(len(self.cipher_segment), dtype=np.int32)
                cl.enqueue_copy(queue, vmap_res, s_g)
                
                if np.sum(vmap_res) >= v_thresh:
                    res_txt = np.empty(len(self.cipher_segment), dtype=np.uint8)
                    cl.enqueue_copy(queue, res_txt, t_g)
                    res_h = [int(self.cipher_segment[j] + pattern[j % len(pattern)]) for j in range(len(self.cipher_segment))]
                    
                    pkg = json.dumps({
                        "offset": pattern, 
                        "text": res_txt.tobytes().decode('ascii', 'ignore'), 
                        "data": res_h
                    }).encode('utf-8')
                    payload = zlib.compress(pkg)
                    sock.sendall(struct.pack('>I', len(payload)) + payload)
                    self.stats_callback(self.device_id, "matches", 1)

                if idx % 100 == 0:
                    self.stats_callback(self.device_id, "processed", 100)

            sock.close()
            self.stats_callback(self.device_id, "status", "Completed")

        except Exception as e:
            self.stats_callback(self.device_id, "status", f"ERR: {str(e)[:15]}")

class GPUInterface:
    def __init__(self, config):
        self.config = config
        self.version = f"{config.get('system_id', 'V8.3.1')} (STRUCT)"
        self.start_time = datetime.now()
        self.gpu_stats = {}
        self.logs = []
        self.lock = threading.Lock()

    def update_stats(self, dev_id, key, value):
        with self.lock:
            if dev_id not in self.gpu_stats:
                self.gpu_stats[dev_id] = {"status": "Starting", "processed": 0, "matches": 0}
            if key == "status": self.gpu_stats[dev_id][key] = value
            else: self.gpu_stats[dev_id][key] += value

    def add_log(self, msg):
        ts = datetime.now().strftime("%H:%M:%S")
        self.logs.append(f"[{ts}] {msg}")
        if len(self.logs) > 20: self.logs.pop(0)

    def draw_ui(self, stdscr):
        curses.start_color()
        curses.init_pair(1, curses.COLOR_GREEN, curses.COLOR_BLACK)
        curses.curs_set(0)
        stdscr.nodelay(True)
        while True:
            stdscr.clear()
            h, w = stdscr.getmaxyx()
            stdscr.box()
            
            title = f" {self.version} - STRUCTURAL KEY GEN "
            stdscr.addstr(0, (w - len(title)) // 2, title, curses.A_BOLD | curses.A_REVERSE)

            for i, (dev_id, s) in enumerate(self.gpu_stats.items()):
                stdscr.addstr(2 + i, 4, f"GPU Device [{dev_id}]: {s['status']} | Processed: {s['processed']} | Hits: {s['matches']}")

            stdscr.addstr(h-8, 2, " ENGINE LOG ")
            for i, log in enumerate(self.logs[-6:]):
                if h-7+i < h-1:
                    stdscr.addstr(h-7+i, 4, log[:w-8])

            stdscr.refresh()
            time.sleep(1)
            if self.gpu_stats and all(s['status'] == "Completed" for s in self.gpu_stats.values()):
                break

def main():
    if len(sys.argv) < 2: return
    with open(sys.argv[1], 'r') as f: config = json.load(f)
    
    # --- VALIDATION BLOCK ---
    bf_cfg = config['vigenere_settings']['brute_force']
    base_key = bf_cfg.get('base_key', [])
    num_map = bf_cfg.get('numbers', {})
    
    missing_vars = [var for var in base_key if var not in num_map]
    
    if missing_vars:
        print("\n" + "="*50)
        print(" CONFIGURATION ERROR: MISSING VARIABLES ")
        print("="*50)
        print(f"The following variables in 'base_key' have no defined list in 'numbers':")
        for m in missing_vars:
            print(f" -> Missing: '{m}'")
        print("\nPlease update your config.json and try again.")
        print("="*50 + "\n")
        sys.exit(1)
    # -------------------------

    # 1. Load Cipher
    with open(config['cipher_settings']['file'], 'r') as f:
        content = f.read()
        raw = re.sub(r'[^0-9,]', '', content).split(',')
        full_cipher = [int(n) for n in raw if n]
    
    t_cfg = config['cipher_settings']['target_ranges'][0]
    target_np = np.array(full_cipher[t_cfg['start_pos']:t_cfg['start_pos']+t_cfg['length']], dtype=np.int32)
    
    # 2. Load Book (Dictionary)
    book = ["?"] * 5000
    import csv
    with open(config['dictionary_settings']['file'], 'r') as f:
        for row in csv.DictReader(f):
            idx = int(row[config['dictionary_settings']['index_col']])
            if idx < 5000:
                w = row[config['dictionary_settings']['word_col']]
                book[idx] = w[0] 
    book_np = np.array(book, dtype='|S1').view(np.uint8)

    # 3. STRUCTURAL PATTERN GENERATION
    pools = [num_map[var] for var in base_key]
    patterns = [list(p) for p in itertools.product(*pools)]
    
    interface = GPUInterface(config)
    interface.add_log(f"Structural mode: {len(patterns)} keys generated from {base_key}")
    
    devs_ids = config['gpu_settings']['devices_to_use']
    chunk = len(patterns) // len(devs_ids) if len(devs_ids) > 0 else len(patterns)
    
    for i, d_id in enumerate(devs_ids):
        start = i * chunk
        end = (i + 1) * chunk if i != len(devs_ids) - 1 else len(patterns)
        worker = VigenereGPUWorker(d_id, patterns[start:end], target_np, book_np, config, interface.update_stats)
        worker.daemon = True
        worker.start()

    curses.wrapper(interface.draw_ui)

if __name__ == "__main__":
    main()
