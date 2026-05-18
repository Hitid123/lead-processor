import os
import requests

CLASSIFICATION_EMOJI = {
    "hot": "🔥",
    "warm": "🌡️",
    "cold": "❄️",
}


def send_telegram(lead: dict) -> None:
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    chat_id = os.getenv("TELEGRAM_CHAT_ID")
    if not token or not chat_id:
        print("[notifier] Telegram credentials not set, skipping notification")
        return

    emoji = CLASSIFICATION_EMOJI.get(lead.get("classification", "cold"), "❓")
    name = lead.get("name") or "—"
    email = lead.get("email") or "—"
    phone = lead.get("phone") or "—"
    company = lead.get("company") or "—"
    classification = lead.get("classification", "—").upper()
    summary = lead.get("ai_summary", "—")
    lead_id = lead.get("id", "—")

    text = (
        f"{emoji} *Новий лід #{lead_id}* — {classification}\n\n"
        f"👤 *Ім'я:* {name}\n"
        f"📧 *Email:* {email}\n"
        f"📞 *Телефон:* {phone}\n"
        f"🏢 *Компанія:* {company}\n\n"
        f"📝 *AI-резюме:*\n{summary}"
    )

    url = f"https://api.telegram.org/bot{token}/sendMessage"
    resp = requests.post(url, json={"chat_id": chat_id, "text": text, "parse_mode": "Markdown"}, timeout=10)
    if not resp.ok:
        print(f"[notifier] Telegram error: {resp.status_code} {resp.text}")
