import os
import json
import hashlib
import requests
from bs4 import BeautifulSoup

TELEGRAM_BOT_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
TELEGRAM_CHAT_ID = os.environ["TELEGRAM_CHAT_ID"]

URLS = [
    "https://kurs.ismmmo.org.tr/",
    "https://ismmmo.org.tr/Egitim/Kurslarimiz--2423",
]

KEYWORDS = ["yeterlilik", "2027/", "başvuru", "kayıt"]
STATE_FILE = "state.json"


def send_telegram(message: str) -> None:
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    resp = requests.post(
        url,
        data={"chat_id": TELEGRAM_CHAT_ID, "text": message},
        timeout=20,
    )
    resp.raise_for_status()


def fetch_page_info(url: str) -> tuple[str, list[str]]:
    headers = {"User-Agent": "Mozilla/5.0"}
    resp = requests.get(url, headers=headers, timeout=20)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "html.parser")
    text = soup.get_text(" ", strip=True)
    matched = [kw for kw in KEYWORDS if kw in text.lower()]
    page_hash = hashlib.md5(text.encode("utf-8")).hexdigest()
    return page_hash, matched


def load_state() -> dict:
    if os.path.exists(STATE_FILE):
        with open(STATE_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}


def save_state(state: dict) -> None:
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(state, f, ensure_ascii=False, indent=2)


def main() -> None:
    state = load_state()
    changed = False

    for url in URLS:
        current_hash, matched = fetch_page_info(url)
        prev = state.get(url)

        if prev is None:
            # İlk çalışmada mevcut durumu kaydeder
            state[url] = {"hash": current_hash, "keywords": matched}
            changed = True
            print(f"İlk kayıt alındı: {url} | Kelimeler: {matched}")
        elif prev.get("hash") != current_hash:
            state[url] = {"hash": current_hash, "keywords": matched}
            changed = True
            kw_text = ", ".join(matched) if matched else "Genel güncelleme"
            msg = (
                "🚨 İSMMMO Sayfasında Değişiklik Tespit Edildi!\n"
                f"Adres: {url}\n"
                f"Eşleşen kelimeler: {kw_text}"
            )
            send_telegram(msg)
            print(f"Bildirim gönderildi: {url}")
        else:
            print(f"Değişiklik yok: {url}")

    if changed:
        save_state(state)


if __name__ == "__main__":
    main()
