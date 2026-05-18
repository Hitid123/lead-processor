# Lead Processor MVP

Мікросервіс для автоматичної обробки заявок з лендингу.

**Що відбувається після відправки форми:**
1. Дані нормалізуються (email → lowercase, телефон → +380...)
2. Claude AI генерує коротке резюме заявки
3. Лід класифікується: 🔥 hot / 🌡️ warm / ❄️ cold
4. Заявка зберігається в базу даних (SQLite)
5. В Telegram приходить повідомлення з усіма деталями

---

## Швидкий старт (локально)

### Крок 1 — Встановити залежності
```bash
pip install -r requirements.txt
```

### Крок 2 — Створити файл `.env`

Скопіюй `.env.example` → `.env` і заповни три поля:

```
ANTHROPIC_API_KEY=sk-ant-...
TELEGRAM_BOT_TOKEN=123456789:ABC...
TELEGRAM_CHAT_ID=-1001234567890
```

**Де взяти ключі:**

| Змінна | Де взяти |
|--------|----------|
| `ANTHROPIC_API_KEY` | [console.anthropic.com](https://console.anthropic.com) → API Keys → Create Key |
| `TELEGRAM_BOT_TOKEN` | Telegram → @BotFather → /newbot |
| `TELEGRAM_CHAT_ID` | Відкрий `https://api.telegram.org/bot<ТОКЕН>/getUpdates` після того як написав боту |

### Крок 3 — Запустити сервер
```bash
cd C:\Users\Pavilion\Downloads\landing
python -m uvicorn main:app --reload
```

### Крок 4 — Перевірити
```bash
python test.py
```

Або відкрий `index.html` у браузері → натисни «Оставить заявку» → заповни форму → відправ.

---

## Що куди дивитись

| URL | Що там |
|-----|--------|
| `http://localhost:8000/leads` | Всі заявки у JSON |
| `http://localhost:8000/docs` | Swagger UI — тестувати API вручну |
| Telegram | Сповіщення про кожну нову заявку |

---

## Структура проєкту

```
landing/
├── index.html         # Лендинг з формою (вже підключена до API)
├── config.js          # URL бекенду (міняти при деплої)
├── app.js             # JS лендингу + логіка відправки форми
│
├── main.py            # FastAPI: POST /submit, GET /leads
├── models.py          # Pydantic-моделі (валідація вхідних даних)
├── processor.py       # Нормалізація + Claude AI (резюме + класифікація)
├── storage.py         # SQLite: збереження заявок
├── notifier.py        # Telegram-сповіщення
│
├── test.py            # Тестова заявка одним командою
├── payload_example.json
├── requirements.txt
├── Procfile           # Для деплою на Railway
└── .env               # Секретні ключі (не комітити!)
```

---

## Деплой на Railway (безкоштовно)

Railway — найпростіший спосіб захостити Python-бекенд безкоштовно.

### 1. Завантаж код на GitHub
1. Зайди на [github.com](https://github.com) → New repository
2. Назви, наприклад, `lead-processor`
3. Завантаж всі файли з папки `landing/` (крім `.env` і `leads.db`)

### 2. Задеплой на Railway
1. Зайди на [railway.app](https://railway.app) → Login with GitHub
2. New Project → Deploy from GitHub repo → вибери свій репозиторій
3. Railway автоматично знайде `Procfile` і запустить сервер

### 3. Додай змінні середовища
У Railway → твій проєкт → Variables → додай:
```
ANTHROPIC_API_KEY=sk-ant-...
TELEGRAM_BOT_TOKEN=...
TELEGRAM_CHAT_ID=...
```

### 4. Отримай URL і підключи до форми

Railway дасть тобі URL типу `https://lead-processor-production.up.railway.app`

Відкрий `config.js` і заміни:
```js
window.API_URL = "https://lead-processor-production.up.railway.app";
```

Тепер форма на лендингу відправляє заявки на живий сервер.

---

## Приклад Telegram-сповіщення

```
🔥 Новий лід #1 — HOT

👤 Ім'я: Олена Коваль
📧 Email: olena@example.com
📞 Телефон: +380671234567
🏢 Компанія: ТОВ Старт

📝 AI-резюме:
Компанія шукає підрядника для розробки мобільного додатку.
Є чіткий запит, наявний бюджет і терміновість — старт наступного місяця.
Лід з високим потенціалом конверсії.
```
