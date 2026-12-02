async function fetchStats() {
    try {
        const response = await fetch('/api/stats');
        if (!response.ok) throw new Error('Dead link');
        const data = await response.json();
        render(data);
    } catch (e) {
        console.error("Connection lost to Buffer Server");
    }
}

function render(data) {
    // 1. Timestamps
    if (data.Buffer) {
        document.getElementById('start-time').innerText = data.Buffer.start_time || '--:--';

        // Stop timer update if finished
        if (!data.Buffer.decipher_finished || data.Buffer.queue_size > 0) {
            document.getElementById('live-elapsed').innerText = data.Buffer.elapsed || '00:00:00';
        }

        const overlay = document.getElementById('completion-overlay');

        // Completion check
        if (data.Buffer.decipher_finished && data.Buffer.queue_size === 0) {
            overlay.style.display = 'block';
            document.getElementById('final-time').innerText = data.Buffer.elapsed || 'N/A';
            document.getElementById('final-hits').innerText = (data.Analyzer ? data.Analyzer.hits : 0).toLocaleString();
        } else {
            // If the overlay is visible but the system is running again, hide it and reset
            if (overlay.style.display === 'block' && !data.Buffer.decipher_finished) {
                overlay.style.display = 'none';
                document.getElementById('word-freq-list').innerHTML = '<p style="text-align:center; color:#444; margin-top:50px">Searching for linguistic patterns...</p>';
            }
        }
    }

    // 2. GPU Progress
    if (data.GPU) {
        const total = data.GPU.total || 1;
        const processed = data.GPU.processed || 0;
        const pct = Math.floor((processed / total) * 100);

        document.getElementById('gpu-pct').innerText = pct + '%';
        document.getElementById('gpu-bar').style.width = pct + '%';
        document.getElementById('gpu-processed').innerText = processed.toLocaleString();
        document.getElementById('gpu-total').innerText = total.toLocaleString();
    }

    // 3. Buffer
    if (data.Buffer) {
        const size = data.Buffer.queue_size || 0;
        const max = data.Buffer.max_size || 100;
        const util = data.Buffer.utilization || 0;

        document.getElementById('buf-current').innerText = size.toLocaleString();
        document.getElementById('buf-pct').innerText = util + '%';
        document.getElementById('buf-bar').style.width = util + '%';
        document.getElementById('buf-max').innerText = max.toLocaleString();
    }

    // 4. Analyzer Count & Top Hits
    if (data.Analyzer) {
        document.getElementById('ana-count').innerText = data.Analyzer.active_count || 0;
        document.getElementById('ana-hits').innerText = (data.Analyzer.hits || 0).toLocaleString();
        document.getElementById('max-words-stat').innerText = data.Analyzer.max_words_per_package || 0;

        // Word Frequencies
        const freqList = document.getElementById('word-freq-list');
        const freqs = data.Analyzer.word_frequencies || {};
        const sorted = Object.entries(freqs).sort((a, b) => b[1] - a[1]);

        if (sorted.length > 0) {
            freqList.innerHTML = sorted.map(([word, count]) => `
                <div class="word-item">
                    <span>${word}</span>
                    <span class="word-count">${count}</span>
                </div>
            `).join('');
        }

        // Top 10 Resonances (New)
        const topHitsList = document.getElementById('top-hits-list');
        const topHits = data.Analyzer.top_hits || [];

        if (topHits.length > 0) {
            topHitsList.innerHTML = topHits.map(h => `
                <div style="border-bottom: 1px solid #222; padding: 6px 0; display: flex; justify-content: space-between; align-items: center;">
                    <div style="flex: 1">
                        <span style="color:var(--accent); font-weight:bold">[${h.score}]</span> 
                        <span style="color:#888">${h.time}</span> <br>
                        <span style="color:#fff">${h.desc}</span>
                    </div>
                    <div style="text-align: right; font-size: 0.65rem; color:var(--success)">
                        ${h.key}
                    </div>
                </div>
            `).join('');
        }
    }
}

// Update loop
setInterval(fetchStats, 1000);
fetchStats();
