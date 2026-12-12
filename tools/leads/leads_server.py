"""Приёмник заявок ai2arch.ru: принимает JSON с сайта и пишет в SQLite.
Уведомления в Telegram отправляет не он: их забирает скрипт leads_notify.py с другого сервера
(GET /lead/pending и POST /lead/ack с ключом LEADS_PULL_KEY), потому что из РФ Telegram API недоступен.

Запуск на сервере (Новосибирск):  python3 leads_server.py
Переменные окружения (файл .env рядом):
  SMTP_HOST, SMTP_PORT, SMTP_USER, SMTP_PASS  почта для уведомлений (например smtp.yandex.ru, 465, пароль приложения)
  NOTIFY_TO        кому слать (по умолчанию SMTP_USER)
  LEADS_ADMIN_KEY  пароль для страницы со списком заявок (/lead/admin), логин любой
  LEADS_PULL_KEY   (необязательно) ключ для leads_notify.py, если нужны уведомления другим путём
  LEADS_HOST       адрес привязки (172.20.0.1 на сервере в Новосибирске)
  LEADS_DB         путь к базе, по умолчанию /var/lib/ai2arch-leads/leads.db
  LEADS_PORT       порт, по умолчанию 8710
Зависимость: pip install aiohttp
"""
import os, io, csv, json, time, sqlite3, hmac, html, base64, asyncio, smtplib, ssl
from email.message import EmailMessage
from aiohttp import web

PULL_KEY = os.environ.get("LEADS_PULL_KEY", "")
ADMIN_KEY = os.environ.get("LEADS_ADMIN_KEY", "")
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
    lines = [f"{label}: {d[k]}" for k, label in LABELS.items() if d.get(k)]
    lines += ["", "Все заявки: https://leads.ai2arch.ru/admin"]
    m.set_content("\n".join(lines))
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

COLS = [("id", "№"), ("ts", "Дата"), ("name", "ФИО"), ("phone", "Телефон"), ("email", "Email"),
        ("education", "Образование"), ("certEligible", "Право на удостоверение"), ("comment", "Комментарий"),
        ("source", "Источник"), ("course", "Курс"), ("track", "Трек"),
        ("company", "Компания"), ("inn", "ИНН"), ("sum", "Сумма"), ("event", "Событие")]

def admin_ok(req):
    h = req.headers.get("Authorization", "")
    if not ADMIN_KEY or not h.startswith("Basic "):
        return False
    try:
        pwd = base64.b64decode(h[6:]).decode("utf-8", "replace").split(":", 1)[1]
    except Exception:
        return False
    return hmac.compare_digest(pwd, ADMIN_KEY)

def rows_all():
    c = db()
    rows = c.execute("select id, ts, data from leads order by id desc").fetchall()
    c.close()
    out = []
    for i, ts, data in rows:
        d = json.loads(data); d["id"] = i; d["ts"] = ts
        out.append(d)
    return out

async def deny():
    await asyncio.sleep(1)
    return web.Response(status=401, headers={"WWW-Authenticate": 'Basic realm="ai2arch leads"'}, text="Нужен пароль")

async def admin(req):
    if not admin_ok(req):
        return await deny()
    rows = rows_all()
    head = "<th></th>" + "".join(f"<th>{html.escape(t)}</th>" for _, t in COLS)
    body = "".join("<tr><td><button class='x' title='Удалить' onclick='del(" + str(int(r["id"])) + ")'>×</button></td>" + "".join(f"<td>{html.escape(str(r.get(k, '')))}</td>" for k, _ in COLS) + "</tr>" for r in rows)
    page = f"""<!doctype html><html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex"><title>Заявки ai2arch.ru</title>
<style>body{{font:14px/1.4 system-ui,sans-serif;margin:16px;color:#0A0F1A;background:#F6F4F0}}h1{{font-size:20px}}
.bar{{display:flex;gap:12px;align-items:center;margin:8px 0 14px;flex-wrap:wrap}}a.btn{{background:#13234B;color:#fff;padding:8px 14px;text-decoration:none;font-weight:600}}
input{{padding:8px;border:1px solid #bbb;min-width:220px}}.wrap{{overflow:auto}}table{{border-collapse:collapse;background:#fff;min-width:900px}}
th,td{{border:1px solid #ddd;padding:6px 9px;text-align:left;vertical-align:top;max-width:360px}}th{{background:#13234B;color:#fff;position:sticky;top:0}}
tr:nth-child(even) td{{background:#faf8f5}}.x{{border:0;background:#c0392b;color:#fff;font-size:16px;line-height:1;width:26px;height:26px;cursor:pointer}}.btn2{{border:1px solid #13234B;color:#13234B;padding:7px 14px;font-weight:600;cursor:pointer}}</style></head><body>
<h1>Заявки ai2arch.ru <small>({len(rows)})</small></h1>
<div class="bar"><a class="btn" href="/lead/admin.csv">Скачать CSV (Excel, Google Таблицы)</a>
<input id="q" placeholder="Поиск по таблице" oninput="f()">
<label class="btn2">Загрузить CSV <input type="file" id="imp" accept=".csv,text/csv" hidden onchange="up(this)"></label></div>
<div class="wrap"><table id="t"><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>
<script>function up(i){{var x=i.files[0];if(!x)return;fetch('/lead/import',{{method:'POST',body:x,credentials:'same-origin'}})
.then(function(r){{return r.json()}}).then(function(j){{alert('Добавлено: '+j.added+', пропущено повторов: '+j.skipped);location.reload()}})
.catch(function(){{alert('Не получилось загрузить файл')}})}}
function del(id){{if(!confirm('Удалить заявку № '+id+'? Это нельзя отменить.'))return;
fetch('/lead/delete',{{method:'POST',body:JSON.stringify({{ids:[id]}}),credentials:'same-origin'}})
.then(function(r){{return r.json()}}).then(function(){{location.reload()}})
.catch(function(){{alert('Не получилось удалить')}})}}
function f(){{var q=document.getElementById('q').value.toLowerCase();
document.querySelectorAll('#t tbody tr').forEach(function(r){{r.style.display=r.textContent.toLowerCase().indexOf(q)<0?'none':''}})}}</script>
</body></html>"""
    return web.Response(text=page, content_type="text/html", headers={"Cache-Control": "no-store"})

