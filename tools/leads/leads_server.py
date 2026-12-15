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
import os, io, re, csv, calendar, json, time, sqlite3, hmac, html, base64, asyncio, smtplib, ssl
from urllib.parse import quote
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
# Воронка заявки: код, подпись, цвет точки
STATUSES = [("new", "Новая", "#2B4FD8"), ("contact", "На связи", "#C98A1B"), ("enrolled", "В наборе", "#13234B"),
            ("study", "Учится", "#2E8B57"), ("done", "Окончил", "#0A0F1A"), ("lost", "Отказ", "#A3A8B4")]
ST_LABEL = {k: t for k, t, _ in STATUSES}
ST_CODE = {t: k for k, t, _ in STATUSES}

def db():
    os.makedirs(os.path.dirname(DB), exist_ok=True)
    c = sqlite3.connect(DB)
    c.execute("create table if not exists leads(id integer primary key, ts text, ip text, data text)")
    for col in ("notified integer default 0", "status text default 'new'", "status_ts text", "answered_ts text"):
        try:
            c.execute("alter table leads add column " + col)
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
                    (time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime()), ip, json.dumps(d, ensure_ascii=False)))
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
        ("company", "Компания"), ("inn", "ИНН"), ("sum", "Сумма"), ("event", "Событие"), ("status", "Статус"), ("answered_ts", "Отвечено")]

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
    rows = c.execute("select id, ts, data, status, status_ts, answered_ts from leads order by id desc").fetchall()
    c.close()
    out = []
    for i, ts, data, st, st_ts, ans in rows:
        d = json.loads(data); d["id"] = i; d["ts"] = ts
        d["status"] = st if st in ST_LABEL else "new"; d["status_ts"] = st_ts or ""; d["answered_ts"] = ans or ""
        out.append(d)
    return out

async def deny():
    await asyncio.sleep(1)
    return web.Response(status=401, headers={"WWW-Authenticate": 'Basic realm="ai2arch leads"'}, text="Нужен пароль")

def short_ts(ts):
    """Время в базе — по Гринвичу (UTC); на странице показываем московское: 2026-12-12 15:44:26 → 12.12.26 18:44"""
    try:
        t = time.strptime(ts[:19], "%Y-%m-%d %H:%M:%S")
        return time.strftime("%d.%m.%y %H:%M", time.gmtime(calendar.timegm(t) + 3 * 3600))
    except Exception:
        return ts

def lab(label, value):
    return f'<div><i>{html.escape(label)}</i> {html.escape(value)}</div>' if value else ""

COURSE_NAMES = {"Архитектура": "ИИ в архитектуре", "Редевелопмент": "ИИ в редевелопменте"}

def a(href, text):
    return f'<div><a href="{html.escape(href)}" target="_blank" rel="noopener">{html.escape(text)}</a></div>'

def contact_html(r):
    """Телефон → WhatsApp, @ник → Telegram, почта → новое письмо в Яндекс Почте."""
    out = ""
    ph = str(r.get("phone", "")).strip()
    if ph.startswith("@") and re.fullmatch(r"@[A-Za-z0-9_]{4,32}", ph):
        out += a("https://t.me/" + ph[1:], ph)
    elif ph:
        dg = re.sub(r"\D", "", ph)
        if len(dg) == 11 and dg[0] == "8":
            dg = "7" + dg[1:]
        elif len(dg) == 10:
            dg = "7" + dg
        if 11 <= len(dg) <= 15:
            out += (f'<div>{html.escape(ph)}<span class="cl">'
                    f'<a href="https://t.me/+{dg}" target="_blank" rel="noopener" title="Открыть чат в Telegram по номеру">Telegram</a>'
                    f'<a href="https://wa.me/{dg}" target="_blank" rel="noopener" title="Открыть чат в WhatsApp">WhatsApp</a></span></div>')
        else:
            out += lab("", ph)
    em = str(r.get("email", "")).strip()
    if re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", em):
        course = r.get("course") or COURSE_NAMES.get(r.get("source", ""), "")
        subj = f"AI2ARCH: ваша заявка на курс «{course}»" if course else "AI2ARCH: ваша заявка"
        mailto = f"mailto:{em}?subject={quote(subj)}&body={quote('Здравствуйте!' + chr(10) + chr(10))}"
        out += a("https://mail.yandex.ru/compose?mailto=" + quote(mailto, safe=""), em)
    elif em:
        out += lab("", em)
    return out

