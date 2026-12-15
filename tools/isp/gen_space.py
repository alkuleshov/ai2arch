#!/usr/bin/env python3
"""Страница ведущего на 7 декабря → corp/space.html (под паролем, отдельным от пособия).
Источник текста: tools/isp/private/space.md (в git не попадает). Пароль: переменная ISP_SPACE_PASS."""
import os, re, sys, html
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import markdown
import gen_isp as G

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "..", "corp", "space.html")
SRC = os.path.join(HERE, "private", "space.md")

# ---- CSS пособия берём из того же генератора (единый стиль) ----
_plain = G.build()
CSS = re.search(r"<style>(.*?)</style>", _plain, re.S).group(1)

EXTRA = """
/* страница ведущего */
.sp-bar{position:sticky;top:0;z-index:50;display:flex;align-items:center;gap:6px;padding:8px var(--pad-r) 8px var(--pad);background:rgba(246,244,240,.96);-webkit-backdrop-filter:blur(8px);backdrop-filter:blur(8px);border-bottom:1.5px solid var(--ink);overflow-x:auto;white-space:nowrap;scrollbar-width:none}
.sp-bar::-webkit-scrollbar{display:none}
.sp-bar a,.sp-bar button{flex:none;display:inline-flex;align-items:center;height:34px;padding:0 13px;border-radius:999px;border:1.5px solid var(--ink);background:transparent;color:var(--ink);font:700 13px/1 var(--sans);text-decoration:none;cursor:pointer}
.sp-bar a:hover{background:rgba(10,15,26,.06)}
.sp-bar .tep{background:var(--ink);color:var(--paper)}
.sp-bar .brand-s{border:0;padding:0 8px 0 0;font-weight:800;letter-spacing:-.035em;font-size:15px}
.sp-bar .now{margin-left:auto;border:0;color:var(--muted);font-weight:600;font-variant-numeric:tabular-nums;padding:0 4px}
.sp-bar .mbtn{background:var(--paper)}
.sp-bar .mbtn[aria-expanded=true]{background:var(--ink);color:var(--paper)}
.mnu{position:fixed;z-index:60;top:52px;left:var(--pad);width:min(calc(100vw - 24px),400px);max-height:calc(100vh - 66px);overflow-y:auto;display:none;flex-direction:column;background:var(--paper);border:1.5px solid var(--ink);border-radius:14px;padding:6px;box-shadow:0 12px 32px rgba(10,15,26,.18)}
.mnu.on{display:flex}
.mnu a{display:block;padding:11px 12px;border-radius:10px;color:var(--ink);text-decoration:none;min-height:44px}
.mnu a:hover,.mnu a:active{background:rgba(10,15,26,.06)}
.mnu a b{display:block;font-size:16px;font-weight:800;letter-spacing:-.02em}
.mnu a small{display:block;margin-top:2px;font-size:12.5px;font-weight:600;color:var(--muted)}
.mnu .mn-h{margin:6px 12px 2px;padding-top:8px;border-top:1.5px solid var(--grid);font-size:11.5px;font-weight:800;letter-spacing:.08em;text-transform:uppercase;color:var(--gray)}
.mnu a.sub{padding:9px 12px 9px 22px;font-size:15px;font-weight:700;min-height:40px}
.grp{scroll-margin-top:58px}
.sp-head{padding-block:22px 6px}
.sp-head h1{margin:0;font-size:clamp(34px,7vw,58px)}
.sp-sec{padding-block:26px 30px}
.sp-in{max-width:980px}
.sp-in h2{margin:0 0 14px;font-size:clamp(26px,4.4vw,38px);font-weight:800;letter-spacing:-.045em;line-height:.96}
.sp-in h3{margin:26px 0 8px;font-size:18px;font-weight:800;letter-spacing:-.025em;padding-top:14px;border-top:1.5px solid var(--ink)}
.sp-in p,.sp-in li{font-size:15px;line-height:1.45;font-weight:500;max-width:78ch}
.sp-in ul,.sp-in ol{padding-left:20px;margin:6px 0 10px}
.sp-in blockquote{margin:10px 0;padding:10px 16px;border-left:4px solid var(--cobalt);background:var(--cell);max-width:80ch}
.sp-in blockquote p{margin:6px 0}
.sp-in table{width:100%;border-collapse:collapse;margin:10px 0 14px;font-size:13.5px;line-height:1.3}
.sp-in th{text-align:left;padding:8px 10px;background:var(--ink);color:var(--paper);font-weight:700}
.sp-in td{padding:8px 10px;border-bottom:1px solid var(--grid);vertical-align:top}
.sp-in tbody tr:nth-child(even){background:rgba(10,15,26,.025)}
.sp-in tr.is-now td{background:var(--blush);font-weight:700}
.tbl-w{overflow-x:auto;-webkit-overflow-scrolling:touch}
.tbl-w table{min-width:620px}
.sp-in code{font-size:13px}
.tep-g{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:0;border-top:1.5px solid var(--ink);border-left:1.5px solid var(--ink);margin:10px 0 18px}
@media(min-width:760px){.tep-g{grid-template-columns:repeat(4,minmax(0,1fr))}}
.tep-c{padding:12px 14px 14px;border-right:1.5px solid var(--ink);border-bottom:1.5px solid var(--ink);background:#fff}
.tep-c small{display:block;font-size:11.5px;font-weight:700;color:var(--muted);letter-spacing:0}
.tep-c b{display:block;margin-top:4px;font-size:clamp(20px,3.4vw,28px);font-weight:800;letter-spacing:-.04em;line-height:1}
.tep-c em{display:block;margin-top:5px;font-style:normal;font-size:12px;font-weight:600;color:var(--muted);line-height:1.2}
.tep-c.hot{background:var(--blush)}
.tep-c.warn{background:var(--powder)}
.ov{position:fixed;inset:0;z-index:80;display:none;background:rgba(10,15,26,.45)}
.ov.on{display:block}
.ov-p{position:absolute;top:0;right:0;bottom:0;width:min(100%,760px);overflow-y:auto;background:var(--paper);border-left:1.5px solid var(--ink);padding:16px 18px 40px}
.ov-p h2{margin:0 0 4px;font-size:26px;font-weight:800;letter-spacing:-.04em}
.ov-x{position:sticky;top:0;float:right;width:36px;height:36px;border:1.5px solid var(--ink);border-radius:50%;background:var(--paper);font:700 18px/1 var(--sans);cursor:pointer}
.ov-p table{width:100%;border-collapse:collapse;margin:8px 0 14px;font-size:13px;line-height:1.3}
.ov-p th{text-align:left;padding:7px 9px;background:var(--ink);color:var(--paper)}
.ov-p td{padding:7px 9px;border-bottom:1px solid var(--grid);vertical-align:top}
html [id].sp-sec{scroll-margin-top:50px}
.prog{display:flex;flex-direction:column;border-top:1.5px solid var(--ink)}
.grp{margin:26px 0 8px;padding:6px 0;font-size:12px;font-weight:800;letter-spacing:.08em;text-transform:uppercase;color:var(--gray)}
.slot{border-bottom:1.5px solid var(--ink);scroll-margin-top:58px}
.slot-h{border-radius:0;display:grid;grid-template-columns:104px minmax(0,1fr) auto 22px;align-items:center;gap:10px;width:100%;min-height:68px;padding:12px 4px;border:0;background:none;text-align:left;color:var(--ink);font:inherit;cursor:pointer;-webkit-tap-highlight-color:transparent}
.slot-h .tm{font-size:17px;color:var(--cobalt);font-weight:800;letter-spacing:-.03em;font-variant-numeric:tabular-nums;line-height:1.05}
.slot-h .tt{font-size:17px;font-weight:700;letter-spacing:-.02em;line-height:1.15}
.slot-h .tg{display:none;padding:4px 10px 5px;border-radius:999px;background:var(--cobalt);color:#fff;font-size:11.5px;font-weight:800;letter-spacing:.02em}
.slot-h .ch{width:22px;height:22px;display:grid;place-items:center;font-size:18px;font-weight:800;transition:transform .15s}
.slot.on .ch{transform:rotate(90deg)}
.slot.now .slot-h{background:var(--blush);margin:0 -10px;padding-left:14px;padding-right:10px}
.slot.now .tg{display:inline-block}
.slot.past .slot-h .tm,.slot.past .slot-h .tt{color:var(--gray)}
.slot.on .slot-h{border-bottom:1.5px solid var(--grid)}
.slot.on{background:#fbfaf7}
.slot-b{display:none;padding:2px 4px 20px 4px}
.slot.on .slot-b{display:block}
.slot-b > p:first-child{margin-top:4px}
.slot-b p,.slot-b li{font-size:calc(17px*var(--fz,1));line-height:1.5}
.slot-b blockquote p{font-size:calc(18px*var(--fz,1));line-height:1.55}
.slot-b blockquote{border-left-width:6px}
.slot-b .tbl-w table{min-width:0}
.bnav{position:fixed;left:0;right:0;bottom:0;z-index:55;display:none;align-items:center;gap:10px;padding:10px var(--pad-r) calc(10px + env(safe-area-inset-bottom,0px)) var(--pad);background:rgba(246,244,240,.97);-webkit-backdrop-filter:blur(8px);backdrop-filter:blur(8px);border-top:1.5px solid var(--ink)}
.bnav.on{display:flex}
.bnav button{height:52px;border:1.5px solid var(--ink);border-radius:999px;background:transparent;color:var(--ink);font:800 16px/1 var(--sans);cursor:pointer}
.bnav .pv,.bnav .nx{flex:1}
.bnav .nx{background:var(--ink);color:var(--paper)}
.bnav .ct{flex:none;min-width:62px;text-align:center;font-size:13px;font-weight:700;color:var(--muted);font-variant-numeric:tabular-nums}
.bnav .fz{flex:none;width:52px;padding:0}
body{padding-bottom:96px}
.slot-nav{display:flex;gap:10px;margin-top:18px}
.slot-nav button{flex:1;height:52px;border:1.5px solid var(--ink);border-radius:999px;background:transparent;color:var(--ink);font:800 15px/1 var(--sans);cursor:pointer}
.slot-nav .nx{background:var(--ink);color:var(--paper)}
.say{margin:8px 0 16px;padding:16px 20px 12px;background:#fff;border:1.5px solid var(--ink);border-left:6px solid var(--cobalt)}
.say-k{margin:0 0 8px!important;font-size:12px!important;font-weight:800;letter-spacing:.08em;text-transform:uppercase;color:var(--cobalt)}
.say-k span{margin-left:8px;color:var(--gray);letter-spacing:0;text-transform:none}
.slot-b .say p{font-size:calc(19px*var(--fz,1));line-height:1.62;max-width:62ch;margin:0 0 .85em}
.tez{margin:10px 0;border:1.5px solid var(--grid);padding:0 14px}
.tez summary{cursor:pointer;min-height:44px;display:flex;align-items:center;font-weight:800;font-size:15px}
.hint{margin:14px 0 0;border:1.5px dashed var(--gray);padding:2px 14px 10px}
.hint h4{margin:12px 0 4px}
.sp-bar .jump{background:var(--cobalt);border-color:var(--cobalt);color:#fff;max-width:46vw;overflow:hidden;text-overflow:ellipsis}
@media (max-width:520px){.slot-h{grid-template-columns:78px minmax(0,1fr) auto 22px}.slot-h .tm{font-size:15px}.slot-h .tt{font-size:16px}}
@media print{.sp-bar,.ov{display:none!important}}
"""

