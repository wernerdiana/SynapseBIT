use tokio::sync::mpsc;
use std::fs;
use aho_corasick::AhoCorasick;
use memchr::memmem;
use tracing::{info, error, warn};

pub async fn run_processor(mut rx: mpsc::Receiver<Vec<u8>>, tx: mpsc::Sender<String>) {
    info!(" Процессор запущен в боевом режиме (HFT-байты)!");

    let whale_list = fs::read_to_string("src/whales.txt").unwrap_or_default();
    let whales_bytes: Vec<Vec<u8>> = whale_list
        .lines()
        .map(|s| s.trim().as_bytes().to_vec())
        .filter(|b| !b.is_empty())
        .collect();

    if whales_bytes.is_empty() {
        warn!(" Внимание: Файл src/whales.txt пуст. Процессору некого искать!");
    }

    let searcher = AhoCorasick::new(&whales_bytes).expect("Ошибка создания поискового автомата");
    let signature_key = b"\"signature\"";

    while let Some(msg_bytes) = rx.recv().await {

        if searcher.find(&msg_bytes).is_some() {
            info!("🔥 СОВПАДЕНИЕ! Засекли адрес кита в байтовом потоке!");
            

            if let Some(pos) = memmem::find(&msg_bytes, signature_key) {
                let slice_after = &msg_bytes[pos + signature_key.len()..];
                let mut iter = memchr::memchr_iter(b'"', slice_after);
                
                if let Some(start_quote_idx) = iter.next() {
                    if let Some(end_quote_idx) = iter.next() {
                        let tx_hash_bytes = &slice_after[start_quote_idx + 1..end_quote_idx];
                        
                        if let Ok(tx_hash) = std::str::from_utf8(tx_hash_bytes) {
                            info!(" Сигнатура успешно извлечена: {}", tx_hash);
                            
                            if let Err(e) = tx.send(tx_hash.to_string()).await {
                                error!(" Ошибка отправки хэша в trade_manager: {}", e);
                            }
                            continue;
                        }
                    }
                }
            }
            warn!(" Кит обнаружен, но обнаружитьЫ ключ \"signature\" не получилось.");
        }
    }
}
