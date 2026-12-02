// Web Server Module - Axum HTTP + WebSocket for real-time updates

use axum::{
    extract::{
        ws::{Message, WebSocket, WebSocketUpgrade},
        State,
    },
    response::Html,
    routing::get,
    Router,
};
use futures_util::{sink::SinkExt, stream::StreamExt};
use std::sync::{Arc, Mutex};
use tower_http::services::ServeDir;

use crate::DeciperResult;

pub struct AppState {
    pub results: Arc<Mutex<Vec<DeciperResult>>>,
    pub progress: Arc<Mutex<(u64, u64)>>,
    pub gpu_status: Arc<Mutex<String>>,
}

pub async fn run_web_server(
    results: Arc<Mutex<Vec<DeciperResult>>>,
    progress: Arc<Mutex<(u64, u64)>>,
) -> anyhow::Result<()> {
    let state = Arc::new(AppState {
        results,
        progress,
        gpu_status: Arc::new(Mutex::new("Initializing...".to_string())),
    });

    let app = Router::new()
        .route("/", get(index_handler))
        .route("/ws", get(ws_handler))
        .nest_service("/static", ServeDir::new("web/static"))
        .with_state(state);

    let listener = tokio::net::TcpListener::bind("127.0.0.1:8080")
        .await?;
    
    log::info!("🌐 Web Dashboard: http://localhost:8080");
    
    axum::serve(listener, app).await?;
    
    Ok(())
}

async fn index_handler() -> Html<&'static str> {
    Html(include_str!("../web/index.html"))
}

async fn ws_handler(
    ws: WebSocketUpgrade,
    State(state): State<Arc<AppState>>,
) -> axum::response::Response {
    ws.on_upgrade(|socket| handle_socket(socket, state))
}

async fn handle_socket(socket: WebSocket, state: Arc<AppState>) {
    let (mut sender, mut receiver) = socket.split();
    
    // Spawn task to send updates every second
    let state_clone = Arc::clone(&state);
    let send_task = tokio::spawn(async move {
        loop {
            let update_text = {
                let (processed, total) = *state_clone.progress.lock().unwrap();
                let results = state_clone.results.lock().unwrap();
                let gpu_status = state_clone.gpu_status.lock().unwrap();
                
                let percentage = if total > 0 {
                    ((processed as f64 / total as f64) * 100.0) as u32
                } else {
                    0
                };
                
                let top_results: Vec<_> = results.iter().take(10).cloned().collect();
                
                serde_json::json!({
                    "type": "update",
                    "progress": {
                        "processed": processed,
                        "total": total,
                        "percentage": percentage,
                    },
                    "gpu_status": *gpu_status,
                    "results_count": results.len(),
                    "top_results": top_results,
                }).to_string()
            };
            
            if sender
                .send(Message::Text(update_text))
                .await
                .is_err()
            {
                break;
            }
            
            tokio::time::sleep(tokio::time::Duration::from_secs(1)).await;
        }
    });
    
    // Handle incoming messages (commands from frontend)
    let recv_task = tokio::spawn(async move {
        while let Some(Ok(msg)) = receiver.next().await {
            if let Message::Text(text) = msg {
                log::debug!("Received command: {}", text);
                // Handle commands like "stop", "save", etc.
            }
        }
    });
    
    // Wait for either task to finish
    tokio::select! {
        _ = send_task => {},
        _ = recv_task => {},
    }
}
