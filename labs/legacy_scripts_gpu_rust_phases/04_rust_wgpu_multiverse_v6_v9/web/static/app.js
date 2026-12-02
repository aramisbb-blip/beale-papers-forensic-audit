// WebSocket Client - Real-time Dashboard Updates

let ws;
let reconnectInterval;

function connect() {
    ws = new WebSocket('ws://localhost:8080/ws');

    ws.onopen = () => {
        console.log('✅ Connected to Beale Engine');
        document.getElementById('ws-status').classList.add('connected');
        document.getElementById('ws-text').textContent = 'Connected';
        clearInterval(reconnectInterval);
    };

    ws.onmessage = (event) => {
        const data = JSON.parse(event.data);

        if (data.type === 'update') {
            updateDashboard(data);
        }
    };

    ws.onclose = () => {
        console.log('❌ Disconnected from engine');
        document.getElementById('ws-status').classList.remove('connected');
        document.getElementById('ws-text').textContent = 'Reconnecting...';

        // Auto-reconnect
        reconnectInterval = setInterval(() => {
            console.log('Attempting reconnect...');
            connect();
        }, 2000);
    };

    ws.onerror = (error) => {
        console.error('WebSocket error:', error);
    };
}

function updateDashboard(data) {
    // Progress
    const { processed, total, percentage } = data.progress;
    document.getElementById('progress-pct').textContent = `${percentage}%`;
    document.getElementById('progress-fill').style.width = `${percentage}%`;
    document.getElementById('processed').textContent = processed.toLocaleString();
    document.getElementById('total').textContent = total.toLocaleString();

    // GPU Status
    document.getElementById('gpu-status').textContent = data.gpu_status;

    // Results Count
    document.getElementById('results-count').textContent = data.results_count.toLocaleString();

    // Top Results
    const resultsList = document.getElementById('results-list');

    if (data.top_results && data.top_results.length > 0) {
        resultsList.innerHTML = data.top_results.map(result => `
            <div class="result-item">
                <div class="result-header">
                    <div class="result-score">Score: ${result.score.toFixed(1)}</div>
                    <div class="result-meta">
                        Block ${result.block_id} | 
                        Transform T${result.transformation_id} | 
                        Offset ${result.offset}
                    </div>
                </div>
                ${result.patterns_found && result.patterns_found.length > 0 ? `
                    <div style="font-size: 0.85rem; color: var(--accent); margin-top: 4px;">
                        🎯 ${result.patterns_found.join(', ')}
                    </div>
                ` : ''}
                <div class="result-text">${result.text}</div>
            </div>
        `).join('');
    }
}

function saveResults() {
    ws.send(JSON.stringify({ command: 'save' }));
    alert('Results will be saved to results.json');
}

function stopEngine() {
    if (confirm('Stop the GPU engine? This will terminate the search.')) {
        ws.send(JSON.stringify({ command: 'stop' }));
    }
}

// Initialize connection on page load
connect();
