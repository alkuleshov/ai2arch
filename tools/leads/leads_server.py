"""Приёмник заявок ai2arch.ru: принимает JSON с сайта и пишет в SQLite.
Уведомления в Telegram отправляет не он: их забирает скрипт leads_notify.py с другого сервера
(GET /lead/pending и POST /lead/ack с ключом LEADS_PULL_KEY), потому что из РФ Telegram API недоступен.

Запуск на сервере (Новосибирск):  python3 leads_server.py
Переменные окружения (файл .env рядом):
  SMTP_HOST, SMTP_PORT, SMTP_USER, SMTP_PASS  почта для уведомлений (например smtp.yandex.ru, 465, пароль приложения)
  NOTIFY_TO        кому слать (по умолчанию SMTP_USER)
  LEADS_PULL_KEY   (необязательно) ключ для leads_notify.py, если нужны уведомления другим путём
  LEADS_HOST       адрес привязки (172.20.0.1 на сервере в Новосибирске)
  LEADS_DB         путь к базе, по умолчанию /var/lib/ai2arch-leads/leads.db
  LEADS_PORT       порт, по умолчанию 8710
Зависимость: pip install aiohttp
"""
import os, json, time, sqlite3, hmac, asyncio, smtplib, ssl
from email.message import EmailMessage
from aiohttp import web

PULL_KEY = os.environ.get("LEADS_PULL_KEY", "")
SMTP_HOST = os.environ.get("SMTP_HOST", "")
SMTP_PORT = int(os.environ.get("SMTP_PORT", "465"))
SMTP_USER = os.environ.get("SMTP_USER", "")
SMTP_PASS = os.environ.get("SMTP_PASS", "")
NOTIFY_TO = os.environ.get("NOTIFY_TO", SMTP_USER)
LABELS = {"name": "Имя", "phone": "Контакт", "email": "Email", "education": "Образование",
          "certEligible": "Документ", "comment": "Комментарий", "source": "Откуда", "course": "Продукт",
          "track": "Трек", "company": "Компания", "inn": "ИНН", "sum": "Сумма"}
DB = os.environ.get("LEADS_DB", "/var/lib/ai2arch-leads/leads.db")
PORT = int(os.environ.get("LEADS_PORT", "8710"))
ORIGINS = {"https://ai2arch.ru", "https://www.ai2arch.ru"}
FIELDS = ["name", "phone", "email", "education", "certEligible", "comment", "source", "course", "track", "event", "company", "inn", "sum"]
_hits = {}

def db():
    os.makedirs(os.path.dirname(DB), exist_ok=True)
    c = sqlite3.connect(DB)
    c.execute("create table if not exists leads(id integer primary key, ts text, ip text, data text)")
    try:
        c.execute("alter table leads add column notified integer default 0")
    except sqlite3.OperationalError:
        pass
    return c

def send_mail(lead_id, d):
    """Письмо о заявке через российскую почту (SMTP). Ошибки не мешают приёму заявки."""
    title = d.get("event") or d.get("course") or "без названия"
    m = EmailMessage()
    m["Subject"] = f"Заявка ai2arch.ru № {lead_id}: {title}"
    m["From"] = SMTP_USER
    m["To"] = NOTIFY_TO
    m.set_content("\n".join(f"{label}: {d[k]}" for k, label in LABELS.items() if d.get(k)))
    if SMTP_PORT == 587:
        with smtplib.SMTP(SMTP_HOST, SMTP_PORT, timeout=20) as srv:
            srv.starttls(context=ssl.create_default_context()); srv.login(SMTP_USER, SMTP_PASS); srv.send_message(m)
    else:
        with smtplib.SMTP_SSL(SMTP_HOST, SMTP_PORT, timeout=20, context=ssl.create_default_context()) as srv:
            srv.login(SMTP_USER, SMTP_PASS); srv.send_message(m)

async def notify_mail(lead_id, d):
    if not (SMTP_HOST and SMTP_USER and SMTP_PASS):
        return
    try:
        await asyncio.get_running_loop().run_in_executor(None, send_mail, lead_id, d)
        c = db(); c.execute("update leads set notified=1 where id=?", (lead_id,)); c.commit(); c.close()
    except Exception as e:
        print("почта не отправлена:", e, flush=True)

def cors(origin):
    h = {"Vary": "Origin"}
    if origin in ORIGINS:
        h.update({"Access-Control-Allow-Origin": origin,
                  "Access-Control-Allow-Methods": "POST, OPTIONS",
                  "Access-Control-Allow-Headers": "Content-Type"})
    return h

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
    cur = c.execute("insert into leads(ts,ip,data) values(?,?,?)",
                    (time.strftime("%Y-%m-%d %H:%M:%S"), ip, json.dumps(d, ensure_ascii=False)))
    lead_id = cur.lastrowid
    c.commit(); c.close()
    asyncio.create_task(notify_mail(lead_id, d))
    return web.json_response({"ok": True}, headers=h)

def authorized(req):
    k = req.headers.get("X-Key", "")
    return bool(PULL_KEY) and hmac.compare_digest(k, PULL_KEY)

async def pending(req):
    if not authorized(req):
        return web.json_response({"ok": False}, status=403)
    c = db()
    rows = c.execute("select id, ts, data from leads where notified=0 order by id limit 20").fetchall()
    c.close()
    return web.json_response({"ok": True, "leads": [{"id": r[0], "ts": r[1], "data": json.loads(r[2])} for r in rows]})

async def ack(req):
    if not authorized(req):
        return web.json_response({"ok": False}, status=403)
    try:
        ids = [int(i) for i in json.loads(await req.text()).get("ids", [])]
    except Exception:
        return web.json_response({"ok": False}, status=400)
    c = db()
    c.executemany("update leads set notified=1 where id=?", [(i,) for i in ids])
    c.commit(); c.close()
    return web.json_response({"ok": True})

app = web.Application(client_max_size=64 * 1024)
app.router.add_route("*", "/lead", lead)
app.router.add_get("/lead/pending", pending)
app.router.add_post("/lead/ack", ack)
if __name__ == "__main__":
    web.run_app(app, host=os.environ.get("LEADS_HOST", "127.0.0.1"), port=PORT)
