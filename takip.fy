import requests
from bs4 import BeautifulSoup
import time
import hashlib

# --- AYARLAR ---
TELEGRAM_BOT_TOKEN = "9226098809:AAGkKAy8VW6rmB0jU7cVmm62j6ur9odcV0Y"
TELEGRAM_CHAT_ID = "1113153764"

URLS = [
    "https://kurs.ismmmo.org.tr/",
    "https://ismmmo.org.tr/Egitim/Kurslarimiz--2423"
]

KEYWORDS = ["yeterlilik", "2027/", "başvuru", "kayıt"]
CHECK_INTERVAL = 900  # 15 dakika (900 saniye)
# ----------------

def send_telegram(message):
    api_url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    r = requests.post(api_url, data={"chat_id": TELEGRAM_CHAT_ID, "text": message}, timeout=15)
    r.raise_for_status()

def get_page_signature(url):
    headers = {"User-Agent": "Mozilla/5.0"}
    resp = requests.get(url, headers=headers, timeout=15)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "html.parser")
    text = soup.get_text(" ", strip=True)
    matched = [kw for kw in KEYWORDS if kw in text.lower()]
    page_hash = hashlib.md5(text.encode("utf-8")).hexdigest()
    return page_hash, matched

# Başlangıç bildirimi
send_telegram("✅ @Sinavkursbot takip sistemi aktif edildi. İSMMMO kurs sayfaları izleniyor.")

last_hashes = {}
while True:
    for url in URLS:
        try:
            current_hash, matched_keywords = get_page_signature(url)
            if url not in last_hashes:
                last_hashes[url] = current_hash
                print(f"İlk tarama tamamlandı: {url} | Eşleşen kelimeler: {matched_keywords}")
            elif current_hash != last_hashes[url]:
                last_hashes[url] = current_hash
                msg = (
                    f"🚨 İSMMMO Sayfasında Değişiklik Tespit Edildi!\n"
                    f"Adres: {url}\n"
                    f"Eşleşen kelimeler: {', '.join(matched_keywords) if matched_keywords else 'Genel güncelleme'}"
                )
                send_telegram(msg)
        except Exception as e:
            print(f"Hata ({url}): {e}")
    time.sleep(CHECK_INTERVAL)
