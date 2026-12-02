// Terminal User Interface (TUI) - Real-time monitoring

use crate::DeciperResult;
use anyhow::Result;
use crossterm::{
    event::{self, Event, KeyCode},
    execute,
    terminal::{disable_raw_mode, enable_raw_mode, EnterAlternateScreen, LeaveAlternateScreen},
};
use ratatui::{
    backend::CrosstermBackend,
    layout::{Constraint, Direction, Layout},
    style::{Color, Modifier, Style},
    text::{Line, Span},
    widgets::{Block, Borders, Gauge, List, ListItem, Paragraph},
    Terminal,
};
use std::io;
use std::sync::{Arc, Mutex};
use std::time::Duration;

pub async fn run_interface(
    results: Arc<Mutex<Vec<DeciperResult>>>,
    progress: Arc<Mutex<(u64, u64)>>,
) -> Result<()> {
    enable_raw_mode()?;
    let mut stdout = io::stdout();
    execute!(stdout, EnterAlternateScreen)?;
    let backend = CrosstermBackend::new(stdout);
    let mut terminal = Terminal::new(backend)?;
    
    loop {
        terminal.draw(|f| {
            let chunks = Layout::default()
                .direction(Direction::Vertical)
                .margin(1)
                .constraints([
                    Constraint::Length(3),
                    Constraint::Length(3),
                    Constraint::Min(10),
                    Constraint::Length(3),
                ])
                .split(f.size());
            
            // Header
            let header = Paragraph::new(vec![
                Line::from(vec![
                    Span::styled("BEALE CIPHER CRACKER ", Style::default().fg(Color::Yellow).add_modifier(Modifier::BOLD)),
                    Span::styled("v6.0 ", Style::default().fg(Color::Gray)),
                    Span::styled("| QWER Protocol", Style::default().fg(Color::Cyan)),
                ]),
            ])
            .block(Block::default().borders(Borders::ALL).title("System"));
            f.render_widget(header, chunks[0]);
            
            // Progress
            let (processed, total) = *progress.lock().unwrap();
            let percentage = if total > 0 {
                ((processed as f64 / total as f64) * 100.0) as u16
            } else {
                0
            };
            
            let gauge = Gauge::default()
                .block(Block::default().borders(Borders::ALL).title("GPU Progress"))
                .gauge_style(Style::default().fg(Color::Green))
                .percent(percentage)
                .label(format!("{}/{} combinations", processed, total));
            f.render_widget(gauge, chunks[1]);
            
            // Results
            let results_lock = results.lock().unwrap();
            let items: Vec<ListItem> = results_lock
                .iter()
                .take(20)
                .map(|r| {
                    let content = format!(
                        "[Block {}] T{} | Score: {:.1} | {}",
                        r.block_id, r.transformation_id, r.score, r.text
                    );
                    ListItem::new(content).style(Style::default().fg(Color::White))
                })
                .collect();
            
            let list = List::new(items)
                .block(Block::default().borders(Borders::ALL).title(format!("Top Hits ({})", results_lock.len())))
                .style(Style::default().fg(Color::White));
            f.render_widget(list, chunks[2]);
            
            // Footer
            let footer = Paragraph::new("Press 'q' to quit | Press 's' to save results")
                .style(Style::default().fg(Color::Gray))
                .block(Block::default().borders(Borders::ALL));
            f.render_widget(footer, chunks[3]);
        })?;
        
        // Handle input
        if event::poll(Duration::from_millis(100))? {
            if let Event::Key(key) = event::read()? {
                match key.code {
                    KeyCode::Char('q') => break,
                    KeyCode::Char('s') => {
                        // Save trigger (handled in main)
                        log::info!("Save requested");
                    }
                    _ => {}
                }
            }
        }
    }
    
    disable_raw_mode()?;
    execute!(terminal.backend_mut(), LeaveAlternateScreen)?;
    terminal.show_cursor()?;
    
    Ok(())
}
