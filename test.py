"""
Тестовий скрипт — надсилає демо-заявку на локальний сервер.
Запуск: python test.py
"""
import json
import urllib.request

URL = "http://localhost:8000/submit"

payload = {
    "name": "Олена Коваль",
    "email": " OLENA@example.COM ",
    "phone": "0671234567",
    "company": "ТОВ Старт",
    "message": "Хочемо замовити розробку мобільного додатку, бюджет є, потрібно починати наступного місяця",
}

data = json.dumps(payload).encode("utf-8")
req = urllib.request.Request(URL, data=data, headers={"Content-Type": "application/json"})

try:
    with urllib.request.urlopen(req, timeout=30) as resp:
        result = json.loads(resp.read())
        print("✅ Успішно!")
        print(f"   ID:             {result['id']}")
        print(f"   Класифікація:   {result['classification'].upper()}")
        print(f"   AI-резюме:      {result['summary']}")
except urllib.error.URLError as e:
    print(f"❌ Помилка з'єднання: {e}")
    print("   Переконайся, що сервер запущено: python -m uvicorn main:app --reload")
except Exception as e:
    print(f"❌ Помилка: {e}")
