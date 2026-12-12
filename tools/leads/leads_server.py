"""Приёмник заявок ai2arch.ru: принимает JSON с сайта, пишет в SQLite и шлёт сообщение в Telegram.

Запуск на сервере (Новосибирск):  python3 leads_server.py
Переменные окружения (файл .env рядом):
  LEADS_BOT_TOKEN  токен Telegram-бота (можно @ai2arch_bot или отдельного)
  LEADS_CHAT_ID    ваш chat id (кому слать уведомления)
  LEADS_DB         путь к базе, по умолчанию /var/lib/ai2arch-leads/leads.db
  LEADS_PORT       порт, по умолчанию 8710
Зависимость: pip install aiohttp
"""
import os, json, time, sqlite3, asyncio
from aiohttp import web, ClientSession

TOKEN = os.environ.get("LEADS_BOT_TOKEN", "")
CHAT = os.environ.get("LEADS_CHAT_ID", "")
DB = os.environ.get("LEADS_DB", "/var/lib/ai2arch-leads/leads.db")
PORT = int(os.environ.get("LEADS_PORT", "8710"))
ORIGINS = {"https://ai2arch.ru", "https://www.ai2arch.ru"}
FIELDS = ["name", "phone", "email", "education", "certEligible", "comment", "source", "course", "track", "event", "company", "inn", "sum"]
_hits = {}

def db():
    os.makedirs(os.path.dirname(DB), exist_ok=True)
    c = sqlite3.connect(DB)
    c.execute("create table if not exists leads(id integer primary key, ts text, ip text, data text)")
    return c

def cors(origin):
    h = {"Vary": "Origin"}
    if origin in ORIGINS:
        h.update({"Access-Control-Allow-Origin": origin,
                  "Access-Control-Allow-Methods": "POST, OPTIONS",
                  "Access-Control-Allow-Headers": "Content-Type"})
    return h

async def notify(text):
    if not (TOKEN and CHAT):
        return
    async with ClientSession() as s:
        await s.post(f"https://api.telegram.org/bot{TOKEN}/sendMessage",
                     json={"chat_id": CHAT, "text": text[:3900]})

async def lead(req):
    origin = req.headers.get("Origin", "")
    h = cors(origin)
    if req.method == "OPTIONS":
        return web.Response(status=204, headers=h)
    ip = req.headers.get("X-Real-IP", req.remote or "")
    now = time.time()
    _hits[ip] = [t for t in _hits.get(ip, []) if now - t < 600] + [now]
    if len(_hits[ip]) > 10:
        return web.json_response({"ok": False}, status=429, headers=h)
    try:
        raw = json.loads(await req.text())
    except Exception:
        return web.json_response({"ok": False}, status=400, headers=h)
    if raw.get("website"):  # поле-ловушка для ботов
        return web.json_response({"ok": True}, headers=h)
    d = {k: str(raw.get(k, ""))[:1000] for k in FIELDS if raw.get(k)}
    if not d:
        return web.json_response({"ok": False}, status=400, headers=h)
    c = db()
    c.execute("insert into leads(ts,ip,data) values(?,?,?)",
              (time.strftime("%Y-%m-%d %H:%M:%S"), ip, json.dumps(d, ensure_ascii=False)))
    c.commit(); c.close()
    title = d.get("event") or d.get("course") or "Заявка"
    lines = [f"Заявка ai2arch.ru: {title}"] + [f"{k}: {v}" for k, v in d.items() if k not in ("event",)]
    asyncio.create_task(notify("\n".join(lines)))
    return web.json_response({"ok": True}, headers=h)

app = web.Application(client_max_size=64 * 1024)
app.router.add_route("*", "/lead", lead)
if __name__ == "__main__":
    web.run_app(app, host=os.environ.get("LEADS_HOST", "127.0.0.1"), port=PORT)