TEP_CARDS = [
 ("Общая площадь (ТЭП)", "22 470,18 м²", "в ТЗ 19 700 · +14,1 %", "warn"),
 ("Коэффициент эффективности", "0,693", "ТЗ: «не более 0,8» · по ТЗ было 0,761", "hot"),
 ("Квартиры", "432 / 216", "ТЗ / ТЭП: ТЭП на одну секцию", "warn"),
 ("Квартиры (приведённая площадь)", "15 195,41 м²", "с коэффициентом 1: 15 887,93", ""),
 ("Офисы", "366,96 м²", "секция 1, 8 мест · параметров в ТЗ нет", ""),
 ("МОП", "3 883,37 м²", "17,3 % · 1 787,00 + 2 096,37 · с.2 на 309 больше", ""),
 ("Участок / застройка", "3 750 / 1 393,23", "м² · 37 %", ""),
 ("Этажность, высота", "19 эт. · 61,35 м", "2 секции, монолитный каркас, без подвала", ""),
 ("Пожарно-техническая высота", "не заполнена", "прочерк в ТЭП", "hot"),
 ("Машино-места", "не заполнены", "приказ Минстроя ЛНР № 147 от 13.10.2025", "hot"),
 ("Жителей", "≈ 481", "33 м²/чел", ""),
 ("Норма в ТЗ", "СП 2.13130.2012", "с 12.09.2020 действует СП 2.13130.2020", "warn"),
]

