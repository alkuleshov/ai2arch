#!/usr/bin/env python3
"""Генератор методического пособия ИСП → /home/claude/ai2arch/corp/isp.html"""
import re, html, sys, os
sys.path.insert(0, os.path.dirname(__file__))
from data_isp import *
from data_manual import MANUALS, MANUALS_INTRO
import env_nav  # меню разделов рабочей среды ИСП

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "corp", "isp.html")

def t(s):
    """экранирование + неразрывные пробелы после коротких слов и перед тире"""
    s = html.escape(s, quote=False)
    s = re.sub(r'(?<![\w-])([А-Яа-яЁёA-Za-z]{1,2}) ', '\\1&nbsp;', s)
    s = re.sub(r'(?<![\w-])([А-Яа-яЁёA-Za-z]{1,2}) ', '\\1&nbsp;', s)
    s = s.replace(' — ', '&nbsp;— ').replace(' → ', '&nbsp;→ ')
    s = re.sub(r'(\d) (ч|человек|минут|часа|часов|декабря|февраля|ноября)', '\\1&nbsp;\\2', s)
    s = s.replace('№ ', '№&nbsp;')
    return s

GO = '<svg class="ix-go" viewBox="0 0 26 26" aria-hidden="true"><circle cx="13" cy="13" r="12" fill="none" stroke="currentColor" stroke-width="1.6"/><path d="M9 17 L17 9 M11 9 H17 V15" fill="none" stroke="currentColor" stroke-width="1.8"/></svg>'

def lead_short(l):
    return l

# ---------- расписание ----------
def sched_rows():
    out = []
    cur = None
    for i, s in enumerate(SESSIONS, 1):
        if s["block"] != cur:
            if cur == 1:
                out.append(f'<tr class="r-pause"><td colspan="6"><b>{t(PAUSE["range"])}</b> · пауза: применение на живых проектах, <a href="#pause">задание между блоками</a></td></tr>')
            cur = s["block"]; b = BLOCKS[cur]
            out.append(f'<tr class="r-blk {b["cls"]}"><td colspan="6"><span>Блок {cur} · {t(b["when"])}</span><b>{t(b["name"])}</b><em>{t(b["range"])} · {b["hours"]}&nbsp;ч очно{" · даты ориентировочные" if cur==2 else ""}</em></td></tr>')
            if cur == 1:
                pass
        out.append(
            f'<tr><td class="c-d"><b>{t(s["date"])}</b></td>'
            f'<td class="c-t"><span class="tm">{s["time"]}</span></td>'
            f'<td class="c-f"><span class="fm{" fm-on" if s["fmt"]=="Онлайн" else ""}">{s["fmt"]}</span></td>'
            f'<td class="c-n"><a href="#s{i:02d}">{t(s["title"])}<span class="g"> — {t(s["sub"])}</span></a></td>'
            f'<td class="c-l"><span class="lv {s["lvc"]}">{s["lvl"]}</span></td>'
            f'<td class="c-w">{t(s["lead"])}<small>{t(s["who"])}</small></td></tr>')
        if s.get("pre"):
            out.append('<tr class="r-res r-pre"><td colspan="6"><b>Подготовка к Старту по пособию:</b> '
                       '<a href="#prep">«Рабочие места»</a> и <a href="#rules">«Правила данных»</a> · '
                       'ссылка на пособие: <a href="https://ai2arch.ru/corp/isp">ai2arch.ru/corp/isp</a></td></tr>')
        if s["block"] == 1 and i == max(j for j, x in enumerate(SESSIONS, 1) if x["block"] == 1):
            out.append('<tr class="r-res"><td colspan="6"><b>17–18 декабря</b> · резерв на переносы</td></tr>')
    return "\n".join(out)

# ---------- карточки занятий ----------
def session_card(i, s):
    b = BLOCKS[s["block"]]
    flow = []
    for tm, what, who in s["flow"]:
        tag = '<span class="who who-s">сами</span>' if who == "сами" else ('<span class="who">ведущий</span>' if who == "вед" else '')
        cls = ' class="brk"' if not who else ''
        flow.append(f'<li{cls}><span class="ft">{tm}</span><span class="fw">{t(what)}</span>{tag}</li>')
    prep = "".join(f'<li>{t(x)}</li>' for x in s["prep"])
    res = "".join(f'<li>{t(x)}</li>' for x in s["result"])
    note = f'<p class="note">{t(s["note"])}</p>' if s.get("note") else ''
    after = f'<div class="box"><h4>После занятия</h4><p>{t(s["after"])}</p></div>' if s.get("after") else ''
    mat = ""
    if i in MATERIALS:
        M = MATERIALS[i]
        g = "".join(f'<li>{t(a)}</li>' for a, _, _, _ in M["guide"])
        f = "".join(f'<li>{t(x)}</li>' for x in M["folder"])
        mat = (f'<div class="box mbox"><h4>Остаётся у бюро</h4>'
               f'<p class="mk">В пособии</p><ul class="sq">{g}</ul>'
               f'<p class="mk">В папке бюро</p><ul class="sq">{f}</ul>'
               f'<a class="mlink" href="#m{i:02d}">Материалы занятия →</a></div>')
    return f'''
  <article class="band ses" id="s{i:02d}">
    <div class="grid ses-g">
      <div class="ses-n"><span class="nn">{i:02d}</span><span class="bt {b["cls"]}">Блок {s["block"]}</span></div>
      <div class="ses-main">
        <p class="skick"><b>{t(s["date"])}</b> · {s["time"]}{" · <span class=\"pre\">дата ориентировочная</span>" if s["block"]==2 else ""}</p>
        <h3 class="display ses-title">{t(s["title"])} <span class="g">{t(s["sub"])}</span></h3>
        <dl class="facts">
          <div><dt>Формат</dt><dd>{s["fmt"]}{" в бюро" if s["fmt"]=="Очно" else ""} · {t(s["dur"])}</dd></div>
          <div><dt>Глубина</dt><dd><span class="lv {s["lvc"]}">{s["lvl"]}</span></dd></div>
          <div><dt>Ведёт</dt><dd>{t(s["lead"])}</dd></div>
          <div><dt>Участники</dt><dd>{t(s["who"])}</dd></div>
        </dl>
        <div class="why"><h4>Зачем бюро</h4><p>{t(s["why"])}</p></div>
        <div class="flow"><h4>Ход занятия</h4><ol>{"".join(flow)}</ol></div>
        {note}
      </div>
      <aside class="ses-side">
        <div class="box"><h4>Подготовить до занятия</h4><ul class="sq">{prep}</ul></div>
        <div class="box"><h4>Результат</h4><ol class="results">{res}</ol></div>
        {mat}
        {after}
      </aside>
    </div>
    {practice_block(i)}
  </article>'''

# ---------- приватная часть: название проекта, паспорт объекта, файлы занятий ----------
# Лежит в tools/isp/private/ (в репозиторий не попадает) и попадает только в зашифрованную страницу.
PRIV_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "private")
def load_private():
    p = os.path.join(PRIV_DIR, "object.json")
    if os.path.exists(p):
        import json
        return json.load(open(p, encoding="utf-8"))
    print("ВНИМАНИЕ: нет tools/isp/private/object.json — паспорт объекта и файлы занятий в пособие не попадут", file=sys.stderr)
    return {}
PRIV = load_private()
PROJECT = PRIV.get("project", PROJECT_DEFAULT)

def tp(s):
    return t(s.replace("{PROJECT}", PROJECT))

MIME = {".docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        ".xlsx": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", ".pdf": "application/pdf"}

def files_block(i, note):
    items = PRIV.get("files", {}).get(str(i), [])
    if not items:
        return ""
    import base64
    out = []
    for f in items:
        path = os.path.join(PRIV_DIR, "files", f["file"])
        if not os.path.exists(path):
            print("ВНИМАНИЕ: нет файла", path, file=sys.stderr)
            continue
        raw = open(path, "rb").read()
        ext = os.path.splitext(f["file"])[1].lower()
        href = "data:" + MIME.get(ext, "application/octet-stream") + ";base64," + base64.b64encode(raw).decode()
        kb = max(1, round(len(raw) / 1024))
        out.append('<li><a class="fl" href="' + href + '" download="' + html.escape(f["file"]) + '"><b>' + t(f["label"])
                   + '</b><span>' + ext[1:].upper() + ' · ' + str(kb) + '&nbsp;КБ · скачать</span></a><small>'
                   + t(f.get("note", "")) + '</small></li>')
    return ('<div class="px-sec"><h4>Файлы занятия</h4><ul class="fls">' + "".join(out) + '</ul>'
            '<p class="px-note">' + tp(note) + '</p></div>')

def passport_block():
    rows = PRIV.get("passport", [])
    if not rows:
        return ""
    tr = "".join('<tr><th>' + t(a) + '</th><td>' + t(b) + '</td></tr>' for a, b in rows)
    return '<div class="px-sec"><h4>Объект практики</h4><table class="pass">' + tr + '</table></div>'

def copy_box(text):
    return ('<div class="cp"><pre>' + html.escape(text.replace("{PROJECT}", PROJECT), quote=False) + '</pre>'
            '<button type="button" class="cp-b">Скопировать</button></div>')

def step_li(n, st, cls=""):
    tm = '<span class="st-tm">' + t(st["time"]) + '</span>' if st.get("time") else ""
    txt = '<p>' + tp(st["text"]) + '</p>' if st.get("text") else ""
    pr = copy_box(st["prompt"]) if st.get("prompt") else ""
    ck = '<p class="st-c"><b>Проверка.</b> ' + tp(st["check"]) + '</p>' if st.get("check") else ""
    return ('<li class="st' + cls + '"><span class="st-n">' + str(n) + '</span><div class="st-b">'
            '<p class="st-t"><b>' + tp(st["t"]) + '</b>' + tm + '</p>' + txt + pr + ck + '</div></li>')

def practice_block(i):
    P = PRACTICE.get(i)
    if not P:
        return ""
    parts = ['<h3 class="px-h">' + t(P["title"]) + '</h3>', '<p class="px-lead">' + tp(P["lead"]) + '</p>']
    if i == 2:
        parts.append(passport_block())
        parts.append(files_block(i, P.get("files_note", "")))
    if P.get("instruction_note"):
        parts.append('<div class="px-sec"><h4>Инструкция проекта ChatGPT</h4>' + copy_box(PROJECT_INSTRUCTION)
                     + '<p class="px-note">' + tp(P["instruction_note"]) + '</p></div>')
    if P.get("station"):
        S = P["station"]
        li = "".join('<li>' + tp(x) + '</li>' for x in S["items"])
        parts.append('<div class="px-sec px-st"><h4>' + t(S["title"]) + '</h4><p class="px-note">' + t(S["text"])
                     + '</p><ol class="st-list">' + li + '</ol></div>')
    if P.get("demo"):
        parts.append('<ol class="steps">' + step_li("▶", P["demo"], " st-demo") + '</ol>')
    # на занятии 2 первый шаг — подготовительный, он под номером 0
    first = 0 if i == 2 else 1
    steps = "".join(step_li(k, st) for k, st in enumerate(P["steps"], first))
    parts.append('<ol class="steps">' + steps + '</ol>')
    if P.get("station"):
        parts.append(parts.pop(next(k for k, x in enumerate(parts) if 'px-st' in x)))
    if P.get("fix"):
        parts.append('<p class="px-fix">' + t(P["fix"]) + '</p>')
    body = "".join(x for x in parts if x)
    return ('\n    <div class="grid px" id="p%02d">\n      <div class="px-k"><span class="mk">Пошагово</span></div>\n'
            '      <div class="px-m">%s</div>\n    </div>' % (i, body))

def journal_block():
    J = JOURNAL
    # Ссылку на Google Таблицу не храним в открытом репозитории: подставляется при сборке из ISP_JOURNAL_URL
    url = os.environ.get("ISP_JOURNAL_URL", "").strip()
    jlink = (" Журнал ведём в Google Таблице бюро: у каждого участника своя вкладка, итог считается сам."
             + (f' <a href="{html.escape(url)}" target="_blank" rel="noopener"><b>Открыть журнал →</b></a>' if url else ""))
    head = "".join(f"<th>{t(c)}</th>" for c in J["cols"])
    ex = "".join('<tr class="jr-ex">' + "".join(f"<td>{t(c)}</td>" for c in row) + "</tr>" for row in J["examples"])
    blank = "<tr>" + "<td></td>" * len(J["cols"]) + "</tr>"
    rules = "".join(f"<li>{t(r)}</li>" for r in J["rules"])
    return f'''<div class="jr">
      <h3 class="jr-h">{t(J["title"])}</h3>
      <div class="jr-w"><table class="jr-t"><thead><tr>{head}</tr></thead><tbody>{ex}{blank}</tbody></table></div>
      <p class="small jr-n">Серые строки — примеры: две удачные задачи и одна неудачная, её тоже записываем.{jlink}</p>
      <ul class="jr-r">{rules}</ul>
      <p class="small jr-n"><b>Зачем:</b> {t(J["use"])}</p>
    </div>'''