def row_html(r):
    e = lambda k: html.escape(str(r.get(k, "")))
    i = int(r["id"]); st = r.get("status", "new")
    contacts = contact_html(r)
    course = lab("Курс:", r.get("course", "")) + lab("Трек:", r.get("track", "")) + lab("Источник:", r.get("source", ""))
    study = lab("Образование:", r.get("education", "")) + lab("Документ:", r.get("certEligible", ""))
    extra = (lab("Событие:", r.get("event", "")) + lab("Компания:", r.get("company", "")) +
             lab("ИНН:", r.get("inn", "")) + lab("Сумма:", r.get("sum", "")))
    note = (f'<div>{e("comment")}</div>' if r.get("comment") else "") + extra
    opts = "".join(f'<option value="{k}"{" selected" if k == st else ""}>{t}</option>' for k, t, _ in STATUSES)
    since = f'<div class="since">с {html.escape(short_ts(r["status_ts"]))}</div>' if r.get("status_ts") else ""
    if r.get("answered_ts"):
        ans = (f'<button class="ans on" onclick="ans({i},0)" title="Снять отметку">✓ Отвечено '
               f'{html.escape(short_ts(r["answered_ts"])[:5])}</button>')
    else:
        ans = f'<button class="ans" onclick="ans({i},1)" title="Отметить, что вы ответили на заявку">○ Не отвечено</button>'
    return (f'<tr data-st="{st}"><td class="n">{i}</td><td class="d">{html.escape(short_ts(r["ts"]))}</td>'
            f'<td class="nm">{e("name")}</td><td>{contacts}</td><td>{course}</td><td>{study}</td><td>{note}</td>'
            f'<td><span class="st st-{st}"><select onchange="setSt({i},this)" aria-label="Статус">{opts}</select></span>{since}{ans}</td>'
            f'<td><button class="x" title="Удалить" onclick="del({i})">×</button></td></tr>')

ICON_DOWN = '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M8 2v9M4 7.5 8 11.5l4-4M3 14h10"/></svg>'
ICON_UP = '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M8 12V3M4 6.5 8 2.5l4 4M3 14h10"/></svg>'

