"""Уведомления о заявках: забирает новые заявки у приёмника (leads.ai2arch.ru) и шлёт их в Telegram.
Запускается на сервере, откуда Telegram доступен (Париж). Только стандартная библиотека Python 3.

Переменные окружения (файл .env рядом):
  LEADS_PULL_KEY   тот же ключ, что у приёмника
  NOTIFY_BOT_TOKEN токен бота уведомлений
  NOTIFY_CHAT_ID   ваш chat id
  LEADS_URL        по умолчанию https://leads.ai2arch.ru/lead
  NOTIFY_MINIMAL   1 = не отправлять телефон и почту, только курс и имя
"""
import os, json, time, urllib.request, urllib.parse

URL = os.environ.get("LEADS_URL", "https://leads.ai2arch.ru/lead")
KEY = os.environ["LEADS_PULL_KEY"]
TOKEN = os.environ["NOTIFY_BOT_TOKEN"]
CHAT = os.environ["NOTIFY_CHAT_ID"]
MINIMAL = os.environ.get("NOTIFY_MINIMAL") == "1"
LABELS = {"name": "Имя", "phone": "Контакт", "email": "Email", "education": "Образование",
          "certEligible": "Документ", "comment": "Комментарий", "source": "Откуда", "course": "Продукт",
          "track": "Трек", "company": "Компания", "inn": "ИНН", "sum": "Сумма"}
PRIVATE = {"phone", "email", "inn"}

def call(path, data=None):
    req = urllib.request.Request(URL + path, data=data, headers={"X-Key": KEY, "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=15) as r:
        return json.loads(r.read())

def send(text):
    body = urllib.parse.urlencode({"chat_id": CHAT, "text": text[:3900]}).encode()
    with urllib.request.urlopen(f"https://api.telegram.org/bot{TOKEN}/sendMessage", data=body, timeout=15) as r:
        return json.loads(r.read()).get("ok")

def format_lead(item):
    d = item["data"]
    lines = [f"Заявка ai2arch.ru № {item['id']}: {d.get('event') or d.get('course') or 'без названия'}"]
    for k, label in LABELS.items():
        if d.get(k) and not (MINIMAL and k in PRIVATE):
            lines.append(f"{label}: {d[k]}")
    return "\n".join(lines)

while True:
    try:
        leads = call("/pending")["leads"]
        done = []
        for item in leads:
            if send(format_lead(item)):
                done.append(item["id"])
        if done:
            call("/ack", json.dumps({"ids": done}).encode())
    except Exception as e:
        print("ошибка:", e, flush=True)
    time.sleep(20)