def pause_band():
    items = "".join(f'<li><span><b>{t(a)}</b>&nbsp;— {t(b)}</span></li>' for a, b in PAUSE["items"])
    return f'''
<section class="band pause" id="pause" aria-labelledby="pause-h">
  <div class="grid pz">
    <div class="pz-k"><p class="small"><b>Между блоками</b></p><p class="pz-mark">{t(PAUSE["range"])}</p></div>
    <h2 class="display pz-title" id="pause-h">Задание <span class="g">на паузу</span></h2>
    <p class="pz-text">{t(PAUSE["intro"])}</p>
    <ol class="results pz-list">{items}</ol>
    {journal_block()}
  </div>
</section>'''


def materials_section():
    rows = []
    for i, M in MATERIALS.items():
        se = SESSIONS[i-1]
        wd, d = dshort(se["date"])
        g = []
        for a, desc, when, anchor in M["guide"]:
            if when == "есть":
                st = f'<a class="mw mw-ok" href="#{anchor}">уже в пособии →</a>'
            elif anchor:
                st = f'<a class="mw" href="#{anchor}">после занятия {t(when)} →</a>'
            else:
                st = f'<span class="mw">после занятия {t(when)}</span>'
            g.append(f'<li><b>{t(a)}</b><span>{t(desc)}</span>{st}</li>')
        f = "".join(f'<li>{t(x)}</li>' for x in M["folder"])
        rows.append(f'''<div class="mt" id="m{i:02d}">
      <a class="mt-s" href="#s{i:02d}"><span class="mt-n">{i:02d}</span><span class="mt-d">{wd} {d}</span><b>{t(se["title"])}{part(se)}</b></a>
      <div class="mt-g"><p class="mk">В пособии</p><ul class="mt-l">{"".join(g)}</ul></div>
      <div class="mt-f"><p class="mk">В папке бюро</p><ul class="sq">{f}</ul></div>
    </div>''')
    return f'''
<section aria-labelledby="materials-h" id="materials">
  <div class="band sec-head"><div class="grid">
    <h2 class="display sec-title" id="materials-h">Материалы бюро <span class="g">после каждого занятия</span></h2>
    <p class="small sec-note">{t(MATERIALS_INTRO)}</p>
  </div></div>
  <div class="band"><div class="grid wrap mts">
    <div class="mt mt-h"><span>Занятие</span><span>В пособии: промпты, шаблоны, чек-листы</span><span>В папке бюро: результаты по объекту</span></div>
    {"".join(rows)}
  </div></div>
</section>'''

def manuals_section():
    cards, toc = [], []
    for M in MANUALS:
        toc.append('<a class="tc" href="#%s"><span class="tc-n">%s</span><span class="tc-t">%s<small>%s</small></span></a>' % (M["id"], M["n"], t(M["title"]), t(M["who"])))
        body = []
        for S in M["sections"]:
            b = ['<h4>%s</h4>' % t(S["h"])]
            for x in S.get("p", []):
                b.append('<p>%s</p>' % tp(x))
            if S.get("ul"):
                b.append('<ul class="sq">%s</ul>' % "".join('<li>%s</li>' % tp(x) for x in S["ul"]))
            if S.get("prompt"):
                b.append(copy_box(S["prompt"]))
            if S.get("prompt2"):
                b.append(copy_box(S["prompt2"]))
            for pt, px in S.get("prompts", []):
                b.append('<p class="mn-pt"><b>%s</b></p>' % t(pt))
                b.append(copy_box(px))
            if S.get("note"):
                b.append('<p class="mn-note">%s</p>' % tp(S["note"]))
            if S.get("fold"):
                head, rest = b[0], b[1:]
                body.append('<details class="mn-s mn-fold"><summary>%s</summary>%s</details>' % (t(S["h"]), "".join(rest)))
            else:
                body.append('<div class="mn-s">%s</div>' % "".join(b))
        cards.append('<article class="mn" id="%s"><p class="small mn-k">Пособие %s · %s</p><h3>%s</h3><p class="mn-lead">%s</p>%s</article>' % (
            M["id"], M["n"], t(M["who"]), t(M["title"]), t(M["lead"]), "".join(body)))
    return '''
<section aria-labelledby="manuals-h" id="manuals">
  <div class="band sec-head"><div class="grid">
    <h2 class="display sec-title" id="manuals-h">Рабочие пособия <span class="g">по темам, без дат</span></h2>
    <p class="small sec-note">%s</p>
  </div></div>
  <div class="band"><div class="grid wrap"><div class="tocg mn-toc">%s</div></div></div>
  <div class="band"><div class="grid wrap mns">%s</div></div>
</section>''' % (t(MANUALS_INTRO), "".join(toc), "".join(cards))

def tools_section():
    cards = []
    for T in TOOLS:
        items = "".join(f'<li>{t(x)}</li>' for x in T["items"])
        cards.append(f'''<div class="tl" id="{T["id"]}"><h3>{t(T["title"])}</h3><p class="small">{t(T["lead"])}</p><ul class="sq">{items}</ul></div>''')
    emb = env_nav.tiles()  # инструменты открываются отдельными страницами среды
    return f'''
<section aria-labelledby="tools-h" id="tools">
  <div class="band sec-head"><div class="grid">
    <h2 class="display sec-title" id="tools-h">Инструменты бюро <span class="g">методы между занятиями</span></h2>
    <p class="small sec-note">{t(TOOLS_INTRO)}</p>
  </div></div>
  {emb}
  <div class="band"><div class="grid wrap tls">{"".join(cards)}</div></div>
</section>'''

MON = {"декабря": "дек", "февраля": "фев", "января": "янв", "ноября": "ноя"}
def dshort(d):
    """'Пт 4 декабря' -> ('Пт', '4 дек')"""
    wd, day, mon = d.split(" ")
    return wd, f"{day} {MON.get(mon, mon)}"

def lshort(l):
    return (l.replace("Эксперт по QGIS, Александр Кулешов", "эксперт QGIS + Кулешов")
             .replace("Александр ", "").replace("Екатерина ", ""))

SHORT = {"Нормы и проверка документации":"Нормы и проверка","Презентации и подача":"Презентации","Тексты и документы":"Тексты",
         "ИИ для инженерных разделов":"ИИ для инженеров","Анализ участка (QGIS)":"Анализ участка","Концепции и ИИ-ТЗ":"Концепции и ИИ-ТЗ"}
def part(s):
    m = re.match(r"часть (\d)", s["sub"])
    return f" · ч. {m.group(1)}" if m else ""

GENERAL = [
    ("tasks", "01", "Задачи бюро", "Что бюро хочет получить и где это решается"),
    ("schedule", "02", "Расписание", "Все занятия: даты, время, ведущие"),
    ("how", "03", "Как устроено", "Формат, глубина, кто ведёт"),
    ("prep", "04", "Рабочие места", "Что установить и к какой дате"),
    ("rules", "05", "Правила данных", "Что можно загружать в ИИ"),
    ("materials", "06", "Материалы бюро", "Что остаётся после каждого занятия"),
    ("manuals", "07", "Рабочие пособия", "Основы, сверка ТЗ и ТЭП, образы, визуализации: порядок работы и запросы"),
    ("tools", "08", "Инструменты бюро", "Калькулятор ТЭП, сверка, экономика, записка, мини-инструменты, Revit, поиск по СП"),
]

def side_nav(prefix="", active=None):
    """Боковое меню. prefix="/corp/isp" для страниц инструментов (ссылки на разделы главной), active — slug открытого инструмента."""
    o = [f'<a href="{prefix}#toc" data-l="Содержание"><span>—</span>Содержание</a>']
    for k, n, a, _ in GENERAL:
        o.append(f'<a href="{prefix}#{k}" data-l="{a}"><span>{n}</span>{t(a)}</a>')
        if k == "tools" and prefix:
            for ts, tn, _d in env_nav.TILES:
                on = ' is-on" aria-current="page' if ts == active else ""
                o.append(f'<a class="sd-tl{on}" href="/corp/{ts}" data-l="Инструмент: {tn}"><span></span>{t(tn)}</a>')
    cur = None
    for i, s in enumerate(SESSIONS, 1):
        if s["block"] != cur:
            if cur == 1:
                o.append(f'<a class="sd-pz" href="{prefix}#pause" data-l="Пауза: задание между блоками"><span>пауза</span>Задание на паузу</a>')
            cur = s["block"]; b = BLOCKS[cur]
            o.append(f'<a class="sd-blk" href="{prefix}#block{cur}" data-l="Блок {cur}: {b["name"]}"><span>Блок {cur}</span>{t(b["name"])}</a>')
        wd, d = dshort(s["date"])
        o.append(f'<a class="sd-s" href="{prefix}#s{i:02d}" data-l="{i:02d} · {s["title"]}{part(s)}"><span>{d}</span>{t(SHORT.get(s["title"], s["title"]))}{part(s)}</a>')
    return "\n      ".join(o)

def side_aside(prefix="", active=None):
    return ('<aside class="side" id="side" aria-label="Содержание пособия">\n'
            '  <div class="sd-top"><a class="sd-brand" href="/"><span class="sd-logo"><img src="/images/ai2arch-sign.png" alt="" width="26" height="26"></span><span class="sd-bt"><b>AI2ARCH</b><small>ИСП · рабочая среда</small></span></a><button class="sd-close" type="button" aria-label="Закрыть меню">×</button></div>\n'
            '  <nav class="sd-nav">\n      ' + side_nav(prefix, active) + '\n  </nav>\n'
            '  <a class="sd-tg" href="https://t.me/alkuleshov" rel="noopener" target="_blank">Вопросы: @alkuleshov</a>\n</aside>')

def toc_block(bn):
    b = BLOCKS[bn]
    rows = []
    for i, s in enumerate(SESSIONS, 1):
        if s["block"] != bn: continue
        wd, d = dshort(s["date"])
        fmt = "онлайн" if s["fmt"] == "Онлайн" else "очно"
        rows.append(f'<a class="ts" href="#s{i:02d}"><span class="ts-n">{i:02d}</span><span class="ts-d">{wd}<b>{d}</b></span>'
                    f'<span class="ts-t">{t(s["title"])}{part(s)}<small>{s["time"]} · {fmt} · {t(lshort(s["lead"]))}</small></span></a>')
    return (f'<div class="toc-b toc-b{bn}"><a class="tb-h" href="#block{bn}"><span>Блок {bn} · {t(b["when"])}</span>'
            f'<b>{t(b["name"])}</b><em>{t(b["range"])} · {b["hours"]}&nbsp;ч очно{" · даты ориентировочные" if bn==2 else ""}</em></a>{"".join(rows)}</div>')

def toc_general():
    return "".join(f'<a class="tc" href="#{k}"><span class="tc-n">{n}</span><span class="tc-t">{t(a)}<small>{t(d)}</small></span></a>' for k, n, a, d in GENERAL)


# ---------- подписной календарь (ics) ----------
ICS_OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "corp", "isp-calendar.ics")
ICS_URL = "ai2arch.ru/corp/isp-calendar.ics"
_MON = {"декабря": (12, 2026), "февраля": (2, 2027)}

def _fold(line):
    """Складывает строки ics по 75 байт, не разрывая символы UTF-8."""
    b = line.encode("utf-8"); out = []; first = True
    while b:
        lim = 75 if first else 74
        cut = lim
        while cut < len(b) and (b[cut] & 0xC0) == 0x80: cut -= 1
        if len(b) <= lim: cut = len(b)
        out.append(("" if first else " ") + b[:cut].decode("utf-8")); b = b[cut:]; first = False
    return "\r\n".join(out)

def _esc(x):
    return x.replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,").replace("\n", "\\n")

def _utc(day, mon, y, hhmm):
    import datetime
    h, m = map(int, hhmm.split(":"))
    d = datetime.datetime(y, mon, day, h, m) - datetime.timedelta(hours=3)  # Москва = UTC+3, без перехода
    return d.strftime("%Y%m%dT%H%M%SZ")