def tep_block(dom_id):
    cards = "".join('<div class="tep-c %s"><small>%s</small><b>%s</b><em>%s</em></div>' % (c, a, b, d) for a, b, d, c in TEP_CARDS)
    obj = ("Жилой дом со встроенными офисами, стадия П, подготовка к экспертизе. "
           "Модель Revit: АР и ЖБ по секциям 1 и 2 (4 файла). В нейросети можно всё, кроме данных заказчика.")
    return ('<div id="%s"><p class="small" style="max-width:80ch;margin-bottom:6px">%s</p>'
            '<div class="tep-g">%s</div>'
            '<p class="small" style="max-width:80ch">ТЭП не окончательный: расхождения подаём как вопросы заказчику, а не как ошибки бюро. '
            'Секция или дом — всегда уточняем, на что дан показатель.</p></div>') % (dom_id, obj, cards)

md = markdown.Markdown(extensions=["tables", "fenced_code", "sane_lists"])
def conv(text):
    md.reset()
    h = md.convert(text)
    h = re.sub(r"<pre><code[^>]*>(.*?)</code></pre>",
               lambda m: '<div class="cp"><pre>%s</pre><button type="button" class="cp-b">Скопировать</button></div>' % m.group(1).rstrip("\n"),
               h, flags=re.S)
    h = re.sub(r"<table>(.*?)</table>", r'<div class="tbl-w"><table>\1</table></div>', h, flags=re.S)
    return h

