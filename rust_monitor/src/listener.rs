use tokio::sync::mpsc;
use tokio::time::{sleep, Duration, interval};
use anyhow::{Result, Context};
use tracing::{info, error, warn, debug};
use futures_util::{StreamExt, SinkExt, select, FutureExt};
use tokio_tungstenite::{connect_async_with_config, tungstenite::protocol::{Message, WebSocketConfig}};
use serde_json::json;

pub async fn listen_to_node(tx: mpsc::Sender<Vec<u8>>, ws_url: &str) -> Result<()> {
    info!("🔗 Подключение к WebSocket: {}", ws_url);

    // Из-за non-exhaustive struct, используем default()
    let config = WebSocketConfig::default();

    let (ws_stream, _) = connect_async_with_config(ws_url, Some(config), false)
        .await
        .context("Ошибка WebSocket коннекта")?;
    
    let (mut write, mut read) = ws_stream.split();

    let subscribe_msg = json!({
        "jsonrpc": "2.0",
        "id": 1,
        "method": "logsSubscribe",
        "params": [
            { "mentions": [ "TokenkegQfeZyiNwAJbNbGKPFXCWuBvf9Ss623VQ5DA" ] },
            { "commitment": "confirmed" }
        ]
    });


    write.send(Message::Text(subscribe_msg.to_string().into())).await?;
    info!(" Подписка отправлена.");

    let mut ping_interval = interval(Duration::from_secs(20));

    loop {
        select! {
            msg = read.next().fuse() => {
                match msg {
                    Some(Ok(Message::Text(text))) => {
                        // text - это Utf8Bytes, конвертируем в String для проверки
                        let text_str = text.to_string(); 
                        if text_str.contains("429") || text_str.contains("Limit Exceeded") {
                            return Err(anyhow::anyhow!("Rate limit hit"));
                        }
                        if let Err(e) = tx.send(text_str.into_bytes()).await {
                            error!("❌ Канал процессора закрыт: {}", e);
                            break;
                        }
                    }
                    // Исправлено: bin - это Bytes, конвертируем в Vec<u8> через .to_vec()
                    Some(Ok(Message::Binary(bin))) => { let _ = tx.send(bin.to_vec()).await; }
                    Some(Ok(Message::Close(_))) => { warn!("🛑 Нода прислала Close frame"); break; }
                    Some(Err(e)) => return Err(anyhow::anyhow!("Ошибка стрима: {}", e)),
                    None => break,
                    _ => {}
                }
            }
            // Исправлено: Ping принимает Bytes, конвертируем Vec в Bytes через .into()
            _ = ping_interval.tick().fuse() => {
                if let Err(e) = write.send(Message::Ping(vec![].into())).await {
                    error!("❌ Не удалось отправить Ping: {}", e);
                    break;
                }
                debug!("Прошел Ping");
            }
        }
    }

    let _ = write.send(Message::Close(None)).await;
    Ok(())
}

pub async fn run_listener_supervised(tx: mpsc::Sender<Vec<u8>>, ws_endpoints: Vec<String>) {
    let mut current_index = 0;
    
    loop {
        let current_ws = &ws_endpoints[current_index];
        info!(" Запуск слушателя на ноде №{}...", current_index);
        
        if let Err(e) = listen_to_node(tx.clone(), current_ws).await {
            error!(" Ошибка: {}. Переключаюсь...", e);
            current_index = (current_index + 1) % ws_endpoints.len();
            sleep(Duration::from_secs(5)).await;
        }
    }
}