def build_ics():
    import datetime
    stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    L = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//AI2ARCH//ISP Schedule//RU", "CALSCALE:GREGORIAN", "METHOD:PUBLISH",
         "X-WR-CALNAME:ИСП × AI2ARCH · занятия", "X-WR-TIMEZONE:Europe/Moscow",
         "REFRESH-INTERVAL;VALUE=DURATION:PT6H", "X-PUBLISHED-TTL:PT6H"]
    for i, s in enumerate(SESSIONS, 1):
        if s["block"] != 1: continue  # февральские занятия добавим в календарь позже, в 2027 году
        _, day, mname = s["date"].split()
        mon, y = _MON[mname]
        a, b = [x.strip() for x in s["time"].replace("–", "-").split("-")]
        desc = (f'{s["sub"][:1].upper()}{s["sub"][1:]}.\nВедёт: {s["lead"]}.\nФормат: {s["fmt"].lower()}, в офисе ИСП. Время московское.\n'
                f'Подробности в пособии: https://ai2arch.ru/corp/isp#s{i:02d}')
        L += ["BEGIN:VEVENT", f"UID:isp-2026-s{i:02d}@ai2arch.ru", f"DTSTAMP:{stamp}", f"LAST-MODIFIED:{stamp}", "SEQUENCE:0",
              f'SUMMARY:ИСП × AI2ARCH · {_esc(s["title"])}', f"DESCRIPTION:{_esc(desc)}", "LOCATION:Офис ИСП",
              "STATUS:CONFIRMED", "TRANSP:OPAQUE",
              f"DTSTART:{_utc(int(day), mon, y, a)}", f"DTEND:{_utc(int(day), mon, y, b)}", "END:VEVENT"]
    L.append("END:VCALENDAR")
    return "\r\n".join(_fold(x) for x in L) + "\r\n"