async def admin_csv(req):
    if not admin_ok(req):
        return await deny()
    buf = io.StringIO()
    w = csv.writer(buf, delimiter=";")
    w.writerow([t for _, t in COLS])
    for r in rows_all():
        w.writerow([str(r.get(k, "")).replace("\n", " ") for k, _ in COLS])
    data = ("\ufeff" + buf.getvalue()).encode("utf-8")
    return web.Response(body=data, content_type="text/csv", charset="utf-8",
                        headers={"Content-Disposition": 'attachment; filename="leads.csv"', "Cache-Control": "no-store"})

def norm_ts(v):
    v = (v or "").strip().replace("T", " ").replace("Z", "")
    return v.split(".")[0] if v else time.strftime("%Y-%m-%d %H:%M:%S")

async def admin_import(req):
    """Загрузка CSV (например, выгрузки из старой Google-таблицы): колонки опознаются по названиям шапки."""
    if not admin_ok(req):
        return await deny()
    raw = (await req.read()).decode("utf-8-sig", "replace")
    sep = ";" if raw.split("\n", 1)[0].count(";") > raw.split("\n", 1)[0].count(",") else ","
    rd = csv.DictReader(io.StringIO(raw), delimiter=sep)
    by_label = {t: k for k, t in COLS if k != "id"}
    by_label.update({"Дата (сервер, UTC)": "ts", "Имя": "name", "Контакт": "phone", "Документ": "certEligible",
                     "Откуда": "source", "Продукт": "course"})
    c = db()
    have = {(r[0], json.loads(r[1]).get("email", "")) for r in c.execute("select ts, data from leads")}
    added = skipped = 0
    for row in rd:
        d, ts = {}, ""
        for h, v in row.items():
            k = by_label.get((h or "").strip())
            v = (v or "").strip()
            if k == "ts":
                ts = norm_ts(v)
            elif k and v:
                d[k] = v[:1000]
        if not d:
            continue
        ts = ts or norm_ts("")
        if (ts, d.get("email", "")) in have:
            skipped += 1
            continue
        c.execute("insert into leads(ts,ip,data,notified) values(?,?,?,1)", (ts, "import", json.dumps(d, ensure_ascii=False)))
        have.add((ts, d.get("email", "")))
        added += 1
    c.commit(); c.close()
    return web.json_response({"ok": True, "added": added, "skipped": skipped})

async def admin_delete(req):
    if not admin_ok(req):
        return await deny()
    try:
        ids = [int(i) for i in json.loads(await req.text()).get("ids", [])]
    except Exception:
        return web.json_response({"ok": False}, status=400)
    c = db()
    c.executemany("delete from leads where id=?", [(i,) for i in ids])
    c.commit(); c.close()
    return web.json_response({"ok": True, "deleted": len(ids)})

app = web.Application(client_max_size=2 * 1024 * 1024)
app.router.add_route("*", "/lead", lead)
app.router.add_get("/lead/pending", pending)
app.router.add_post("/lead/ack", ack)
app.router.add_get("/lead/admin", admin)
app.router.add_get("/lead/admin.csv", admin_csv)
app.router.add_post("/lead/import", admin_import)
app.router.add_post("/lead/delete", admin_delete)
if __name__ == "__main__":
    web.run_app(app, host=os.environ.get("LEADS_HOST", "127.0.0.1"), port=PORT)