SECT = [  # справочные разделы под программой
 ("После 12:00", "after", "После 12:00"),
 ("Эталон: что должны найти группы", "etalon", "Эталон"),
 ("Если что-то пошло не так", "fail", "Сбои"),
 ("Вопросы участников и ответы", "faq", "Вопросы"),
 ("Что выяснить в понедельник", "ask", "Выяснить"),
 ("Запросы занятия", "prompts", "Запросы"),
]

def hm(x):
    h, m = x.split(":"); return int(h) * 60 + int(m)

def split_h3(text):
    parts = re.split(r"^### ", text, flags=re.M)
    return parts[0], [(p.split("\n", 1)[0].strip(), p.split("\n", 1)[1] if "\n" in p else "") for p in parts[1:]]

def tsplit(title):
    m = re.match(r"(\d\d:\d\d)–(\d\d:\d\d)\s*·\s*(.*)", title)
    return (m.group(1), m.group(2), m.group(3)) if m else None

def load_lik():
    pth = os.path.join(HERE, "private", "lik.md")
    if not os.path.exists(pth): return {}
    d = {}
    for part in re.split(r"^## ", open(pth, encoding="utf-8").read(), flags=re.M)[1:]:
        k, v = part.split("\n", 1); d[k.strip()] = v.strip()
    return d

LIK = load_lik()

def make_slots(secs, intro, timing_md):
    slots = []  # (group, start, end, title, md)
    # До 10:00
    start_intro, _ = split_h3(secs["10:00–10:30 · Старт"])
    slots.append(("Перед началом", "09:30", "10:00", "До 10:00: подготовка и цель дня",
                  intro + "\n\n" + start_intro.strip()))
    # Старт
    _, st = split_h3(secs["10:00–10:30 · Старт"])
    for title, body in st:
        t = tsplit(title)
        if not t: continue
        if t[0] == "10:02":  # ликбез: пять тем отдельными слотами
            segs = re.split(r"\n(?=\*\*\d\d:\d\d–\d\d:\d\d · )", "\n" + body)
            lead = segs[0].strip()
            first = True
            for sg in segs[1:]:
                m = re.match(r"\*\*(\d\d:\d\d)–(\d\d:\d\d) · ([^*]+?)\.\*\*\s*(.*)", sg.strip(), re.S)
                if not m: continue
                rest = re.sub(r"^На экране:", "**На экране:**", m.group(4).strip())
                scr, _, tez = rest.partition("\n\n")
                md = (("<<SAY>>" + LIK[m.group(3)] + "<</SAY>>\n\n") if m.group(3) in LIK else "") + scr + "\n\n<<TEZ>>" + tez + "<</TEZ>>"
                slots.append(("Старт · ликбез и настройка станции", m.group(1), m.group(2), "Ликбез: " + m.group(3), md))
                first = False
        else:
            slots.append(("Старт", t[0], t[1], t[2], body))
    # Показ
    _, sh = split_h3(secs["10:30–10:45 · Объект, показ, замер «до»"])
    for title, body in sh:
        t = tsplit(title)
        if t: slots.append(("Объект, показ, замер «до»", t[0], t[1], t[2], body))
    # Шаги
    stp = secs["10:45–11:45 · Шаги на станции, проверка группами"]
    rows = re.findall(r"^\| (\d\d:\d\d) · (шаг \d)[^|]*· ([^|]+?) \| (.*?) \| (.*?) \|$", stp, flags=re.M)
    rest = stp.split("**Около 10:58", 1)
    nat = "**Около 10:58" + rest[1].split("**Вопросы, которые задаю группам:**")[0] if len(rest) > 1 else ""
    hints = "**Вопросы, которые задаю группам:**" + stp.split("**Вопросы, которые задаю группам:**", 1)[1] if "**Вопросы, которые задаю группам:**" in stp else ""
    lead_steps = stp.split("| Время · оператор", 1)[0].strip()
    ends = {"10:45": "10:55", "10:55": "11:15", "11:15": "11:35", "11:35": "11:45"}
    names = {"шаг 1": "Шаг 1: требования ТЗ", "шаг 2": "Шаг 2: сверка ТЗ и ТЭП", "шаг 3": "Шаг 3: баланс площадей", "шаг 4": "Шаг 4: вопросы заказчику"}
    for i, (tm, sn, who, say, chk) in enumerate(rows):
        say = say.strip()
        if say.startswith("«") and say.endswith("»"): say = say[1:-1]
        md = ((lead_steps + "\n\n") if i == 0 else "") + "**Оператор у станции:** " + who.strip() + ".\n\n**Говорю на старте шага:**\n\n> " + say + "\n\n**Что проверяю:** " + chk.strip() + "\n\n**Запрос:** кнопкой «Скопировать» в пособии (занятие 02) или в разделе «Запросы» внизу."
        md += "\n\n<<HINT>>" + hints + "<</HINT>>"
        slots.append(("Шаги на станции", tm, ends[tm], names[sn], md))
        if tm == "10:55" and nat:
            slots.append(("Шаги на станции", "10:58", "11:00", "Наталья: 2 минуты наедине", nat))
    # Итог
    _, en = split_h3(secs["11:45–12:00 · Итог"])
    for title, body in en:
        t = tsplit(title)
        if t: slots.append(("Итог", t[0], t[1], t[2], body))
    # После
    aft = secs["После 12:00"].split("**12:20", 1)[0].strip()
    slots.append(("После занятия", "12:00", "12:20", "Разбор с Натальей", aft + "\n\nДальше: бланки, правки, письмо вечером — в разделе «После 12:00» внизу."))
    return slots