def build():
    n_ses = len(SESSIONS)
    tasks = "".join(f'<li><span class="tk">{t(a)}</span><span class="tz">{t(b)}</span><span class="td">{t(c)}</span></li>' for a, b, c in TASKS)
    levels = "".join(f'<div class="lvd"><span class="lv {c}">{n}</span><p>{t(d)}</p></div>' for n, c, d in LEVELS)
    princ = "".join(f'<div class="pr"><small>{k:02d}</small><b>{t(a)}</b><p>{t(d)}</p></div>' for k, (a, d) in enumerate(PRINCIPLES, 1))
    people = "".join(f'<div class="pp"><b>{t(a)}</b><p>{t(d)}</p></div>' for a, d in PEOPLE)
    prep = "".join(f'<tr><td>{t(a)}</td><td>{t(b)}</td><td class="nw">{t(c)}</td></tr>' for a, b, c in PREP)
    rules = "".join(f'<li>{t(r)}</li>' for r in RULES)

    cards1 = "".join(session_card(i, s) for i, s in enumerate(SESSIONS, 1) if s["block"] == 1)
    cards2 = "".join(session_card(i, s) for i, s in enumerate(SESSIONS, 1) if s["block"] == 2)

    ENV_CSS, ENV_BAR = env_nav.CSS + env_nav.CSS_HOME, env_nav.bar("isp")
    return f'''<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow, noarchive">
<meta name="referrer" content="no-referrer">
<meta name="color-scheme" content="light">
<meta name="theme-color" content="#F6F4F0">
<title>ИСП × AI2ARCH — рабочая среда</title>
<link rel="icon" type="image/x-icon" href="/favicon.ico">
<link rel="icon" type="image/png" sizes="32x32" href="/favicon-32x32.png">
<link rel="apple-touch-icon" sizes="180x180" href="/apple-touch-icon.png">
<link rel="stylesheet" href="/assets/fonts.css">
<script>/* сразу после ввода пароля пособие проявляется с анимацией (флаг ставит страница входа) */
try{{ if(sessionStorage.getItem('isp_fx')){{ sessionStorage.removeItem('isp_fx'); if(!(window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches)) document.documentElement.classList.add('fx'); }} }}catch(e){{}}</script>
<style>
/* Пособие ИСП: стиль главной ai2arch.ru — швейцарская сетка, видимые линии, двухцветные заголовки, цветные строки-индексы.
   Страница открывается только по прямой ссылке: noindex, ссылок с сайта нет. Генерируется скриптом gen_isp.py. */
:root{{
  color-scheme: light;
  --paper:#F6F4F0; --grid:#E1DDD5; --cell:#F1E1E7;
  --ink:#0A0F1A; --gray:#848A9A; --muted:#5A6070;
  --azure:#1A82FF; --blush:#EDC3D2; --cobalt:#2B4FD8; --midnight:#13234B; --powder:#BED0EE; --sand:#E6D9BE;
  --on-dark:#F6F4F0; --on-dark-2:#EDC3D2; --panel:#E7E3DB; --ink-hover:#1E2636;
  --sans:'Inter Tight', 'Helvetica Neue', Arial, system-ui, sans-serif;
  --cols:4; --row:88px;
  --pad:max(16px, env(safe-area-inset-left, 0px)); --pad-r:max(16px, env(safe-area-inset-right, 0px));
}}
@media (min-width: 900px){{ :root{{ --cols:8; --row:120px; --pad:max(32px, env(safe-area-inset-left, 0px)); --pad-r:max(32px, env(safe-area-inset-right, 0px)); }} }}
*{{ box-sizing:border-box; }}
html{{ background:var(--paper); scroll-behavior:smooth; }}
body{{ margin:0; background:var(--paper); color:var(--ink); font-family:var(--sans); font-size:15px; line-height:1.35; -webkit-font-smoothing:antialiased; overflow-x:clip; }}
a{{ color:inherit; }}
:focus-visible{{ outline:2px solid var(--azure); outline-offset:3px; }}
.band{{ position:relative; padding-left:var(--pad); padding-right:var(--pad-r);
  border-bottom:1px solid var(--grid); }}
.grid{{ display:grid; grid-template-columns:repeat(var(--cols), minmax(0,1fr)); column-gap:0; }}
.grid > *{{ min-width:0; }}
.display{{ margin:0; font-weight:800; letter-spacing:-0.045em; line-height:.92; text-wrap:balance; }}
.display .g{{ color:var(--gray); }}
.small{{ margin:0; font-size:12.5px; line-height:1.22; font-weight:500; color:var(--muted); letter-spacing:-0.005em; }}
.small b{{ color:var(--ink); font-weight:700; }}
.bullet{{ display:flex; gap:7px; align-items:baseline; margin:0; font-size:13px; line-height:1.15; font-weight:700; letter-spacing:-0.01em; text-decoration:none; }}
.bullet::before{{ content:''; flex:none; width:8px; height:8px; border-radius:50%; background:var(--ink); transform:translateY(-1px); }}
.bullet:hover{{ text-decoration:underline; text-underline-offset:3px; }}
h4{{ margin:0 0 8px; font-size:12.5px; font-weight:800; letter-spacing:-0.01em; }}

/* шапка */
.head{{ padding-block:18px 0; }}
.brand{{ grid-column:span 4; font-size:clamp(34px, 9.5vw, 46px); padding-bottom:18px; }}
.head-text{{ grid-column:span 2; padding:2px 14px 16px 0; }}
.head-menu{{ grid-column:span 2; display:flex; flex-direction:column; gap:9px; padding:4px 0 16px; }}
@media (min-width:900px){{ .brand{{ grid-column:span 5; font-size:52px; padding-right:20px; }} .head-text{{ grid-column:span 3; padding-top:6px; }} .head-text--2{{ grid-column:6 / span 3; padding-top:0; }} }}
.marks{{ display:flex; align-items:center; justify-content:space-between; padding-block:14px 26px; }}
.signs{{ display:flex; align-items:center; gap:8px; }}
.signs svg{{ display:block; height:52px; width:auto; }}
.goto{{ display:flex; align-items:center; gap:10px; text-decoration:none; }}
.goto svg{{ width:56px; height:56px; }}
.num-badge{{ display:grid; place-items:center; width:52px; height:52px; border-radius:50%; background:var(--ink); color:var(--paper); font-weight:800; font-size:26px; letter-spacing:-0.04em; }}
.goto-cap{{ font-size:12.5px; font-weight:600; color:var(--muted); max-width:13ch; line-height:1.15; text-align:right; }}
@media (min-width:900px){{ .num-badge{{ width:72px; height:72px; font-size:34px; }} .signs svg{{ height:72px; }} .goto svg{{ width:76px; height:76px; }} }}

/* рабочая среда: закреплённое меню */
.app{{ position:relative; }}
.topbar{{ position:sticky; top:0; z-index:40; display:flex; align-items:center; gap:12px; height:54px; padding:0 var(--pad-r) 0 var(--pad); background:rgba(246,244,240,.95); -webkit-backdrop-filter:blur(8px); backdrop-filter:blur(8px); border-bottom:1.5px solid var(--ink); }}
.tb-brand{{ font-size:15px; font-weight:800; letter-spacing:-0.035em; text-decoration:none; white-space:nowrap; }}
.tb-cur{{ flex:1; min-width:0; font-size:12.5px; font-weight:600; color:var(--muted); overflow:hidden; text-overflow:ellipsis; white-space:nowrap; }}
.tb-btn{{ flex:none; display:inline-flex; align-items:center; gap:8px; height:38px; padding:0 15px; border:0; border-radius:999px; background:var(--ink); color:var(--paper); font:700 13px/1 var(--sans); cursor:pointer; }}
.tb-btn svg{{ width:14px; height:14px; }}
.side{{ position:fixed; top:0; right:0; bottom:0; z-index:60; width:min(88vw, 360px); overflow-y:auto; overscroll-behavior:contain; padding:14px 16px 14px 20px; background:var(--paper); border-left:1.5px solid var(--ink); transform:translateX(104%); transition:transform .25s ease; }}
.nav-open .side{{ transform:none; }}
.scrim{{ position:fixed; inset:0; z-index:55; background:rgba(10,15,26,.35); opacity:0; pointer-events:none; transition:opacity .2s; }}
.nav-open .scrim{{ opacity:1; pointer-events:auto; }}
.side{{ display:flex; flex-direction:column; }}
.sd-top{{ display:flex; align-items:center; justify-content:space-between; gap:10px; padding-bottom:10px; border-bottom:1.5px solid var(--ink); }}
.sd-brand{{ display:flex; align-items:center; gap:10px; text-decoration:none; color:var(--ink); }}
.sd-logo{{ flex:none; display:grid; place-items:center; width:36px; height:36px; border-radius:0; background:#0A0F1A; }}
.sd-logo img{{ display:block; width:26px; height:26px; }}
.sd-bt b{{ display:block; font-size:17px; font-weight:800; letter-spacing:-0.04em; line-height:1; }}
.sd-bt small{{ display:block; margin-top:3px; font-size:11px; font-weight:600; letter-spacing:0; line-height:1.1; color:var(--muted); }}
.sd-close{{ flex:none; width:32px; height:32px; border:1.5px solid var(--ink); border-radius:50%; background:none; font:700 17px/1 var(--sans); color:var(--ink); cursor:pointer; }}
.sd-nav{{ --rh:clamp(21px, calc((100vh - 190px) / 26), 31px); margin-top:8px; display:flex; flex-direction:column; }}
.sd-nav a{{ display:grid; grid-template-columns:46px minmax(0,1fr) auto; gap:4px; align-items:center; height:var(--rh); margin:0 -8px; padding:0 8px; border-radius:5px; text-decoration:none; font-size:clamp(12px, calc(var(--rh) * .47), 14px); font-weight:600; letter-spacing:-0.01em; color:var(--ink); white-space:nowrap; overflow:hidden; }}
.sd-nav a > span{{ font-size:clamp(10.5px, calc(var(--rh) * .4), 12px); font-weight:600; color:var(--gray); font-variant-numeric:tabular-nums; }}
.sd-nav a:hover{{ background:rgba(10,15,26,.06); }}
.sd-nav a.is-on{{ background:var(--ink); color:var(--paper); }}
.sd-nav a.is-on > span, .sd-nav a.is-on em{{ color:rgba(246,244,240,.7); }}
.sd-nav .sd-blk{{ margin-top:8px; border-top:1.5px solid var(--ink); border-radius:0; font-size:clamp(13px, calc(var(--rh) * .5), 15px); font-weight:800; letter-spacing:-0.03em; grid-template-columns:46px minmax(0,1fr) auto; }}
.sd-nav .sd-blk em{{ font-style:normal; font-size:10.5px; font-weight:600; color:var(--gray); }}
.sd-nav .sd-blk.is-on{{ border-radius:5px; }}
.sd-nav .sd-pz{{ border-top:1px dashed var(--gray); border-radius:0; }}
.sd-nav .sd-pz.is-on{{ border-radius:5px; }}
.sd-nav .sd-tl{{ height:calc(var(--rh) * .92); font-size:clamp(11.5px, calc(var(--rh) * .44), 13px); font-weight:600; }}
.sd-nav .sd-tl.is-on{{ font-weight:800; }}
.sd-tg{{ margin-top:auto; padding-top:10px; font-size:11.5px; font-weight:700; color:var(--muted); text-decoration:none; }}
.sd-tg:hover{{ color:var(--ink); text-decoration:underline; }}
[id]{{ scroll-margin-top:66px; }}
@media (min-width:1100px){{
  .topbar, .scrim, .sd-close{{ display:none; }}
  .app{{ display:grid; grid-template-columns:276px minmax(0,1fr); }}
  .side{{ position:sticky; top:0; height:100vh; width:auto; z-index:1; transform:none; transition:none; border-left:0; border-right:1.5px solid var(--ink); padding:16px 16px 14px 24px; }}
  [id]{{ scroll-margin-top:12px; }}
}}
.main{{ min-width:0; }}

/* первый экран: содержание прямо на полотне */
.toc-g{{ padding-block:18px 28px; row-gap:26px; }}
.toc-cap{{ grid-column:1/-1; display:flex; justify-content:space-between; align-items:baseline; gap:12px; margin:0; padding-bottom:10px; border-bottom:1.5px solid var(--ink); }}
.toc-cap b{{ font-size:clamp(30px, 8vw, 48px); font-weight:800; letter-spacing:-0.05em; line-height:.9; }}
.toc-cap span{{ font-size:12.5px; font-weight:600; color:var(--muted); text-align:right; }}
.toc-gen, .toc-b{{ grid-column:1/-1; display:flex; flex-direction:column; }}
.toc-k{{ margin:0 0 6px; font-size:10.5px; font-weight:700; letter-spacing:.08em; text-transform:uppercase; color:var(--gray); }}
.tc{{ display:grid; grid-template-columns:34px minmax(0,1fr); gap:8px; align-items:baseline; padding:10px 0; border-bottom:1px solid var(--grid); text-decoration:none; }}
.tc-n{{ font-size:13px; font-weight:800; color:var(--gray); font-variant-numeric:tabular-nums; }}
.tc-t{{ font-size:21px; font-weight:800; letter-spacing:-0.035em; line-height:1.02; }}
.tc-t small, .ts-t small{{ display:block; margin-top:4px; font-size:12px; font-weight:500; letter-spacing:0; line-height:1.25; color:var(--muted); }}
.tc:hover .tc-t, .ts:hover .ts-t, .tb-h:hover b{{ text-decoration:underline; text-underline-offset:3px; text-decoration-thickness:1.5px; }}
.tb-h{{ display:block; padding:0 0 10px; border-bottom:1.5px solid var(--ink); text-decoration:none; }}
.tb-h span{{ display:block; font-size:10.5px; font-weight:700; letter-spacing:.08em; text-transform:uppercase; color:var(--gray); }}
.tb-h b{{ display:block; margin:5px 0 4px; font-size:24px; font-weight:800; letter-spacing:-0.04em; line-height:1; }}
.tb-h em{{ font-style:normal; font-size:12.5px; font-weight:600; color:var(--muted); }}
.ts{{ display:grid; grid-template-columns:24px 58px minmax(0,1fr); gap:8px; align-items:baseline; padding:9px 0; border-bottom:1px solid var(--grid); text-decoration:none; }}
.ts-n{{ font-size:11.5px; font-weight:800; color:var(--gray); font-variant-numeric:tabular-nums; }}
.ts-d{{ font-size:11px; font-weight:600; color:var(--muted); line-height:1.1; }}
.ts-d b{{ display:block; font-size:14px; font-weight:800; color:var(--ink); letter-spacing:-0.02em; white-space:nowrap; }}
.ts-t{{ font-size:15.5px; font-weight:700; letter-spacing:-0.02em; line-height:1.15; }}
.toc-pz{{ grid-column:1/-1; display:grid; grid-template-columns:minmax(0,1fr) auto; gap:4px 14px; align-items:baseline; padding:12px 0; border-top:1px dashed var(--gray); border-bottom:1px dashed var(--gray); text-decoration:none; }}
.toc-pz b{{ font-size:17px; font-weight:800; letter-spacing:-0.025em; }}
.toc-pz span{{ font-size:12.5px; font-weight:600; color:var(--muted); }}
.toc-pz:hover b{{ text-decoration:underline; text-underline-offset:3px; }}
@media (min-width:900px){{
  .toc-gen{{ grid-column:1 / span 3; padding-right:24px; }}
  .toc-b1{{ grid-column:4 / span 5; }}
  .toc-pz{{ grid-column:4 / span 5; }}
  .toc-b2{{ grid-column:4 / span 5; }}
}}
@media (min-width:1360px){{
  .toc-gen{{ grid-column:1 / span 2; padding-right:20px; }}
  .toc-b1{{ grid-column:3 / span 3; padding-right:20px; }}
  .toc-b2{{ grid-column:6 / span 3; grid-row:2; }}
  .toc-pz{{ grid-column:3 / span 6; }}
}}
/* приветственный экран: на десктопе вся шапка и содержание помещаются в одну высоту окна */
@media (min-width:1100px) and (min-height:720px){{
  .head{{ padding-block:clamp(10px, 2.2vh, 20px) 0; }}
  .brand{{ font-size:clamp(40px, 7vh, 56px); padding-bottom:clamp(8px, 1.6vh, 16px); }}
  .head-text, .head-text--2{{ padding-top:0; padding-bottom:clamp(6px, 1.2vh, 12px); }}
  .toc-g{{ padding-block:clamp(8px, 1.6vh, 16px) 0; row-gap:clamp(8px, 1.6vh, 16px); }}
  .toc-cap b{{ font-size:clamp(26px, 4.4vh, 40px); }}
  .toc-cap{{ padding-bottom:6px; }}
  .toc-k{{ margin-bottom:2px; }}
  .tc{{ padding:clamp(3px, .6vh, 7px) 0; }}
  .tc-t{{ font-size:clamp(15px, 2.3vh, 19px); }}
  .tc-t small, .ts-t small{{ display:inline; margin:0 0 0 8px; font-size:12px; }}
  .tb-h{{ padding-bottom:clamp(4px, .8vh, 8px); }}
  .tb-h b{{ font-size:clamp(18px, 3.2vh, 26px); margin:2px 0; }}
  .ts{{ padding:clamp(3px, .6vh, 7px) 0; }}
  .ts-t{{ font-size:clamp(13.5px, 2.1vh, 16px); }}
  .ts-d b{{ font-size:13px; }}
  .toc-pz{{ padding:clamp(5px, .9vh, 9px) 0; }}
  .toc-pz b{{ font-size:15px; }}
  /* первый экран ровно в высоту окна: следующий раздел начинается ниже, снизу ничего не торчит */
  .first{{ min-height:100vh; min-height:100dvh; display:flex; flex-direction:column; border-bottom:1.5px solid var(--ink); }}
  .first .toc{{ flex:1 1 auto; }}
  .first .toc-g{{ padding-bottom:clamp(8px, 1.6vh, 16px); }}
}}
.word{{ position:relative; z-index:0; margin:-.1em 0 0; padding:0; font-weight:800; letter-spacing:-0.075em; line-height:.76; font-size:22vw; white-space:nowrap; width:max-content; }}
.word-wrap{{ overflow:hidden; padding-bottom:1.2vw; }}

/* разделы */
.sec-head{{ padding-block:20px 18px; }}
.sec-title{{ grid-column:span 4; font-size:clamp(32px, 8.4vw, 64px); padding-bottom:14px; }}
.sec-note{{ grid-column:span 4; }}
@media (min-width:900px){{ .sec-title{{ grid-column:span 5; padding-bottom:0; }} .sec-note{{ grid-column:6 / span 3; padding-top:6px; }} }}
.wrap{{ padding-block:18px 24px; }}
.wrap > *{{ grid-column:1/-1; }}

/* задачи бюро */
.tasks{{ list-style:none; margin:0; padding:0; }}
.tasks li{{ display:grid; grid-template-columns:1fr; gap:2px; padding:12px 0; border-top:1px solid var(--grid); }}
.tasks li:last-child{{ border-bottom:1px solid var(--grid); }}
.tk{{ font-size:20px; font-weight:800; letter-spacing:-0.035em; line-height:1.05; }}
.tz{{ font-size:14px; font-weight:600; }}
.td{{ font-size:13px; color:var(--muted); font-weight:500; }}
@media (min-width:900px){{ .tasks li{{ grid-template-columns:3fr 3fr 2fr; align-items:baseline; gap:12px; }} .tk{{ font-size:24px; }} }}

/* уровни и форматы */
.lv{{ display:inline-block; padding:3px 8px 4px; border-radius:999px; font-size:11.5px; font-weight:700; line-height:1; white-space:nowrap; }}
.lv-o{{ background:var(--powder); }} .lv-p{{ background:var(--blush); }} .lv-v{{ background:var(--cobalt); color:var(--on-dark); }} .lv-s{{ background:var(--midnight); color:var(--on-dark); }}
.fm{{ display:inline-block; padding:2px 7px 3px; border:1.5px solid var(--ink); border-radius:999px; font-size:11.5px; font-weight:700; line-height:1; }}
.fm-on{{ border-style:dashed; }}
.levels{{ display:grid; gap:10px; margin-top:16px; }}
.lvd{{ display:grid; grid-template-columns:96px minmax(0,1fr); gap:10px; align-items:baseline; }}
.lvd .lv{{ justify-self:start; }}
.lvd p{{ margin:0; font-size:13.5px; color:var(--muted); font-weight:500; line-height:1.3; }}
@media (min-width:900px){{ .levels{{ grid-template-columns:repeat(3, minmax(0,1fr)); gap:20px; }} .lvd{{ grid-template-columns:1fr; gap:8px; }} }}

/* расписание */
.cal{{ margin:0 0 26px; padding:20px 22px 20px; border:1.5px solid var(--ink); border-radius:14px; background:#fff; display:grid; grid-template-columns:minmax(0,1fr) minmax(0,1.15fr); gap:18px 36px; align-items:start; }}
.cal-k{{ margin:0 0 6px; font-size:11px; font-weight:700; letter-spacing:.08em; text-transform:uppercase; color:var(--muted); }}
.cal h3{{ margin:0 0 8px; font-size:22px; font-weight:800; letter-spacing:-0.03em; line-height:1.1; }}
.cal-lead{{ margin:0 0 14px; max-width:420px; }}
.cal-btn{{ display:inline-flex; align-items:center; height:40px; padding:0 22px; border-radius:999px; background:var(--ink); border:1.5px solid var(--ink); color:#F6F4F0; font-size:14px; font-weight:700; text-decoration:none; }}
.cal-btn:hover{{ background:#1E2636; }}
.cal-r{{ min-width:0; }}
.cal-r h4{{ margin:0 0 8px; font-size:13px; font-weight:800; letter-spacing:-0.01em; }}
.cal-url{{ display:flex; align-items:stretch; gap:8px; margin:0 0 12px; }}
.cal-url input{{ flex:1; min-width:0; height:38px; padding:0 14px; border:1.5px solid var(--grid); border-radius:999px; background:#F6F4F0; font:600 13px/1 inherit; color:var(--ink); }}
.cal-copy{{ flex:none; height:38px; padding:0 16px; border:1.5px solid var(--ink); border-radius:999px; background:#fff; color:var(--ink); font:700 13px/1 inherit; cursor:pointer; }}
.cal-copy:hover{{ background:var(--ink); color:#F6F4F0; }}
.cal-how{{ margin:0; padding-left:18px; }}
.cal-how li{{ margin:0 0 3px; }}
@media (max-width:760px){{ .cal{{ grid-template-columns:1fr; padding:16px; }} .cal-url{{ flex-wrap:wrap; }} }}
.sch{{ width:100%; border-collapse:collapse; font-size:14px; }}
.sch th{{ text-align:left; font-size:11px; font-weight:700; letter-spacing:.06em; text-transform:uppercase; color:var(--muted); padding:0 10px 8px 0; border-bottom:1.5px solid var(--ink); }}
.sch td{{ padding:12px 10px 12px 0; border-bottom:1px solid var(--grid); vertical-align:top; }}
.sch small{{ display:block; margin-top:3px; font-size:11.5px; color:var(--muted); font-weight:500; }}
.sch .tm{{ font-weight:700; font-variant-numeric:tabular-nums; white-space:nowrap; }}
.sch .c-d b{{ white-space:nowrap; }}
.sch .c-n a{{ font-weight:700; text-decoration:none; }}
.sch .c-n a:hover{{ text-decoration:underline; text-underline-offset:3px; }}
.sch .c-n .g{{ color:var(--muted); font-weight:500; }}
.r-blk td{{ padding:22px 0 10px; border-bottom:1.5px solid var(--ink); }}
.r-blk span{{ display:block; font-size:11px; font-weight:700; letter-spacing:.06em; text-transform:uppercase; opacity:.8; }}
.r-blk b{{ font-size:22px; font-weight:800; letter-spacing:-0.035em; margin-right:10px; }}
.r-blk em{{ font-style:normal; font-size:13px; font-weight:600; white-space:nowrap; display:inline-block; }}
.r-pause td{{ padding:12px 0; font-size:13.5px; border-top:1px dashed var(--gray); border-bottom:1px dashed var(--gray); }}
.r-res td{{ padding:10px 0; font-size:13.5px; color:var(--muted); }}
.r-pre td{{ color:var(--ink); }} .r-pre a{{ font-weight:700; }}
@media (max-width:899px){{
  .sch, .sch tbody, .sch tr, .sch td{{ display:block; width:100%; }}
  .sch thead{{ display:none; }}
  .sch tr{{ padding:12px 0; border-bottom:1px solid var(--grid); }}
  .sch tr.r-blk, .sch tr.r-pause, .sch tr.r-res{{ padding:0; border:0; margin-top:8px; }}
  .sch td{{ border:0; padding:2px 0; }}
  .sch tr:not(.r-blk):not(.r-pause):not(.r-res){{ display:grid; grid-template-columns:auto auto 1fr; gap:4px 10px; align-items:baseline; }}
  .sch .c-d{{ grid-column:1; }} .sch .c-t{{ grid-column:2; }} .sch .c-f{{ grid-column:3; justify-self:end; }}
  .sch .c-t small{{ display:none; }}
  .sch .c-n, .sch .c-l, .sch .c-w{{ grid-column:1/-1; }}
  .sch .c-n a{{ font-size:17px; }}
  .sch tr.r-blk td{{ padding:18px 0 8px; }} .sch tr.r-pause td, .sch tr.r-res td{{ padding:10px 0; }}
}}
.sch-note{{ margin:12px 0 0; }}

/* принципы и ведущие */
.prs{{ display:grid; grid-template-columns:repeat(var(--cols), minmax(0,1fr)); }}
.pr, .pp{{ grid-column:span 4; padding:16px 14px 18px 0; border-top:1px solid var(--grid); }}
.pr small{{ font-size:10.5px; font-weight:600; color:var(--gray); }}
.pr b, .pp b{{ display:block; margin:6px 0 6px; font-size:20px; font-weight:800; letter-spacing:-0.035em; line-height:1; }}
.pr p, .pp p{{ margin:0; font-size:13.5px; line-height:1.32; color:var(--muted); font-weight:500; }}
@media (min-width:900px){{ .pr{{ grid-column:span 2; min-height:calc(var(--row) * 1.5); }} .pp{{ grid-column:span 2; }} .pp:first-child{{ grid-column:span 4; }} }}

/* подготовка рабочих мест */
.prep{{ width:100%; border-collapse:collapse; font-size:14px; }}
.prep th{{ text-align:left; font-size:11px; font-weight:700; letter-spacing:.06em; text-transform:uppercase; color:var(--muted); padding:0 10px 8px 0; border-bottom:1.5px solid var(--ink); }}
.prep td{{ padding:11px 12px 11px 0; border-bottom:1px solid var(--grid); vertical-align:top; }}
.prep td:first-child{{ font-weight:600; }}
.prep .nw{{ white-space:nowrap; font-weight:700; }}
@media (max-width:899px){{
  .prep thead{{ display:none; }}
  .prep, .prep tbody, .prep tr, .prep td{{ display:block; }}
  .prep tr{{ padding:10px 0; border-bottom:1px solid var(--grid); }}
  .prep td{{ border:0; padding:1px 0; }}
  .prep td:nth-child(2){{ color:var(--muted); font-size:13px; }}
  .prep td:nth-child(3)::before{{ content:'Готово к: '; font-weight:500; color:var(--muted); }}
}}
.note{{ margin:14px 0 0; padding:10px 12px; border-left:3px solid var(--azure); background:rgba(26,130,255,.06); font-size:13.5px; line-height:1.35; font-weight:500; }}

/* правила данных — полночная полоса */
.dark{{ background-color:var(--midnight); color:var(--on-dark); border-bottom:0; }}
.dk{{ padding-block:22px 26px; row-gap:16px; }}
.dk-k{{ grid-column:span 4; }}
.dk-k .small{{ color:rgba(246,244,240,.75); }}
.dk-mark{{ display:block; font-size:clamp(64px, 18vw, 120px); font-weight:800; letter-spacing:-0.07em; line-height:.8; margin-top:10px; }}
.dk-title{{ grid-column:span 4; font-size:clamp(34px, 9vw, 60px); }}
.dk-title .g{{ color:var(--on-dark-2); }}
.dk-list{{ grid-column:span 4; }}
.dark .results li{{ color:var(--on-dark); font-weight:600; }}
.dark .results li::before{{ background:var(--blush); color:var(--midnight); }}
@media (min-width:900px){{ .dk-k{{ grid-column:span 2; }} .dk-mark{{ font-size:84px; }} .dk-title{{ grid-column:3 / span 5; }} .dk-list{{ grid-column:3 / span 5; }} }}

/* списки */
.results{{ list-style:none; margin:0; padding:0; display:flex; flex-direction:column; gap:8px; counter-reset:r; }}
.results li{{ display:grid; grid-template-columns:22px minmax(0,1fr); gap:8px; align-items:start; font-size:14px; font-weight:600; line-height:1.25; letter-spacing:-0.01em; }}
.results li::before{{ counter-increment:r; content:counter(r); display:grid; place-items:center; width:20px; height:20px; border-radius:50%; background:var(--ink); color:var(--paper); font-size:11px; font-weight:800; }}
.mns{{ display:flex; flex-direction:column; gap:44px; max-width:880px; }}
.mn{{ border-top:2px solid var(--ink); padding-top:14px; }}
.mn h3{{ margin:0 0 8px; font-size:26px; letter-spacing:-0.03em; line-height:1.1; }}
.mn-lead{{ font-size:16px; font-weight:500; line-height:1.4; margin:0 0 18px; max-width:62ch; }}
.mn-s{{ margin:0 0 20px; }}
.mn-s h4{{ margin:0 0 8px; font-size:18px; letter-spacing:-0.02em; }}
.mn-fold{{ border:1px solid var(--line,#ccc); border-radius:8px; padding:10px 14px; }}
.mn-fold summary{{ cursor:pointer; font-weight:600; font-size:17px; padding:4px 0; }}
.mn-fold[open] summary{{ margin-bottom:10px; }}
.mn-s p{{ font-size:15px; line-height:1.45; margin:0 0 9px; max-width:66ch; }}
.mn-note{{ font-size:14px; padding:8px 12px; background:var(--powder,#E6EEF5); border-radius:8px; }}
.mn-s .sq{{ margin:8px 0 10px; }}
.mn-s .sq li{{ font-size:15px; line-height:1.4; }}
.mn-toc{{ margin-bottom:6px; }}
.mn-pt{{ margin:12px 0 2px; font-size:14px; }}
.mn-s .cp{{ margin:10px 0; }}
.tls{{ display:grid; grid-template-columns:repeat(auto-fit,minmax(min(100%,340px),1fr)); gap:22px 28px; }}
.tl{{ border-top:1.5px solid var(--ink); padding-top:12px; }}
.emb-fr{{ display:block; width:100%; height:min(88vh,1100px); min-height:620px; border:1px solid #d9d3c6; border-radius:12px; background:#F6F4F0; margin-top:10px; }}
.tl h3{{ margin:0 0 6px; font-size:19px; letter-spacing:-0.02em; }}
.tl .small{{ margin-bottom:10px; max-width:60ch; }}
.sq{{ list-style:none; margin:0; padding:0; display:flex; flex-direction:column; gap:7px; }}
.sq li{{ display:grid; grid-template-columns:14px minmax(0,1fr); gap:8px; font-size:14px; line-height:1.28; font-weight:500; }}
.sq li::before{{ content:''; width:10px; height:10px; border:1.5px solid var(--ink); margin-top:3px; }}

/* занятия */
.ses{{ padding-block:0; }}
.ses-g{{ padding-block:26px 30px; row-gap:20px; }}
.ses-n{{ grid-column:span 4; display:flex; align-items:center; gap:10px; }}
.nn{{ font-size:56px; font-weight:800; letter-spacing:-0.07em; line-height:.8; }}
.bt{{ display:inline-block; padding:4px 9px 5px; border-radius:999px; font-size:11.5px; font-weight:700; line-height:1; }}
.bt.b1{{ background:var(--blush); }} .bt.b2{{ background:var(--powder); }}
.ses-main{{ grid-column:span 4; display:flex; flex-direction:column; gap:16px; }}
.ses-side{{ grid-column:span 4; display:flex; flex-direction:column; gap:14px; }}
@media (min-width:900px){{
  .ses-g{{ row-gap:0; }}
  .ses-n{{ grid-column:span 1; flex-direction:column; align-items:flex-start; }}
  .nn{{ font-size:64px; }}
  .ses-main{{ grid-column:2 / span 4; padding-right:28px; }}
  .ses-side{{ grid-column:6 / span 3; }}
}}
.skick{{ margin:0; font-size:13px; font-weight:600; color:var(--muted); }}
.skick b{{ color:var(--ink); }}
.pre{{ white-space:nowrap; }}
.ses-title{{ font-size:clamp(32px, 8.4vw, 52px); }}
.ses-title .g{{ display:block; margin-top:6px; font-size:.56em; letter-spacing:-0.035em; line-height:1; }}
.facts{{ display:grid; grid-template-columns:repeat(2, minmax(0,1fr)); gap:12px 12px; margin:0; }}
.facts dt{{ margin:0 0 3px; font-size:12.5px; font-weight:800; letter-spacing:-0.01em; }}
.facts dd{{ margin:0; font-size:13.5px; line-height:1.28; font-weight:500; color:var(--muted); }}
@media (min-width:900px){{ .facts{{ grid-template-columns:repeat(4, minmax(0,1fr)); }} }}
.why p{{ margin:0; font-size:15px; line-height:1.42; font-weight:500; max-width:62ch; }}
.flow ol{{ list-style:none; margin:0; padding:0; border-top:1px solid var(--grid); }}
.flow li{{ display:grid; grid-template-columns:92px minmax(0,1fr) auto; gap:4px 12px; align-items:baseline; padding:9px 0; border-bottom:1px solid var(--grid); font-size:14px; line-height:1.3; }}
.flow .ft{{ font-weight:700; font-variant-numeric:tabular-nums; white-space:nowrap; }}
.flow .fw{{ font-weight:500; }}
.flow li.brk .fw{{ color:var(--muted); }}
.who{{ font-size:11px; font-weight:700; color:var(--muted); white-space:nowrap; }}
.who-s{{ color:var(--ink); background:var(--blush); padding:2px 7px 3px; border-radius:999px; }}
@media (max-width:520px){{ .flow li{{ grid-template-columns:1fr auto; }} .flow .ft{{ grid-column:1; }} .flow .who{{ grid-column:2; grid-row:1; }} .flow .fw{{ grid-column:1/-1; }} }}
.box{{ padding:14px; background:rgba(246,244,240,.85); border:1.5px solid var(--ink); }}
.box p{{ margin:0; font-size:14px; line-height:1.32; font-weight:500; }}
.mbox .mk{{ margin:10px 0 6px; font-size:11px; font-weight:800; letter-spacing:.06em; text-transform:uppercase; color:var(--gray); }}
.mbox h4 + .mk{{ margin-top:0; }}
.mlink{{ display:inline-block; margin-top:12px; font-size:13px; font-weight:700; color:var(--ink); text-underline-offset:3px; }}
/* материалы бюро */
.mts{{ display:flex; flex-direction:column; }}
.mt{{ display:grid; grid-template-columns:1fr; gap:10px; padding:16px 0; border-bottom:1px solid var(--grid); }}
.mt-h{{ display:none; }}
.mt .mk{{ margin:0 0 6px; font-size:11px; font-weight:800; letter-spacing:.06em; text-transform:uppercase; color:var(--gray); }}
.mt-s{{ display:flex; flex-direction:column; gap:3px; text-decoration:none; }}
.mt-n{{ font-size:28px; font-weight:800; letter-spacing:-0.06em; line-height:.9; }}
.mt-d{{ font-size:12.5px; font-weight:600; color:var(--muted); }}
.mt-s b{{ font-size:17px; font-weight:800; letter-spacing:-0.025em; line-height:1.1; }}
.mt-s:hover b{{ text-decoration:underline; text-underline-offset:3px; }}
.mt-l{{ list-style:none; margin:0; padding:0; display:flex; flex-direction:column; gap:9px; }}
.mt-l li{{ display:grid; grid-template-columns:minmax(0,1fr) auto; gap:2px 12px; align-items:baseline; }}
.mt-l b{{ font-size:15px; font-weight:800; letter-spacing:-0.02em; }}
.mt-l span:not(.mw){{ grid-column:1; font-size:13px; line-height:1.3; font-weight:500; color:var(--muted); }}
.mw{{ grid-column:2; grid-row:1; font-size:11.5px; font-weight:700; color:var(--muted); white-space:nowrap; }}
a.mw{{ color:var(--ink); text-underline-offset:3px; }}
.mw-ok{{ background:var(--powder); padding:2px 8px 3px; border-radius:999px; text-decoration:none; }}
@media (min-width:900px){{
  .mt{{ grid-template-columns:2fr 5fr 3fr; gap:24px; }}
  .mt-h{{ display:grid; padding:0 0 8px; border-bottom:1.5px solid var(--ink); font-size:11px; font-weight:800; letter-spacing:.06em; text-transform:uppercase; color:var(--gray); }}
  .mt .mk{{ display:none; }}
}}
@media (max-width:520px){{ .mt-l li{{ grid-template-columns:1fr; }} .mw{{ grid-column:1; grid-row:auto; margin-top:2px; }} }}
/* пошагово на занятии */
.px{{ padding-block:4px 34px; border-top:1px dashed var(--grid); }}
.px-k{{ grid-column:span 4; padding-top:18px; }}
.px-k .mk{{ font-size:11px; font-weight:800; letter-spacing:.06em; text-transform:uppercase; color:var(--gray); }}
.px-m{{ grid-column:span 4; display:flex; flex-direction:column; gap:16px; padding-top:10px; }}
@media (min-width:900px){{ .px-k{{ grid-column:span 1; }} .px-m{{ grid-column:2 / span 6; padding-top:18px; }} }}
.px-h{{ margin:0; font-size:24px; font-weight:800; letter-spacing:-0.035em; line-height:1.05; }}
.px-lead{{ margin:0; font-size:15px; line-height:1.42; font-weight:500; max-width:68ch; }}
.px-sec h4{{ margin-bottom:8px; }}
.px-note{{ margin:8px 0 0; font-size:13px; line-height:1.35; font-weight:500; color:var(--muted); max-width:70ch; }}
.st-list{{ margin:6px 0 0; padding-left:20px; display:flex; flex-direction:column; gap:6px; font-size:14px; line-height:1.4; font-weight:500; }}
.px-st{{ padding:12px 14px; border:1px dashed var(--gray); }}
.px-fix{{ margin:0; padding:12px 14px; background:var(--cell); font-size:14px; line-height:1.4; font-weight:600; }}
.pass{{ width:100%; border-collapse:collapse; font-size:14px; }}
.pass th, .pass td{{ text-align:left; vertical-align:top; padding:7px 0; border-bottom:1px solid var(--grid); line-height:1.3; }}
.pass th{{ width:34%; padding-right:12px; font-weight:800; }}
.pass td{{ font-weight:500; }}
.fls{{ list-style:none; margin:0; padding:0; display:grid; grid-template-columns:1fr; gap:10px; }}
@media (min-width:700px){{ .fls{{ grid-template-columns:repeat(2, minmax(0,1fr)); }} }}
.fls li{{ display:flex; flex-direction:column; gap:4px; }}
.fl{{ display:flex; flex-direction:column; gap:3px; padding:10px 12px; border:1.5px solid var(--ink); text-decoration:none; color:var(--ink); background:#fff; }}
.fl:hover{{ background:var(--powder); }}
.fl b{{ font-size:14.5px; font-weight:800; letter-spacing:-0.015em; }}
.fl span{{ font-size:12px; font-weight:700; color:var(--muted); }}
.fls small{{ font-size:12px; line-height:1.3; color:var(--muted); font-weight:500; }}
.steps{{ list-style:none; margin:0; padding:0; display:flex; flex-direction:column; border-top:1.5px solid var(--ink); }}
.st{{ display:grid; grid-template-columns:34px minmax(0,1fr); gap:12px; padding:14px 0; border-bottom:1px solid var(--grid); }}
.st-n{{ display:grid; place-items:center; width:28px; height:28px; border-radius:50%; background:var(--ink); color:var(--paper); font-size:13px; font-weight:800; }}
.st-demo .st-n{{ background:var(--cobalt); font-size:11px; }}
.st-b{{ display:flex; flex-direction:column; gap:8px; min-width:0; }}
.st-b p{{ margin:0; font-size:14.5px; line-height:1.4; font-weight:500; max-width:70ch; }}
.st-t{{ display:flex; flex-wrap:wrap; align-items:baseline; gap:4px 10px; }}
.st-t b{{ font-size:17px; font-weight:800; letter-spacing:-0.025em; }}
.st-tm{{ font-size:11.5px; font-weight:700; padding:2px 8px 3px; border-radius:999px; background:var(--blush); white-space:nowrap; }}
.st-c{{ color:var(--muted); }}
.st-c b{{ color:var(--ink); }}
.cp{{ position:relative; border:1.5px solid var(--ink); background:#fff; }}
.cp pre{{ margin:0; padding:12px 14px 48px; white-space:pre-wrap; word-break:break-word; font:500 14px/1.45 "Inter Tight", system-ui, sans-serif; }}
.cp-b{{ position:absolute; right:8px; bottom:8px; appearance:none; border:0; border-radius:999px; padding:8px 14px 9px; background:var(--ink); color:var(--paper); font:700 12.5px/1 "Inter Tight", system-ui, sans-serif; cursor:pointer; }}
.cp-b.ok{{ background:var(--cobalt); }}
@media print{{ .cp-b{{ display:none; }} .cp pre{{ padding-bottom:12px; }} .fl span{{ display:none; }} }}
.blk-head{{ padding-block:22px 20px; }}
.blk-head .bh-k{{ grid-column:span 4; }}
.blk-head .bh-t{{ grid-column:span 4; font-size:clamp(36px, 10vw, 72px); }}
.blk-head{{ border-top:3px solid var(--ink); }}
@media (min-width:900px){{ .blk-head .bh-k{{ grid-column:span 2; padding-top:8px; }} .blk-head .bh-t{{ grid-column:3 / span 6; }} }}

/* пауза */
.pause{{ border-top:1px dashed var(--gray); }}
.pz{{ padding-block:24px 28px; row-gap:16px; }}
.pz-k{{ grid-column:span 4; }}
.pz-mark{{ margin:8px 0 0; font-size:26px; font-weight:800; letter-spacing:-0.04em; line-height:1; }}
.pz-title{{ grid-column:span 4; font-size:clamp(34px, 9vw, 60px); }}
.pz-text{{ grid-column:span 4; margin:0; font-size:15px; line-height:1.4; font-weight:500; max-width:60ch; }}
.pz-list{{ grid-column:span 4; }}
.jr{{ margin-top:22px; grid-column:span 4; }}
.jr-h{{ margin:0 0 10px; font-size:18px; font-weight:800; letter-spacing:-0.03em; }}
.jr-w{{ overflow-x:auto; }}
.jr-t{{ width:100%; min-width:640px; border-collapse:collapse; font-size:12.5px; }}
.jr-t th{{ text-align:left; padding:6px 8px; border-bottom:1.5px solid var(--ink); font-weight:800; white-space:nowrap; }}
.jr-t td{{ padding:7px 8px; border-bottom:1px solid var(--line, #cfcac0); height:28px; }}
.jr-ex td{{ color:var(--muted); }}
.jr-n{{ margin:8px 0 0; }}
.jr-r{{ margin:10px 0 0; padding-left:18px; font-size:14px; line-height:1.4; }}
.jr-r li{{ margin:3px 0; }}
@media (min-width:900px){{ .pz-k{{ grid-column:span 2; }} .pz-title, .pz-text, .pz-list, .jr{{ grid-column:3 / span 5; }} }}

/* подвал */
.foot{{ padding-block:18px 26px; row-gap:14px; }}
.foot-a{{ grid-column:span 2; }} .foot-b{{ grid-column:span 2; }} .foot-c{{ grid-column:span 4; }}
.foot-a p, .foot-b p{{ margin:0; font-size:13px; font-weight:700; letter-spacing:-0.01em; }}
.foot-b p{{ color:var(--gray); }}
.btn{{ display:inline-flex; align-items:center; gap:10px; min-height:44px; padding:0 18px; border-radius:999px; font-size:14px; font-weight:700; text-decoration:none; border:1.5px solid var(--ink); background:var(--ink); color:var(--paper); margin-top:10px; }}
.btn:hover{{ background:var(--ink-hover); }}
@media (min-width:900px){{ .foot-a{{ grid-column:span 1; }} .foot-b{{ grid-column:span 1; }} .foot-c{{ grid-column:4 / span 4; }} }}

/* вход выполнен: страница проявляется, заголовок переливается, меню оживает по пунктам, искры у заголовка */
html.fx .main{{ animation:fx-in .9s ease both; }}
html.fx .head .brand, html.fx .head .head-text, html.fx .toc-g{{ animation:fx-up .8s cubic-bezier(.2,.7,.2,1) both; }}
html.fx .head .head-text{{ animation-delay:.2s; }} html.fx .toc-g{{ animation-delay:.35s; }}
html.fx .sd-nav a{{ animation:fx-nav .5s ease-out both; animation-delay:calc(var(--i, 0) * 30ms + .15s); }}
html.fx .head .brand .g{{ background:linear-gradient(100deg,var(--gray) 30%,#2B4FD8 41%,#1A82FF 48%,#EDC3D2 56%,#BED0EE 62%,var(--gray) 72%); background-size:320% 100%; background-position:100% 0; -webkit-background-clip:text; background-clip:text; color:transparent; -webkit-text-fill-color:transparent; animation:fx-sweep 2.2s ease-in-out .3s forwards; }}
html.fx .head .grid{{ position:relative; }}
.fx-spark{{ position:absolute; z-index:3; left:var(--x); top:var(--y); font-size:var(--s); line-height:1; color:var(--c); pointer-events:none; opacity:0; transform:translate(-50%,-50%) scale(.2); animation:fx-spark 1.4s cubic-bezier(.15,.7,.3,1) var(--d) forwards; }}
@keyframes fx-in{{ from{{ opacity:0; }} to{{ opacity:1; }} }}
@keyframes fx-up{{ from{{ opacity:0; transform:translateY(16px); }} to{{ opacity:1; transform:none; }} }}
@keyframes fx-nav{{ from{{ opacity:0; transform:translateX(-12px); }} to{{ opacity:1; transform:none; }} }}
@keyframes fx-sweep{{ to{{ background-position:0 0; }} }}
@keyframes fx-spark{{ 0%{{ opacity:1; transform:translate(-50%,-50%) scale(.2); }} 45%{{ opacity:1; }} 100%{{ opacity:0; transform:translate(calc(-50% + var(--dx)),calc(-50% + var(--dy))) scale(1) rotate(180deg); }} }}
@media (prefers-reduced-motion: reduce){{ *{{ transition:none !important; }} html{{ scroll-behavior:auto; }} }}
@media print{{
  .band{{ background-image:none !important; }}
  .topbar, .side, .scrim, .word-wrap, .btn{{ display:none !important; }} .app{{ display:block !important; }}
  .ses, .box, .pr, .tasks li{{ break-inside:avoid; }}
  .dark{{ background:#fff !important; color:var(--ink) !important; }}
  .dark .results li{{ color:var(--ink); }} .dk-title .g{{ color:var(--gray); }}
  body{{ font-size:12px; }}
}}
{ENV_CSS}</style>
</head>
<body>
{ENV_BAR}
<div class="topbar">
  <a class="tb-brand" href="#top">ИСП × AI2ARCH</a>
  <span class="tb-cur" id="tbCur">Содержание</span>
  <button class="tb-btn" type="button" aria-controls="side" aria-expanded="false"><svg viewBox="0 0 14 14" aria-hidden="true"><path d="M1 3h12M1 7h12M1 11h12" stroke="currentColor" stroke-width="2"/></svg>Содержание</button>
</div>
<div class="app">
{side_aside()}
<main class="main" id="top">

<div class="first">
<header class="band head">
  <div class="grid">
    <h1 class="display brand">ИСП × AI2ARCH <span class="g">Рабочая среда бюро</span></h1>
    <p class="small head-text">Всё для&nbsp;работы бюро ИСП с&nbsp;ИИ в&nbsp;одном месте: правила, рабочие пособия по&nbsp;темам, инструменты в&nbsp;меню сверху и&nbsp;расписание занятий.</p>
    <p class="small head-text head-text--2"><b>Время московское.</b> Час занятия&nbsp;— астрономический, 60&nbsp;минут. Блок&nbsp;2, февраль 2027 года&nbsp;— даты ориентировочные.</p>
  </div>
</header>

<section class="band toc" id="toc" aria-labelledby="toc-h">
  <div class="grid toc-g">
    <h2 class="toc-cap" id="toc-h"><b>Содержание</b><span>{n_ses} занятий · 7&nbsp;декабря&nbsp;— 24&nbsp;февраля</span></h2>
    <nav class="toc-gen" aria-label="Общие разделы"><p class="toc-k">Общее</p>{toc_general()}</nav>
    {toc_block(1)}
    <a class="toc-pz" href="#pause"><b>Пауза между блоками: задание на&nbsp;живых проектах</b><span>{t(PAUSE["range"])}</span></a>
    {toc_block(2)}
  </div>
</section>
</div>

<section aria-labelledby="tasks-h" id="tasks">
  <div class="band sec-head"><div class="grid">
    <h2 class="display sec-title" id="tasks-h">Задачи бюро <span class="g">и&nbsp;где они решаются</span></h2>
  </div></div>
  <div class="band"><div class="grid wrap"><ul class="tasks">{tasks}</ul></div></div>
</section>

<section aria-labelledby="schedule-h" id="schedule">
  <div class="band sec-head"><div class="grid">
    <h2 class="display sec-title" id="schedule-h">Расписание <span class="g">двух блоков</span></h2>
    <p class="small sec-note"><b>Время московское,</b> час&nbsp;— астрономический, 60&nbsp;минут. Блок&nbsp;2, февраль 2027 года&nbsp;— даты ориентировочные. Название занятия ведёт к&nbsp;его описанию.</p>
  </div></div>
  <div class="band"><div class="grid wrap">
    <div class="cal" id="cal">
      <div class="cal-l">
        <p class="cal-k">Календарь занятий</p>
        <h3>Добавьте расписание в&nbsp;свой календарь</h3>
        <p class="small cal-lead">7&nbsp;занятий первого блока (7–16&nbsp;декабря) с&nbsp;московским временем, ведущими и&nbsp;ссылкой на&nbsp;описание. Февральские занятия добавятся в&nbsp;этот же календарь позже, подписываться заново не&nbsp;нужно. Если даты сдвинутся, календарь обновится сам.</p>
        <a class="cal-btn" href="webcal://{ICS_URL}">Подписаться на календарь</a>
      </div>
      <div class="cal-r">
        <h4>Не открылось? Добавьте по&nbsp;адресу</h4>
        <div class="cal-url"><input id="calUrl" type="text" readonly value="https://{ICS_URL}" aria-label="Адрес календаря"><button type="button" class="cal-copy" id="calCopy">Скопировать</button></div>
        <ol class="small cal-how">
          <li>Скопируйте адрес.</li>
          <li>В&nbsp;календаре (Apple, Google, Outlook) выберите «Добавить календарь по&nbsp;ссылке (URL)».</li>
          <li>Вставьте адрес и&nbsp;подтвердите.</li>
        </ol>
      </div>
    </div>
    <table class="sch">
      <thead><tr><th>Дата</th><th>Время</th><th>Формат</th><th>Занятие</th><th>Глубина</th><th>Ведёт · участники</th></tr></thead>
      <tbody>
{sched_rows()}
      </tbody>
    </table>
    <div class="levels">{levels}</div>
  </div></div>
</section>

<section aria-labelledby="how-h" id="how">
  <div class="band sec-head"><div class="grid">
    <h2 class="display sec-title" id="how-h">Как устроено <span class="g">обучение</span></h2>
    <p class="small sec-note">Показываем приём&nbsp;— вы делаете на&nbsp;своём объекте&nbsp;— проверяем результат и&nbsp;замеряем время.</p>
  </div></div>
  <div class="band"><div class="grid wrap"><div class="prs">{princ}</div></div></div>
  <div class="band"><div class="grid wrap"><h4>Кто ведёт</h4><div class="prs">{people}</div></div></div>
</section>

<section aria-labelledby="prep-h" id="prep">
  <div class="band sec-head"><div class="grid">
    <h2 class="display sec-title" id="prep-h">Подготовка <span class="g">рабочих мест</span></h2>
    <p class="small sec-note">Все занятия проходят на&nbsp;компьютерах бюро. Ответственный в&nbsp;бюро ставит программы к&nbsp;указанной дате, на&nbsp;Старте проверяем всё вместе.</p>
  </div></div>
  <div class="band"><div class="grid wrap">
    <table class="prep"><thead><tr><th>Что подготовить</th><th>Для каких занятий</th><th>Готово к</th></tr></thead><tbody>{prep}</tbody></table>
    <p class="note">{t(PREP_NOTE)}</p>
  </div></div>
</section>

<section class="band dark" id="rules" aria-labelledby="rules-h">
  <div class="grid dk">
    <div class="dk-k"><p class="small">Обязательно для&nbsp;всех участников</p><span class="dk-mark">{len(RULES)}</span></div>
    <h2 class="display dk-title" id="rules-h">Правила работы <span class="g">с&nbsp;данными в&nbsp;ИИ</span></h2>
    <ol class="results dk-list">{rules}</ol>
  </div>
</section>

{materials_section()}
{manuals_section()}
{tools_section()}

<section aria-labelledby="b1-h" id="block1">
  <div class="band blk-head b1"><div class="grid">
    <p class="small bh-k"><b>Блок 1 · {t(BLOCKS[1]["when"])}</b><br>{t(BLOCKS[1]["range"])} · {BLOCKS[1]["hours"]}&nbsp;ч очно</p>
    <h2 class="display bh-t" id="b1-h">{t(BLOCKS[1]["name"])}</h2>
  </div></div>
  {cards1}
</section>

{pause_band()}

<section aria-labelledby="b2-h" id="block2">
  <div class="band blk-head b2"><div class="grid">
    <p class="small bh-k"><b>Блок 2 · {t(BLOCKS[2]["when"])}</b><br>{t(BLOCKS[2]["range"])} · {BLOCKS[2]["hours"]}&nbsp;ч очно</p>
    <h2 class="display bh-t" id="b2-h">{t(BLOCKS[2]["name"])}</h2>
  </div></div>
  {cards2}
</section>

<footer class="band">
  <div class="grid foot">
    <div class="foot-a"><p>ИСП × AI2ARCH</p></div>
    <div class="foot-b"><p>Лаборатория проектного интеллекта</p></div>
    <div class="foot-c">
      <p class="small"><b>Вопросы по&nbsp;программе, переносы и&nbsp;материалы&nbsp;— Александр Кулешов.</b></p>
      <p class="small" style="margin-top:6px">Рабочая среда для&nbsp;сотрудников ИСП. Материалы занятий бюро использует внутри компании.</p>
      <a class="btn" href="https://t.me/alkuleshov" rel="noopener" target="_blank">Telegram @alkuleshov</a>
    </div>
  </div>
  <div class="word-wrap"><p class="word" aria-hidden="true">ИСП×AI2ARCH</p></div>
</footer>
</main>
</div>
<div class="scrim" aria-hidden="true"></div>

<script>
/* Проявление после ввода пароля: номера пунктов меню для задержки и искры у заголовка */
(function(){{
  var root=document.documentElement; if(!root.classList.contains('fx')) return;
  [].forEach.call(document.querySelectorAll('.sd-nav a'), function(a,i){{ a.style.setProperty('--i', i); }});
  var g=document.querySelector('.head .brand .g'), box=document.querySelector('.head .grid');
  if(g&&box){{
    var C=['#2B4FD8','#1A82FF','#EDC3D2','#BED0EE','#13234B'], G=['✦','✧','✦','•'];
    var br=box.getBoundingClientRect(), gr=g.getBoundingClientRect();
    for(var i=0;i<26;i++){{
      var a=Math.random()*Math.PI*2, r=60+Math.random()*170, s=document.createElement('span');
      s.className='fx-spark'; s.textContent=G[i%G.length];
      s.style.cssText='--x:'+(gr.left-br.left+Math.random()*gr.width)+'px;--y:'+(gr.top-br.top+Math.random()*gr.height)+'px;--dx:'+Math.round(Math.cos(a)*r)+'px;--dy:'+Math.round(Math.sin(a)*r*.6-20)+'px;--s:'+(10+Math.random()*16)+'px;--c:'+C[i%C.length]+';--d:'+(.25+Math.random()*.6)+'s';
      box.appendChild(s);
    }}
  }}
  setTimeout(function(){{ root.classList.remove('fx'); [].forEach.call(document.querySelectorAll('.fx-spark'), function(s){{ s.remove(); }}); }}, 3200);
}})();
(function(){{
  var c=document.getElementById('calCopy'), u=document.getElementById('calUrl'); if(!c||!u) return;
  u.addEventListener('focus', function(){{ u.select(); }});
  c.addEventListener('click', function(){{
    function ok(){{ c.textContent='Скопировано'; setTimeout(function(){{ c.textContent='Скопировать'; }}, 2500); }}
    if(navigator.clipboard){{ navigator.clipboard.writeText(u.value).then(ok).catch(function(){{ u.select(); }}); }} else {{ u.select(); try{{ document.execCommand('copy'); ok(); }}catch(e){{}} }}
  }});
}})();
/* Кнопки «Скопировать» у запросов */
(function(){{
  [].forEach.call(document.querySelectorAll('.cp-b'), function(b){{
    b.addEventListener('click', function(){{
      var pre=b.parentNode.querySelector('pre'), txt=pre.textContent;
      function ok(){{ b.textContent='Скопировано'; b.classList.add('ok'); setTimeout(function(){{ b.textContent='Скопировать'; b.classList.remove('ok'); }}, 2500); }}
      function sel(){{ var r=document.createRange(); r.selectNodeContents(pre); var w=window.getSelection(); w.removeAllRanges(); w.addRange(r); try{{ if(document.execCommand('copy')) ok(); }}catch(e){{}} }}
      if(navigator.clipboard && window.isSecureContext){{ navigator.clipboard.writeText(txt).then(ok, sel); }} else {{ sel(); }}
    }});
  }});
}})();
/* Марка растягивается ровно на ширину полосы */
(function(){{
  var w=document.querySelector('.word'); if(!w) return;
  function fit(){{ w.style.fontSize='100px'; var box=w.parentNode.clientWidth; var k=box/w.scrollWidth; w.style.fontSize=(100*k)+'px'; }}
  fit(); window.addEventListener('resize', fit);
  if(document.fonts&&document.fonts.ready) document.fonts.ready.then(fit);
}})();
/* Меню: открытие на телефоне и подсветка текущего раздела */
(function(){{
  var body=document.body, btn=document.querySelector('.tb-btn'), side=document.getElementById('side'), cur=document.getElementById('tbCur');
  function open(v){{ body.classList.toggle('nav-open', v); btn.setAttribute('aria-expanded', v?'true':'false'); }}
  btn.addEventListener('click', function(){{ open(!body.classList.contains('nav-open')); }});
  document.querySelector('.sd-close').addEventListener('click', function(){{ open(false); }});
  document.querySelector('.scrim').addEventListener('click', function(){{ open(false); }});
  document.addEventListener('keydown', function(e){{ if(e.key==='Escape') open(false); }});
  var links=[].slice.call(side.querySelectorAll('.sd-nav a'));
  links.forEach(function(a){{ a.addEventListener('click', function(){{ open(false); }}); }});
  var map=links.map(function(a){{ return {{a:a, el:document.getElementById(a.getAttribute('href').slice(1))}}; }}).filter(function(m){{ return m.el; }});
  var last=null, tick=false;
  function spy(){{
    tick=false; var line=Math.min(window.innerHeight*0.3, 260), on=null;
    for(var i=0;i<map.length;i++){{ if(map[i].el.getBoundingClientRect().top-line<=0) on=map[i]; }}
    if(!on) on=map[0];
    if(on===last) return; last=on;
    links.forEach(function(a){{ a.classList.remove('is-on'); a.removeAttribute('aria-current'); }});
    on.a.classList.add('is-on'); on.a.setAttribute('aria-current','location');
    cur.textContent=on.a.getAttribute('data-l')||'';
    var r=on.a.offsetTop, h=side.clientHeight;
    if(r<side.scrollTop+60 || r>side.scrollTop+h-80) side.scrollTop=Math.max(0, r-h/3);
  }}
  window.addEventListener('scroll', function(){{ if(!tick){{ tick=true; requestAnimationFrame(spy); }} }}, {{passive:true}});
  window.addEventListener('resize', spy); spy();
}})();
</script>
</body>
</html>
'''

