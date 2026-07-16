use dotenvy::dotenv;
use std::env;
use teloxide::prelude::*;
use tokio::sync::mpsc;
use tokio::time::{sleep, Duration};

use anyhow::Context; 
use redis::AsyncCommands; 

mod listener;
mod processor;

#[tokio::main]
async fn main() -> anyhow::Result<()> {
    dotenv().ok();
    
    println!(" Запуск Синапс Про... Проверяю конфиги...");
    
    let bot_token = env::var("TELEGRAM_BOT_TOKEN").expect(" TELEGRAM_BOT_TOKEN не задан в .env");
    let chat_id_str = env::var("CHAT_ID").expect(" CHAT_ID не задан в .env");
    let chat_id = ChatId(chat_id_str.parse::<i64>().expect(" Неверный формат CHAT_ID"));
    
    let wss_urls_raw = env::var("SOLANA_WSS_POOL").expect(" SOLANA_WSS_POOL не задан в .env");
    let ws_endpoints: Vec<String> = wss_urls_raw.split(',').map(|s| s.trim().to_string()).filter(|s| !s.is_empty()).collect();

    if ws_endpoints.is_empty() { 
        panic!(" Массив бесплатных RPC нод пуст!"); 
    }

    let redis_url = env::var("REDIS_URL").expect(" REDIS_URL не задан в .env");
    let redis_client = redis::Client::open(redis_url).context("Ошибка создания клиента Redis")?;
    

    let redis_conn = redis_client.get_multiplexed_tokio_connection().await.context("Ошибка коннекта к Redis")?;
    println!(" [Redis-Bridge] Успешное подключение Раста к Redis!");

    let bot = Bot::new(bot_token);

    // HEARTBEAT
    tokio::spawn(async move {
        loop {
            sleep(Duration::from_secs(30)).await;
            println!("[ALIVE]  ALIVE");
        }
    });

    let (tx_raw, rx_raw) = mpsc::channel::<Vec<u8>>(5000);
    let (tx_signal, mut rx_signal) = mpsc::channel::<String>(100);

    let endpoints_clone = ws_endpoints.clone();
    tokio::spawn(async move {
        listener::run_listener_supervised(tx_raw, endpoints_clone).await;
    });

    tokio::spawn(async move {
        processor::run_processor(rx_raw, tx_signal).await;
    });

    println!(" СИНАПС ПРО ГОТОВ К ОБРАБОТКЕ.");

    // Главный цикл: отправка сигналов
    loop {
        match rx_signal.recv().await {
            Some(tx_hash) => {
                println!(" Обнаружен кит! Запускаю мост... Хэш: {}", tx_hash);

                
                let payload = serde_json::json!({
                    "signature": tx_hash,
                    "token_mint": tx_hash, 
                    "raw_tx_hash": tx_hash
                });

                let mut current_conn = redis_conn.clone();
                let payload_string = payload.to_string();

                let publish_result: Result<(), redis::RedisError> = current_conn
                    .publish("whale_signals", payload_string)
                    .await;

                match publish_result {
                    Ok(_) => println!(" [Redis-Bridge] Сигнал успешно проброшен в Python-воркер!"),
                    Err(e) => println!(" [Redis-Bridge] Ошибка отправки в Redis: {:?}", e),
                }

                // 2. ОТПРАВЛЯЕМ В ТЕЛЕГУ
                let text = format!(" <b>WHALE DETECTED</b>\n🔗 <a href=\"https://solscan.io/tx/{}\">Solscan</a>", tx_hash);
                if let Err(e) = bot.send_message(chat_id, text).parse_mode(teloxide::types::ParseMode::Html).await {
                    println!(" Не удалось отправить сообщение в Telegram: {}", e);
                }
            }
            None => { 
                sleep(Duration::from_secs(1)).await; 
            }
        }
    }
}