async def admin(req):
    if not admin_ok(req):
        return await deny()
    rows = rows_all()
    body = "".join(row_html(r) for r in rows)
    cnt = {k: 0 for k, _, _ in STATUSES}
    for r in rows:
        cnt[r["status"]] += 1
    chips = f'<button class="chip on" data-f="">Все <b>{len(rows)}</b></button>' + "".join(
        f'<button class="chip" data-f="{k}"><i style="background:{c}"></i>{t} <b>{cnt[k]}</b></button>' for k, t, c in STATUSES)
    st_css = "".join(f".st-{k} select{{color:{c}}}.st-{k}::before{{background:{c}}}" for k, _, c in STATUSES)
    page = f"""<!doctype html><html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex"><title>Заявки · AI2ARCH</title>
<link rel="icon" type="image/png" href="https://ai2arch.ru/favicon-32x32.png">
<link rel="stylesheet" href="https://ai2arch.ru/assets/fonts.css">
<style>
:root{{--ink:#0A0F1A;--muted:#5A6070;--gray:#848A9A;--line:#E1DDD5;--paper:#F6F4F0;--navy:#13234B;--cobalt:#2B4FD8}}
*{{box-sizing:border-box}}
body{{font:300 12.5px/1.4 'Inter Tight','Helvetica Neue',Arial,sans-serif;margin:0;color:var(--ink);background:var(--paper);-webkit-font-smoothing:antialiased}}
header{{display:flex;align-items:center;gap:16px;padding:12px 22px;border-bottom:1px solid var(--line);background:var(--paper);position:sticky;top:0;z-index:5}}
.brand{{display:flex;align-items:center;gap:10px;text-decoration:none;color:var(--ink)}}
.brand img{{width:26px;height:26px;padding:5px;background:#0A0F1A;box-sizing:content-box;display:block}}
.brand b{{display:block;font-size:17px;font-weight:800;letter-spacing:-.04em;line-height:1}}
.brand small{{display:block;margin-top:3px;font-size:11px;font-weight:600;color:var(--muted);line-height:1.1}}
.tools{{margin-left:auto;display:flex;align-items:center;gap:8px}}
.ib{{width:30px;height:30px;display:inline-flex;align-items:center;justify-content:center;border:1px solid var(--line);background:#fff;color:var(--navy);cursor:pointer;text-decoration:none}}
.ib:hover{{border-color:var(--navy)}}.ib svg{{width:14px;height:14px;fill:none;stroke:currentColor;stroke-width:1.4;stroke-linecap:round;stroke-linejoin:round}}
input[type=text]{{font:300 12.5px 'Inter Tight',Arial,sans-serif;padding:6px 10px;height:30px;border:1px solid var(--line);background:#fff;width:200px;outline:0}}
input[type=text]:focus{{border-color:var(--navy)}}
main{{padding:14px 22px 30px}}
.chips{{display:flex;gap:6px;flex-wrap:wrap;margin:0 0 12px}}
.chip{{font:400 11.5px 'Inter Tight',Arial,sans-serif;border:1px solid var(--line);background:transparent;padding:4px 10px;cursor:pointer;color:var(--muted);display:inline-flex;align-items:center;gap:6px}}
.chip i{{width:7px;height:7px;border-radius:50%;display:inline-block}}.chip b{{font-weight:500;color:var(--ink)}}
.chip.on{{border-color:var(--navy);color:var(--ink);background:#fff}}
table{{width:100%;table-layout:fixed;border-collapse:collapse;background:#fff}}
th{{font:500 10px 'Inter Tight',Arial,sans-serif;letter-spacing:.08em;text-transform:uppercase;color:var(--muted);text-align:left;padding:8px;border-bottom:1px solid var(--navy);position:sticky;top:61px;background:#fff;z-index:2}}
td{{padding:7px 8px;border-bottom:1px solid var(--line);vertical-align:top;overflow-wrap:anywhere}}
td i{{font-style:normal;color:var(--gray);font-size:10.5px}}
td.n,td.d{{color:var(--gray);font-size:11.5px}}td a{{color:var(--ink);text-decoration:none;border-bottom:1px solid var(--line)}}td a:hover{{color:var(--cobalt);border-color:var(--cobalt)}}td.nm{{font-weight:400}}
tbody tr:hover td{{background:#faf8f5}}
tr[data-st=lost] td{{color:var(--gray)}}
.st{{display:inline-flex;align-items:center;gap:6px}}.st::before{{content:"";width:7px;height:7px;border-radius:50%;flex:none}}
.st select{{font:400 12px 'Inter Tight',Arial,sans-serif;border:0;background:transparent;padding:0;cursor:pointer;outline:0;max-width:100%}}
{st_css}
.since{{color:var(--gray);font-size:10.5px;margin:2px 0 0 13px}}
.ans{{display:block;margin:6px 0 0 13px;padding:0;border:0;background:transparent;font:400 10.5px 'Inter Tight',Arial,sans-serif;color:var(--cobalt);cursor:pointer;text-align:left;white-space:nowrap}}.ans:hover{{text-decoration:underline}}
.ans.on{{color:#2E8B57;border-bottom-color:transparent}}.ans.on:hover{{color:var(--gray)}}
.cl{{display:flex;gap:10px;margin-top:1px}}.cl a{{font-size:10.5px;color:var(--gray)!important;border-bottom-color:transparent!important}}.cl a:hover{{color:var(--cobalt)!important}}
.x{{border:0;background:transparent;color:#C9C5BD;font-size:16px;line-height:1;cursor:pointer;padding:0 2px}}.x:hover{{color:#c0392b}}
.empty{{color:var(--gray);padding:30px 0}}
</style></head><body>
<header><a class="brand" href="https://ai2arch.ru/" target="_blank" rel="noopener"><img src="https://ai2arch.ru/images/ai2arch-sign.png" alt="" width="26" height="26"><span><b>AI2ARCH</b><small>Заявки · ai2arch.ru</small></span></a>
<div class="tools"><input type="text" id="q" placeholder="Поиск" oninput="f()">
<a class="ib" href="/lead/admin.csv" title="Выгрузить таблицу (CSV для Excel и Google Таблиц)" aria-label="Выгрузить">{ICON_DOWN}</a>
<label class="ib" title="Загрузить заявки из CSV" aria-label="Загрузить">{ICON_UP}<input type="file" accept=".csv,text/csv" hidden onchange="up(this)"></label></div></header>
<main><div class="chips" id="chips">{chips}</div>
<table id="t"><colgroup><col style="width:3%"><col style="width:7%"><col style="width:12%"><col style="width:15%"><col style="width:15%"><col style="width:15%"><col style="width:20%"><col style="width:11%"><col style="width:2%"></colgroup>
<thead><tr><th>№</th><th>Дата</th><th>ФИО</th><th>Контакты</th><th>Курс</th><th>Обучение</th><th>Комментарий</th><th>Статус</th><th></th></tr></thead>
<tbody>{body}</tbody></table>
{"" if rows else '<div class="empty">Заявок пока нет</div>'}</main>
<script>
var cur='';
function f(){{var q=document.getElementById('q').value.toLowerCase();
document.querySelectorAll('#t tbody tr').forEach(function(r){{var ok=(!cur||r.dataset.st===cur)&&r.textContent.toLowerCase().indexOf(q)>=0;r.style.display=ok?'':'none'}})}}
document.getElementById('chips').addEventListener('click',function(e){{var b=e.target.closest('.chip');if(!b)return;
cur=b.dataset.f;document.querySelectorAll('.chip').forEach(function(c){{c.classList.toggle('on',c===b)}});f()}});
function setSt(id,s){{var v=s.value;fetch('/lead/status',{{method:'POST',body:JSON.stringify({{id:id,status:v}}),credentials:'same-origin'}})
.then(function(r){{if(!r.ok)throw 0;location.reload()}}).catch(function(){{alert('Не получилось сменить статус')}})}}
function ans(id,on){{fetch('/lead/answered',{{method:'POST',body:JSON.stringify({{id:id,on:on}}),credentials:'same-origin'}})
.then(function(r){{if(!r.ok)throw 0;location.reload()}}).catch(function(){{alert('Не получилось поставить отметку')}})}}
function up(i){{var x=i.files[0];if(!x)return;fetch('/lead/import',{{method:'POST',body:x,credentials:'same-origin'}})
.then(function(r){{return r.json()}}).then(function(j){{alert('Добавлено: '+j.added+', пропущено повторов: '+j.skipped);location.reload()}})
.catch(function(){{alert('Не получилось загрузить файл')}})}}
function del(id){{if(!confirm('Удалить заявку № '+id+'? Это нельзя отменить.'))return;
fetch('/lead/delete',{{method:'POST',body:JSON.stringify({{ids:[id]}}),credentials:'same-origin'}})
.then(function(r){{return r.json()}}).then(function(){{location.reload()}})
.catch(function(){{alert('Не получилось удалить')}})}}
</script></body></html>"""
    return web.Response(text=page, content_type="text/html", headers={"Cache-Control": "no-store"})