SHELL = """<!DOCTYPE html>
<html lang="ru"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow, noarchive"><meta name="referrer" content="no-referrer"><meta name="theme-color" content="#F6F4F0">
<title>ИСП × AI2ARCH — рабочая среда</title>
<link rel="icon" type="image/x-icon" href="/favicon.ico"><link rel="icon" type="image/png" sizes="32x32" href="/favicon-32x32.png">
<link rel="stylesheet" href="/assets/fonts.css">
<style>
*{box-sizing:border-box}html,body{margin:0;min-height:100%;background:#F6F4F0;color:#0A0F1A;font-family:'Inter Tight','Helvetica Neue',Arial,sans-serif;-webkit-font-smoothing:antialiased}
.prev{position:fixed;inset:0;overflow:hidden;pointer-events:none;user-select:none;transition:opacity .7s ease}
.prev img{display:block;width:100%;height:auto;min-height:100%;object-fit:cover;object-position:top}
.prev::after{content:'';position:absolute;inset:0;background:linear-gradient(to bottom,rgba(246,244,240,.25),rgba(246,244,240,.75))}
.prev .m{display:none}
.gate{position:relative;z-index:2;min-height:100vh;min-height:100dvh;display:grid;place-items:center;padding:24px 16px}
.card{position:relative;width:min(440px,100%);padding:26px 30px 12px;background:#F6F4F0;border:1.5px solid #0A0F1A;box-shadow:0 34px 80px -24px rgba(10,15,26,.35);transition:opacity .55s ease,transform .7s cubic-bezier(.2,.7,.2,1)}
.k{display:flex;align-items:center;gap:10px;margin:0 0 16px;font-size:11px;font-weight:800;letter-spacing:.08em;text-transform:uppercase;color:#848A9A}
.k img{width:18px;height:18px;padding:4px;box-sizing:content-box;background:#0A0F1A;display:block}
h1{margin:0;font-size:34px;line-height:.98;font-weight:800;letter-spacing:-.045em}
h1 .g{display:block;color:#848A9A}
h1 .g.shine{background:linear-gradient(100deg,#848A9A 30%,#2B4FD8 41%,#1A82FF 48%,#EDC3D2 56%,#BED0EE 62%,#848A9A 72%);background-size:320% 100%;background-position:100% 0;-webkit-background-clip:text;background-clip:text;color:transparent;-webkit-text-fill-color:transparent;animation:sweep 2s ease-in-out .1s forwards}
@keyframes sweep{to{background-position:0 0}}
form{position:relative;margin-top:24px}
.pill{position:relative;overflow:hidden;display:flex;align-items:center;height:44px;padding:0 6px 0 18px;border:1.5px solid #0A0F1A;border-radius:999px;transition:border-color .5s,box-shadow .3s}
.pill:focus-within{box-shadow:0 0 0 3px rgba(26,130,255,.25)}
.pill:before{content:'';position:absolute;inset:0;z-index:0;border-radius:999px;background:linear-gradient(100deg,#13234B,#2B4FD8,#1A82FF,#6E7FE0,#2B4FD8,#13234B);background-size:300% 100%;opacity:0;transition:opacity .45s}
input{position:relative;z-index:1;flex:1 1 auto;min-width:0;height:100%;border:0;outline:0;background:transparent;padding:0;color:#0A0F1A;font:700 15px/1 'Inter Tight',Arial,sans-serif;letter-spacing:-.01em;transition:opacity .25s}
input::placeholder{color:#0A0F1A;opacity:.45}
button{position:relative;z-index:1;flex:none;width:32px;height:32px;padding:0;border:0;border-radius:50%;background:#0A0F1A;color:#F6F4F0;font:700 15px/1 'Inter Tight',Arial,sans-serif;cursor:pointer;transition:opacity .25s,transform .2s}
button:hover{transform:translateX(2px)}button:disabled{cursor:default;transform:none}
.say{position:absolute;inset:0;z-index:2;display:flex;align-items:center;justify-content:center;font:700 14px/1 'Inter Tight',Arial,sans-serif;letter-spacing:-.01em;color:#fff;text-shadow:0 1px 6px rgba(10,15,26,.35);opacity:0;pointer-events:none;transition:opacity .45s .35s}
.err{margin:9px 4px 0;min-height:15px;font-size:12.5px;line-height:1.2;font-weight:700;color:#C0392B}
form.shake{animation:shake .4s}
@keyframes shake{20%{transform:translateX(-6px)}40%{transform:translateX(5px)}60%{transform:translateX(-3px)}80%{transform:translateX(2px)}}
form.opening .pill{border-color:transparent;animation:ring 1.4s ease-out}
form.opening .pill:before{opacity:1;animation:flow 1.6s linear infinite}
form.opening input,form.opening button{opacity:0}
form.opening .say{opacity:1}
@keyframes flow{to{background-position:-300% 0}}
@keyframes ring{0%{box-shadow:0 0 0 0 rgba(26,130,255,.55)}100%{box-shadow:0 0 0 28px rgba(26,130,255,0)}}
.spark{position:absolute;z-index:3;left:var(--x);top:var(--y);font-size:var(--s);line-height:1;color:var(--c);pointer-events:none;opacity:0;transform:translate(-50%,-50%) scale(.2);animation:spark 1.3s cubic-bezier(.15,.7,.3,1) var(--d) forwards}
@keyframes spark{0%{opacity:1;transform:translate(-50%,-50%) scale(.2)}45%{opacity:1}100%{opacity:0;transform:translate(calc(-50% + var(--dx)),calc(-50% + var(--dy))) scale(1) rotate(180deg)}}
body.leave .card{opacity:0;transform:translateY(-10px) scale(1.03)}
body.leave .prev{opacity:0}
@media (max-width:700px){.prev .d{display:none}.prev .m{display:block}.card{padding:22px 20px 14px}h1{font-size:28px}input{font-size:16px}}
@media (prefers-reduced-motion:reduce){*{animation:none !important;transition:none !important}}
</style></head><body>
<div class="prev" aria-hidden="true"><img class="d" alt="" src="__PREV_D__"><img class="m" alt="" src="__PREV_M__"></div>
<main class="gate">
  <div class="card">
    <p class="k"><img src="/images/ai2arch-sign.png" alt="">Корпоративное обучение</p>
    <h1>ИСП × AI2ARCH <span class="g" id="g">Рабочая среда</span></h1>
    <form id="f" autocomplete="on">
      <div class="pill"><input id="p" name="password" type="password" placeholder="Пароль" aria-label="Пароль" autocomplete="current-password" enterkeyhint="go" required><button id="b" type="submit" aria-label="Войти">→</button></div>
      <p class="err" id="e" role="alert"></p>
    </form>
  </div>
</main>
<script>
(function(){
  var D = __PAYLOAD__;
  var d=document, f=d.getElementById('f'), er=d.getElementById('e'), bt=d.getElementById('b'), inp=d.getElementById('p');
  var calm=window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches;
  function b64(s){ var r=atob(s), a=new Uint8Array(r.length); for(var i=0;i<r.length;i++) a[i]=r.charCodeAt(i); return a; }
  async function keyFrom(pass){
    var base=await crypto.subtle.importKey('raw', new TextEncoder().encode(pass.trim()), 'PBKDF2', false, ['deriveKey']);
    return crypto.subtle.deriveKey({name:'PBKDF2', salt:b64(D.s), iterations:D.i, hash:'SHA-256'}, base, {name:'AES-GCM', length:256}, true, ['decrypt']);
  }
  async function decrypt(key){ return new TextDecoder().decode(await crypto.subtle.decrypt({name:'AES-GCM', iv:b64(D.n)}, key, b64(D.c))); }
  function show(html, fx){
    var hash=location.hash;
    try{ if(fx) sessionStorage.setItem('isp_fx','1'); }catch(x){}
    if(hash==='#toc' || hash==='#top'){ try{ history.replaceState(null,'',location.pathname+location.search); }catch(x){} }
    d.open(); d.write(html); d.close();
    if(hash && hash!=='#toc' && hash!=='#top'){ setTimeout(function(){ var el=d.getElementById(hash.slice(1)); if(el) el.scrollIntoView(); }, fx?900:60); } else { window.scrollTo(0,0); setTimeout(function(){ window.scrollTo(0,0); }, 60); }
  }
  /* искры из центра пилюли */
  function burst(n, delay){
    var C=['#2B4FD8','#1A82FF','#EDC3D2','#BED0EE','#13234B'], G=['✦','✧','✦','•'];
    var pill=f.querySelector('.pill'), fr=f.getBoundingClientRect(), pr=pill.getBoundingClientRect();
    var cx=pr.left-fr.left+pr.width/2, cy=pr.top-fr.top+pr.height/2;
    for(var i=0;i<n;i++){
      var a=Math.random()*Math.PI*2, r=80+Math.random()*160, s=d.createElement('span');
      s.className='spark'; s.textContent=G[i%G.length];
      s.style.cssText='--x:'+(cx+(Math.random()-.5)*pr.width*.8)+'px;--y:'+cy+'px;--dx:'+Math.round(Math.cos(a)*r)+'px;--dy:'+Math.round(Math.sin(a)*r*.7-30)+'px;--s:'+(10+Math.random()*14)+'px;--c:'+C[i%C.length]+';--d:'+(delay+Math.random()*.25)+'s';
      f.appendChild(s);
    }
  }
  /* пароль верный: пилюля наливается цветом, разлетаются искры, заголовок переливается, плашка уходит и проявляется пособие */
  function magic(html){
    inp.disabled=true; bt.disabled=true; er.textContent='';
    if(calm){ show(html, false); return; }
    var say=d.createElement('span'); say.className='say'; say.textContent='Входим в рабочую среду'; f.querySelector('.pill').appendChild(say);
    f.classList.add('opening');
    burst(22,0); burst(16,.45); burst(10,.95);
    d.getElementById('g').classList.add('shine');
    setTimeout(function(){ d.body.classList.add('leave'); }, 1650);
    setTimeout(function(){ show(html, true); }, 2250);
  }
  function nope(){ er.textContent='Неверный пароль'; f.classList.remove('shake'); void f.offsetWidth; f.classList.add('shake'); inp.select(); }
  f.addEventListener('submit', async function(ev){
    ev.preventDefault(); er.textContent='';
    if(!(window.crypto&&crypto.subtle)){ er.textContent='Откройте страницу по защищённой ссылке https://'; return; }
    bt.disabled=true;
    var key, html;
    try{ key=await keyFrom(inp.value); html=await decrypt(key); }
    catch(x){ bt.disabled=false; nope(); return; }
    try{ var raw=await crypto.subtle.exportKey('raw', key); sessionStorage.setItem('isp_k', btoa(String.fromCharCode.apply(null,new Uint8Array(raw)))); }catch(x){}
    magic(html);
  });
  /* повторное открытие в той же вкладке: ключ хранится до закрытия вкладки, без анимации */
  window.addEventListener('load', function(){
    try{
      var saved=sessionStorage.getItem('isp_k');
      if(saved && window.crypto && crypto.subtle){
        crypto.subtle.importKey('raw', b64(saved), {name:'AES-GCM'}, false, ['decrypt']).then(decrypt).then(function(h){ show(h, false); }, function(){ sessionStorage.removeItem('isp_k'); });
      }
    }catch(x){}
  });
})();
</script></body></html>
"""

