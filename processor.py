import json
import re
import os
import anthropic

from models import LeadIn

_client: anthropic.Anthropic | None = None


def _get_client() -> anthropic.Anthropic:
    global _client
    if _client is None:
        _client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])
    return _client


def normalize(data: LeadIn) -> dict:
    phone = data.phone or ""
    digits = re.sub(r"\D", "", phone)
    if digits.startswith("380"):
        phone = "+" + digits
    elif digits.startswith("0") and len(digits) == 10:
        phone = "+38" + digits
    elif digits:
        phone = "+" + digits
    else:
        phone = None

    return {
        "name": (data.name or "").strip() or None,
        "email": (data.email or "").strip().lower() or None,
        "phone": phone,
        "company": (data.company or "").strip() or None,
        "message": data.message.strip(),
    }


def ai_process(lead: dict) -> tuple[str, str]:
    prompt = f"""Ти — асистент з обробки лідів. Проаналізуй заявку з лендингу та поверни JSON.

Заявка:
- Ім'я: {lead.get("name") or "не вказано"}
- Email: {lead.get("email") or "не вказано"}
- Телефон: {lead.get("phone") or "не вказано"}
- Компанія: {lead.get("company") or "не вказано"}
- Повідомлення: {lead["message"]}

Правила класифікації:
- hot: чітка потреба + є бюджет або терміновість
- warm: є інтерес, але потреба розмита або немає термінів
- cold: незрозуміло що потрібно, або схоже на спам

Поверни ТІЛЬКИ валідний JSON без markdown:
{{"summary": "2-3 речення українською про суть запиту та потенціал", "classification": "hot|warm|cold"}}"""

    message = _get_client().messages.create(
        model="claude-haiku-4-5",
        max_tokens=256,
        messages=[{"role": "user", "content": prompt}],
    )

    raw = message.content[0].text.strip()
    try:
        result = json.loads(raw)
        return result["summary"], result["classification"]
    except (json.JSONDecodeError, KeyError):
        # fallback if model returns unexpected output
        return raw, "warm"