def slot_html(i, n, sl, rel=None, arch=False):
    grp, a, b, title, md = sl
    hint = ""; say = ""
    m = re.search(r"<<SAY>>(.*?)<</SAY>>", md, re.S)
    if m:
        txt = m.group(1)
        words = len(txt.split())
        say = ('<div class="say"><p class="say-k">Читаю вслух <span>≈ %d мин</span></p>%s</div>' % (max(1, round(words / 140)), conv(txt)))
        md = md.replace(m.group(0), "")
    tez = ""
    m = re.search(r"<<TEZ>>(.*?)<</TEZ>>", md, re.S)
    if m:
        tez = '<details class="tez"><summary>Тезисы коротко</summary>' + conv(m.group(1)) + '</details>'
        md = md.replace(m.group(0), "")
    m = re.search(r"<<HINT>>(.*?)<</HINT>>", md, re.S)
    if m:
        hint = '<div class="hint">' + conv(m.group(1)) + '</div>'
        md = md.replace(m.group(0), "")
    nav = ''
    if rel:
        rs, re_ = rel
        lab = ("%s…%s мин" % (rs, re_)).replace("-", "−")
        attrs = 'data-s="-1" data-e="-1" data-rs="%d" data-re="%d"' % (rs, re_)
    else:
        lab = a if not b else "%s–%s" % (a, b)
        attrs = 'data-s="%d" data-e="%d"' % ((-1, -1) if arch else (hm(a), hm(b)))
    return ('<div class="slot%s" id="sl%d" %s><button type="button" class="slot-h" aria-expanded="false">'
            '<span class="tm">%s</span><span class="tt">%s</span><span class="tg">СЕЙЧАС</span><span class="ch">›</span></button>'
            '<div class="slot-b">%s%s%s%s%s</div></div>') % (" arch" if arch else "", i, attrs, lab, html.escape(title), say, conv(md), tez, hint, nav)

def load_wed(name="wed.md"):
    pth = os.path.join(HERE, "private", name)
    out = []  # (group, rs, re, title, md)
    raw = open(pth, encoding="utf-8").read()
    # строки с «#» внутри блоков кода прячем, чтобы они не делили сценарий на группы и шаги
    lines, inf = [], False
    for ln in raw.split("\n"):
        if ln.startswith("```"):
            inf = not inf
        elif inf and ln.startswith("#"):
            ln = "\u2063" + ln
        lines.append(ln)
    raw = "\n".join(lines)
    for part in re.split(r"^## ", raw, flags=re.M)[1:]:
        grp, rest = part.split("\n", 1)
        for sp in re.split(r"^### ", rest, flags=re.M)[1:]:
            title, body = sp.split("\n", 1)
            m = re.match(r"(-?\d+)\s*[–-]\s*(-?\d+)\s*·\s*(.*)", title.strip())
            if not m:
                out.append((grp.strip(), None, None, title.strip(), body.strip())); continue
            out.append((grp.strip(), int(m.group(1)), int(m.group(2)), m.group(3).strip(), body.strip()))
    return [(g, a, b, t, md.replace("\u2063", "")) for g, a, b, t, md in out]