import gate_patch
SHELL = gate_patch.apply(SHELL)  # вход один раз для всех страниц corp/

def previews(plain):
    """Размытые снимки начала страницы (размытие запечено в картинку, текст не восстановить)."""
    import base64, io
    from PIL import Image, ImageFilter
    from playwright.sync_api import sync_playwright
    tmp = "/tmp/isp_plain.html"; open(tmp, "w", encoding="utf-8").write(plain)
    out = []
    with sync_playwright() as p:
        br = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
        for w, h, tw, rad in ((1440, 1100, 1100, 6), (390, 1300, 390, 4)):
            pg = br.new_page(viewport={"width": w, "height": 900}); pg.goto("file://" + tmp); pg.wait_for_timeout(900)
            png = pg.screenshot(clip={"x": 0, "y": 0, "width": w, "height": h}, full_page=True)
            im = Image.open(io.BytesIO(png)).convert("RGB")
            im = im.resize((tw, int(im.height * tw / im.width)), Image.LANCZOS).filter(ImageFilter.GaussianBlur(rad))
            buf = io.BytesIO(); im.save(buf, "JPEG", quality=60)
            out.append("data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode())
        br.close()
    return out

def encrypt(plain, password, iters=300000):
    import base64, secrets
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
    from cryptography.hazmat.primitives import hashes
    import json
    salt, nonce = secrets.token_bytes(16), secrets.token_bytes(12)
    key = PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=salt, iterations=iters).derive(password.strip().encode("utf-8"))
    ct = AESGCM(key).encrypt(nonce, plain.encode("utf-8"), None)
    b = lambda x: base64.b64encode(x).decode()
    pd, pm = previews(plain)
    return (SHELL.replace("__PREV_D__", pd).replace("__PREV_M__", pm)
                 .replace("__PAYLOAD__", json.dumps({"s": b(salt), "n": b(nonce), "i": iters, "c": b(ct)})))

if __name__ == "__main__":
    # Пароль в репозиторий не кладём: передаётся переменной ISP_PASS при сборке.
    # Без них (или с --plain) открытая версия пишется только во временный файл для просмотра и в сайт не попадает.
    plain = build()
    pw = os.environ.get("ISP_PASS")
    if "--plain" in sys.argv or not pw:
        path = "/tmp/isp_plain.html"; open(path, "w", encoding="utf-8").write(plain)
        print("plain ->", path, "(в сайт не попадает; для публикации задайте ISP_PASS)")
    else:
        os.makedirs(os.path.dirname(OUT), exist_ok=True)
        open(OUT, "w", encoding="utf-8").write(encrypt(plain, pw))
        open(ICS_OUT, "w", encoding="utf-8", newline="").write(build_ics())
        print("ok (encrypted)", OUT, os.path.getsize(OUT))