async def admin_csv(req):
    if not admin_ok(req):
        return await deny()
    buf = io.StringIO()
    w = csv.writer(buf, delimiter=";")
    w.writerow([t for _, t in COLS])
    for r in rows_all():
        r = dict(r, status=ST_LABEL.get(r.get("status"), ""))
        w.writerow([str(r.get(k, "")).replace("\n", " ") for k, _ in COLS])
    data = ("\ufeff" + buf.getvalue()).encode("utf-8")
    return web.Response(body=data, content_type="text/csv", charset="utf-8",
                        headers={"Content-Disposition": 'attachment; filename="leads.csv"', "Cache-Control": "no-store"})

def norm_ts(v):
    v = (v or "").strip().replace("T", " ").replace("Z", "")
    return v.split(".")[0] if v else time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime())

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
        d, ts, st, ans = {}, "", "new", None
        for h, v in row.items():
            k = by_label.get((h or "").strip())
            v = (v or "").strip()
            if k == "ts":
                ts = norm_ts(v)
            elif k == "answered_ts":
                ans = norm_ts(v) if v else None
            elif k == "status":
                st = ST_CODE.get(v, "new")
            elif k and v:
                d[k] = v[:1000]
        if not d:
            continue
        ts = ts or norm_ts("")
        if (ts, d.get("email", "")) in have:
            skipped += 1
            continue
        c.execute("insert into leads(ts,ip,data,notified,status,answered_ts) values(?,?,?,1,?,?)", (ts, "import", json.dumps(d, ensure_ascii=False), st, ans))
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

async def admin_status(req):
    if not admin_ok(req):
        return await deny()
    try:
        j = json.loads(await req.text()); i = int(j.get("id")); st = str(j.get("status"))
    except Exception:
        return web.json_response({"ok": False}, status=400)
    if st not in ST_LABEL:
        return web.json_response({"ok": False}, status=400)
    c = db()
    c.execute("update leads set status=?, status_ts=? where id=?", (st, time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime()), i))
    c.commit(); c.close()
    return web.json_response({"ok": True})

async def admin_answered(req):
    """Отметка «отвечено». Новая заявка при этом сама переходит в «На связи»."""
    if not admin_ok(req):
        return await deny()
    try:
        j = json.loads(await req.text()); i = int(j.get("id")); on = bool(j.get("on"))
    except Exception:
        return web.json_response({"ok": False}, status=400)
    now = time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime())
    c = db()
    c.execute("update leads set answered_ts=? where id=?", (now if on else None, i))
    if on:
        c.execute("update leads set status='contact', status_ts=? where id=? and (status='new' or status is null)", (now, i))
    c.commit(); c.close()
    return web.json_response({"ok": True})

app = web.Application(client_max_size=2 * 1024 * 1024)
app.router.add_route("*", "/lead", lead)
app.router.add_get("/lead/pending", pending)
app.router.add_post("/lead/ack", ack)
app.router.add_get("/lead/admin", admin)
app.router.add_get("/lead/admin.csv", admin_csv)
app.router.add_post("/lead/import", admin_import)
app.router.add_post("/lead/delete", admin_delete)
app.router.add_post("/lead/status", admin_status)
app.router.add_post("/lead/answered", admin_answered)
if __name__ == "__main__":
    web.run_app(app, host=os.environ.get("LEADS_HOST", "127.0.0.1"), port=PORT)