def build():
    raw = open(SRC, encoding="utf-8").read()
    parts = re.split(r"^## ", raw, flags=re.M)
    intro = re.sub(r"^# .*\n", "", parts[0]).strip()
    secs = {p.split("\n", 1)[0].strip(): p.split("\n", 1)[1] for p in parts[1:]}
    slots = make_slots(secs, intro, secs.get("Тайминг", ""))
    slots.sort(key=lambda x: (hm(x[1]), 0))
    wed = load_wed("mon.md")
    w16 = load_wed("wed16.md")
    thu = load_wed("thu.md")
    wedd = load_wed("wed.md")
    body = []
    body.append('<section class="band sp-sec" id="tep"><div class="sp-in">'
                '<h2>ТЭП <span style="color:var(--gray)">объекта</span></h2>' + tep_block("tepbox") + '</div></section>')
    prog, last = [], None
    for i, (g, rs, re_, title, md) in enumerate(wed):
        if g != last:
            prog.append('<p class="grp">%s</p>' % html.escape(g)); last = g
        if rs is None:
            prog.append(slot_html(i, len(wed), (g, "справка" if g == "Справка" else "перенос", "", title, md), arch=True))
        else:
            prog.append(slot_html(i, len(wed), (g, "", "", title, md), rel=(rs, re_)))
    prog_sec = ('<section class="band sp-sec" id="prog"><div class="sp-in"><h2>Занятия 5–6 <span style="color:var(--gray)">понедельник, 14 декабря, 10:00–13:00</span></h2>'
                '<p class="small" style="margin-bottom:6px">Весь день ведёт Екатерина: Codex → «Презентации» (с вариантами квартирографии) → «Тексты» (с базой норм и самопроверкой АР). Нажми «Старт занятия»: текущий шаг подсветится по времени от начала. Запросы ведущая отправляет в общий чат в Телеграме, все повторяют на своих машинах; Codex — одна машина на пару, во время занятия ничего не устанавливаем.</p>'
                '<div class="prog">' + "".join(prog) + '</div></div></section>')

    def plain(items, base, head_id=None, head=None):
        out, lst = [], None
        if head:
            out.append('<p class="grp"%s>%s</p>' % (' id="%s"' % head_id if head_id else '', html.escape(head)))
        for j, (g, rs, re_, title, md) in enumerate(items):
            if g != lst:
                out.append('<p class="grp">%s</p>' % html.escape(g)); lst = g
            lab = ("%d–%d мин" % (rs, re_)).replace("-", "−") if rs is not None else "справка"
            out.append(slot_html(base + j, len(items), (g, lab, "", title, md), arch=True))
        return out

    body.append('<section class="band sp-sec" id="w16"><div class="sp-in"><h2>Занятие 7 <span style="color:var(--gray)">среда, 16 декабря</span></h2>'
                '<p class="small" style="margin-bottom:6px">«Нормы и проверка документации», ведёт Александр. Итоговое занятие блока: рефлексия и замеры, чек-лист и порядок проверки, разговор по инструментам, прогон по запросам, регламент. Подсветки по часам пока нет: во вторник сценарий станет текущим.</p>'
                '<div class="prog">' + "".join(plain(w16, 2000)) + '</div></div></section>')
    body.append(prog_sec)
    arch, last = [], None
    arch += plain(thu, 3000, "d-thu", "Занятие 4 · четверг, 10 декабря")
    arch += plain(wedd, 4000, "d-wed", "Занятие 3 · среда, 9 декабря")
    base = 5000
    for j, sl in enumerate(slots):
        g = sl[0].split(" · ")[0]
        if g != last:
            arch.append('<p class="grp"%s>%s</p>' % (' id="d-mon"' if last is None else '', html.escape(sl[0]))); last = g
        arch.append(slot_html(base + j, len(slots), sl, arch=True))
    body.append('<section class="band sp-sec" id="arch"><div class="sp-in"><h2>Архив <span style="color:var(--gray)">занятия 1–4</span></h2>'
                '<p class="small" style="margin-bottom:6px">Сценарии 10, 9 и 7 декабря. Подсветки по часам нет.</p>'
                '<div class="prog">' + "".join(arch) + '</div></div></section>')
    for title, sid, _ in SECT:
        if title not in secs:
            print("НЕТ раздела:", title, file=sys.stderr); continue
        body.append('<section class="band sp-sec" id="%s"><div class="sp-in"><h2>%s <span style="color:var(--gray)">архив</span></h2>%s</div></section>' % (sid, html.escape(title), conv(secs[title])))
    nav = ('<a href="#w16"><b>16 дек · среда</b><small>занятие 7: итоги блока, чек-лист, рабочая среда, агенты бюро, регламент</small></a>'
           '<a href="#prog"><b>14 дек · понедельник</b><small>сценарий занятий 5–6: Codex, презентации, тексты</small></a>'
           '<a href="#d-thu"><b>10 дек · четверг</b><small>архив занятия 4, визуализации</small></a>'
           '<a href="#d-wed"><b>9 дек · среда</b><small>архив занятия 3, образы</small></a>'
           '<a href="#d-mon"><b>7 дек · понедельник</b><small>сценарий занятий 1–2, ниже эталон, сбои, вопросы, запросы</small></a>')
    return f'''<!DOCTYPE html>
<html lang="ru"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1, maximum-scale=1, user-scalable=no, viewport-fit=cover"><meta name="apple-mobile-web-app-capable" content="yes"><meta name="mobile-web-app-capable" content="yes">
<meta name="robots" content="noindex, nofollow, noarchive"><meta name="referrer" content="no-referrer"><meta name="color-scheme" content="light"><meta name="theme-color" content="#F6F4F0">
<title>ИСП · ведущий</title>
<link rel="icon" type="image/x-icon" href="/favicon.ico"><link rel="icon" type="image/png" sizes="32x32" href="/favicon-32x32.png">
<link rel="stylesheet" href="/assets/fonts.css">
<style>{CSS}
{EXTRA}
html,body,button,a,summary,input,select,label{{touch-action:manipulation;-webkit-text-size-adjust:100%}}</style></head><body>
<div class="sp-bar" id="top"><span class="brand-s">ИСП · ведущий</span><button class="tep" type="button" id="tepBtn">ТЭП</button><button type="button" class="jump" id="jump">Сейчас</button><button type="button" class="jump" id="start">Старт занятия</button><button type="button" class="mbtn" id="mbtn" aria-expanded="false" aria-controls="mnu">Материалы ▾</button><span class="now" id="now"></span></div>
<nav class="mnu" id="mnu" aria-label="Материалы по датам">{nav}</nav>
<header class="band sp-head"><h1 class="display">Ведущий <span class="g">ИСП</span></h1>
<p class="small" style="margin-top:10px">Только для ведущего. Группам не показывать: внутри эталон находок. Кнопка «ТЭП» открывает цифры объекта и находки поверх любого раздела, кнопка «Сейчас» ведёт к текущему отрезку.</p></header>
{"".join(body)}
<div class="bnav" id="bnav"><button type="button" class="pv">← Назад</button><span class="ct" id="ct"></span><button type="button" class="fz" id="fz" aria-label="Размер текста">А+</button><button type="button" class="nx">Дальше →</button></div>
<footer class="band" style="padding-block:18px"><p class="small">AI2ARCH · ИСП · страница ведущего. Пособие бюро: <a href="https://ai2arch.ru/corp/isp">ai2arch.ru/corp/isp</a></p></footer>
<div class="ov" id="ov"><div class="ov-p"><button class="ov-x" type="button" id="ovX" aria-label="Закрыть">×</button>
<h2>ТЭП и находки</h2><div id="ovTep"></div><h3 style="margin:14px 0 4px;font-size:17px">Что должны найти группы</h3><div id="ovEt"></div></div></div>
<script>
(function(){{
  [].forEach.call(document.querySelectorAll('.cp-b'), function(b){{
    b.addEventListener('click', function(){{
      var t=b.previousElementSibling.innerText;
      function ok(){{ b.textContent='Скопировано'; b.classList.add('ok'); setTimeout(function(){{ b.textContent='Скопировать'; b.classList.remove('ok'); }}, 2000); }}
      if(navigator.clipboard) navigator.clipboard.writeText(t).then(ok).catch(function(){{}}); else {{ var r=document.createRange(); r.selectNodeContents(b.previousElementSibling); var s=getSelection(); s.removeAllRanges(); s.addRange(r); try{{document.execCommand('copy'); ok();}}catch(e){{}} }}
    }});
  }});
  var ov=document.getElementById('ov');
  document.getElementById('ovTep').innerHTML=document.getElementById('tepbox').innerHTML;
  var et=document.querySelector('#etalon table'); if(et) document.getElementById('ovEt').appendChild(et.cloneNode(true));
  document.getElementById('tepBtn').onclick=function(){{ ov.classList.add('on'); }};
  var mb=document.getElementById('mbtn'), mn=document.getElementById('mnu');
  function mnuSet(on){{ mn.classList.toggle('on',on); mb.setAttribute('aria-expanded',on); }}
  mb.onclick=function(e){{ e.stopPropagation(); mnuSet(!mn.classList.contains('on')); }};
  mn.addEventListener('click', function(e){{ if(e.target.closest('a')) mnuSet(false); }});
  document.addEventListener('click', function(e){{ if(!mn.contains(e.target)) mnuSet(false); }});
  document.addEventListener('keydown', function(e){{ if(e.key==='Escape') mnuSet(false); }});
  document.getElementById('ovX').onclick=function(){{ ov.classList.remove('on'); }};
  ov.addEventListener('click', function(e){{ if(e.target===ov) ov.classList.remove('on'); }});
  document.addEventListener('keydown', function(e){{ if(e.key==='Escape') ov.classList.remove('on'); }});
  var slots=[].slice.call(document.querySelectorAll('.slot'));
  function openSlot(el,scroll){{
    slots.forEach(function(x){{ var on=(x===el&&!(x.classList.contains('on')&&scroll==='toggle')); x.classList.toggle('on',on); x.querySelector('.slot-h').setAttribute('aria-expanded',on); }});
    sync();
    if(scroll){{ setTimeout(function(){{ el.scrollIntoView({{block:'start',behavior:'smooth'}}); }},30); }}
  }}
  slots.forEach(function(el,i){{
    el.querySelector('.slot-h').addEventListener('click',function(){{ openSlot(el,'toggle'); }});
  }});
  var bn=document.getElementById('bnav'), fzs=[1,1.15,1.3], fzi=0;
  function idx(){{ for(var i=0;i<slots.length;i++) if(slots[i].classList.contains('on')) return i; return -1; }}
  function sync(){{ var i=idx(); bn.classList.toggle('on', i>=0); document.getElementById('ct').textContent=(i+1)+' / '+slots.length;
    bn.querySelector('.pv').style.visibility=i>0?'visible':'hidden'; bn.querySelector('.nx').style.visibility=(i>=0&&i<slots.length-1)?'visible':'hidden'; }}
  bn.querySelector('.nx').onclick=function(){{ var i=idx(); if(i<slots.length-1) openSlot(slots[i+1],true); }};
  bn.querySelector('.pv').onclick=function(){{ var i=idx(); if(i>0) openSlot(slots[i-1],true); }};
  document.getElementById('fz').onclick=function(){{ fzi=(fzi+1)%fzs.length; document.documentElement.style.setProperty('--fz',fzs[fzi]); this.textContent=['А+','А++','А'][fzi]; }};
  var curEl=null, t0=null;
  try{{ var sv=sessionStorage.getItem('isp_t0'); if(sv) t0=+sv; }}catch(e){{}}
  var stB=document.getElementById('start');
  stB.onclick=function(){{
    if(t0===null){{ t0=Date.now(); try{{sessionStorage.setItem('isp_t0',t0);}}catch(e){{}} }}
    else if(confirm('Сбросить таймер занятия?')){{ t0=null; try{{sessionStorage.removeItem('isp_t0');}}catch(e){{}} }}
    tick();
  }};
  function tick(){{
    var d=new Date(), p=new Intl.DateTimeFormat('ru-RU',{{timeZone:'Europe/Moscow',hour:'2-digit',minute:'2-digit',hour12:false}}).format(d);
    document.getElementById('now').textContent=p+' МСК';
    var m=p.match(/(\\d{{1,2}}):(\\d{{2}})/), cur=(+m[1])*60+(+m[2]), pick=null;
    var el_m=(t0===null)?null:(Date.now()-t0)/60000;
    stB.textContent=(t0===null)?'Старт занятия':('Идёт '+Math.floor(el_m)+' мин');
    slots.forEach(function(el){{
      if(el.dataset.rs!==undefined){{
        var rs=+el.dataset.rs, re=+el.dataset.re;
        el.classList.toggle('past', el_m!==null&&re<=el_m);
        if(el_m!==null&&el_m>=rs&&el_m<re) pick=el;
      }}
    }});
    slots.forEach(function(el){{ el.classList.toggle('now', el===pick); }});
    curEl=pick;
    var j=document.getElementById('jump');
    j.textContent=pick? 'Сейчас: '+pick.querySelector('.tt').textContent : 'К началу программы';
  }}
  document.getElementById('jump').onclick=function(){{ var t=curEl||slots[0]; openSlot(t,true); }};
  tick(); openSlot(curEl||slots[0],false); setInterval(tick, 20000);
  if(!location.hash){{ setTimeout(function(){{ var o=document.querySelector('.slot.on'); if(o) o.scrollIntoView({{block:'start'}}); }},60); }}
}})();
</script>
<script>/* фиксированный масштаб на iPad: без зума двойным касанием и щипком */
(function(){{var l=0;document.addEventListener("touchend",function(e){{var n=Date.now();if(n-l<350&&e.cancelable)e.preventDefault();l=n;}},{{passive:false}});
["gesturestart","gesturechange","gestureend"].forEach(function(t){{document.addEventListener(t,function(e){{e.preventDefault();}});}});
document.addEventListener("dblclick",function(e){{e.preventDefault();}});}})();</script></body></html>
'''

if __name__ == "__main__":
    G.SHELL = (G.SHELL.replace("ИСП × AI2ARCH — рабочая среда", "ИСП · ведущий")
                      .replace("Рабочая среда", "Ведущий ИСП").replace("Входим в рабочую среду", "Открываем страницу ведущего")
                      .replace("Корпоративное обучение", "Только для ведущего"))
    plain = build()
    pw = os.environ.get("ISP_SPACE_PASS")
    if "--open" in sys.argv:
        pw = None
    if ("--plain" in sys.argv or not pw) and "--open" not in sys.argv:
        open("/tmp/space_plain.html", "w", encoding="utf-8").write(plain)
        print("plain -> /tmp/space_plain.html")
    elif "--open" in sys.argv:
        open(OUT, "w", encoding="utf-8").write(plain)
        print("ok (open, без пароля)", OUT, os.path.getsize(OUT))
    else:
        open(OUT, "w", encoding="utf-8").write(G.encrypt(plain, pw))
        print("ok (encrypted)", OUT, os.path.getsize(OUT))
