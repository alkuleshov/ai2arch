#!/usr/bin/env python3
"""План занятий в стиле ISP: tools/schedule-rows.json → redev-schedule.html.
Пока поток не идёт, DATES = False: без дат, времени и календаря. Для нового потока: новые даты в JSON и DATES = True.
Строки расписания правятся в JSON (поле cells: дата, время, тема, лектор), затем: python3 tools/build-schedule.py"""
import json, re, sys, pathlib
from bs4 import BeautifulSoup
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from isp_shell import page, esc

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATES = False
D = json.load(open(ROOT / 'tools' / 'schedule-rows.json', encoding='utf-8'))

def text(h):
    return re.sub(r'\s+', ' ', BeautifulSoup(h, 'html.parser').get_text(' ')).strip()

def row(r):
    date, time, topic, who = r['cells']
    cls = ['i-sr'] + [c for c in r['cls'] if c in ('day-start', 'self-row')]
    cls = [('self' if c == 'self-row' else c) for c in cls]
    t = BeautifulSoup(topic, 'html.parser')
    badge = t.select_one('.meet-badge'); b = badge.get_text(strip=True) if badge else ''
    kind = ' '.join(badge.get('class', [])) if badge else ''
    bt = 'b1' if 'meeting' in kind else ('b3' if 'self' in kind else 'b2')
    main = t.select_one('.slot-main'); mh = main.decode_contents() if main else topic
    dtxt = text(date)
    empty = 'date-empty' in r.get('dcls', [])
    d = f'<span class="d{" e" if empty or not dtxt else ""}">{esc(dtxt) if dtxt else "—"}</span>'
    w = esc(re.sub(r'\s+', ' ', text(who)))
    return (f'<li class="{" ".join(cls)}">{d}<span class="t">{esc(text(time))}</span>'
            f'<span class="n"><span class="i-bt {bt}">{esc(b)}</span>{mh}</span><span class="w">{w}</span></li>')

groups = []; cur = None
for r in D['rows']:
    if r['k'] == 'module':
        m = BeautifulSoup(r['html'], 'html.parser')
        title = m.select_one('.mod-title'); note = m.select_one('.mod-sub')
        note_t = note.get_text(strip=True) if note else ''
        name = title.get_text(strip=True); dates = m.select_one('.mod-dates').get_text(strip=True)
        cur = {'name': name, 'note': note_t, 'dates': dates, 'items': []}; groups.append(cur)
    elif r['k'] == 'pause':
        cur['items'].append(('pause', r['t']))
    else:
        cur['items'].append(('slot', r))

sections = [('s-cal', '—', 'Календарь потока', '')]
bands = []
for n, g in enumerate(groups):
    sid = f's-m{n}'
    kick, _, rest = g['name'].partition(' · ')
    title = rest or g['name']
    if g['note']: title_full = f'{title} ({g["note"]})'
    else: title_full = title
    num = 'М0' if kick.startswith('Вводный') else ('М' + kick.split()[-1] if kick.startswith('Модуль') else '·')
    sections.append((sid, num, title_full, g['dates']))
    kicker = f'{kick}' + (f' · {g["note"]}' if g['note'] else '')
    bands.append(f'<section class="i-band i-blk i-grid" id="{sid}"><div class="i-bh-k"><b>{esc(kicker)}</b><span>{esc(g["dates"])}</span></div>'
                 f'<h2 class="i-display i-bh-t">{esc(title)}</h2></section>')
    body = []
    for kind, v in g['items']:
        if kind == 'pause':
            if body: bands.append('<div class="i-band i-wrap"><ul class="i-sch">' + ''.join(body) + '</ul></div>'); body = []
            bands.append(f'<div class="i-band i-wrap"><p class="i-pause">{esc(v)}</p></div>')
        else:
            body.append(row(v))
    if body: bands.append('<div class="i-band i-wrap"><ul class="i-sch">' + ''.join(body) + '</ul></div>')

cal = D['cal'].replace('section-end-btn primary', 'i-btn') if DATES else ''

if not DATES:
    HOURS = {'Вводный модуль': '6 ч', 'Модуль 1': '16 ч', 'Модуль 2': '20 ч', 'Модуль 3': '12 ч', 'Модуль 4': '14 ч'}
    merged = []
    for g in groups:
        g['items'] = [x for x in g['items'] if x[0] != 'pause']
        if merged and merged[-1]['name'] == g['name']: merged[-1]['items'] += g['items']; continue
        g['note'] = ''; g['dates'] = HOURS[g['name'].split(' · ')[0]]; merged.append(g)
    groups = merged

# ---------- расписание: целиком на одном экране, две колонки ----------
WHO = {'Кулешов': 'К', 'Петренко': 'П'}

def short_who(w):
    w = text(w)
    return '+'.join(WHO.get(x.strip(), x.strip()) for x in w.split('+')) if w else ''

def srow(r):
    date, time, topic, who = r['cells']
    t = BeautifulSoup(topic, 'html.parser')
    badge = t.select_one('.meet-badge'); kind = ' '.join(badge.get('class', [])) if badge else ''
    k = 'm' if 'meeting' in kind else ('s' if 'self' in kind else 'l')
    main_ = t.select_one('.slot-main')
    a = main_.select_one('a') if main_ else None
    title = text(main_.decode_contents() if main_ else topic)
    href = a.get('href') if a else ''
    tt = f'<a href="{esc(href)}" title="{esc(title)}">{esc(title)}</a>' if href else f'<span title="{esc(title)}">{esc(title)}</span>'
    d = text(date); tm = text(time)
    if not d:
        d = 'до ' + tm.replace('сделать до ', '').replace('Лекции', 'Л.').replace('Встречи', 'Встр.'); tm = ''
    else:
        d = d.replace(' – ', '–')
        if tm[:1].isdigit():
            tm = tm.split('–')[0].split(' ')[0]
        else:
            note = tm.replace('сделать до ', 'до ').replace('Лекции', 'Л.')
            tm = ''
            if note.startswith('до '): tt = tt.replace('</a>', f' <small class="rs-note">({esc(note)})</small></a>') if href else tt.replace('</span>', f' <small class="rs-note">({esc(note)})</small></span>')
    if not DATES:
        if not d.startswith('до '):
            m = re.search(r' <small class="rs-note">\((до .*?)\)</small>', tt)
            d = m.group(1) if m else {'m': 'Встреча', 'l': 'Лекция', 's': 'Самост.'}[k]
            if m: tt = tt.replace(m.group(0), '')
        return f'<li class="rs-r {k}"><span class="rs-d">{esc(d)}</span><span class="rs-n">{tt}</span><span class="rs-w">{esc(short_who(who))}</span></li>'
    return f'<li class="rs-r {k}"><span class="rs-d">{esc(d)}</span><span class="rs-t">{esc(tm)}</span><span class="rs-n">{tt}</span><span class="rs-w">{esc(short_who(who))}</span></li>'

def block(g, n):
    nm = g['name'] + (f' ({g["note"]})' if g['note'] else '')
    out = [f'<div class="rs-mod" id="s-m{n}"><b>{esc(nm)}</b><span>{esc(g["dates"])}</span></div><ul class="rs-list">']
    for kind, v in g['items']:
        out.append(f'<li class="rs-pause">{esc(v)}</li>' if kind == 'pause' else srow(v))
    out.append('</ul>')
    return ''.join(out)

# слева — вводный модуль, модули 1 и 2 (с паузой); справа — модули 3 и 4
cut = next(n for n, g in enumerate(groups) if g['name'].startswith('Модуль 3'))
colA = ''.join(block(g, n) for n, g in enumerate(groups[:cut]))
colB = ''.join(block(g, n + cut) for n, g in enumerate(groups[cut:]))

CSS = """
.i-cover{min-height:0!important}
.i-cover .i-head{display:none!important}
.i-cover .i-title-band{padding-block:10px 8px!important;flex:none!important}
.i-cover .i-h1{font-size:30px!important;line-height:1.1!important}
.i-cover .i-h1 .g{display:inline!important}
.i-cover .i-down,.i-cover .i-lead{display:none!important}
.rs-head{display:flex;align-items:center;justify-content:space-between;gap:10px 24px;flex-wrap:wrap}
.rs-bar{display:flex;align-items:center;gap:8px 16px;flex-wrap:wrap;font-size:12.5px;color:#5A6070}
.i-foot{display:none!important}
.rs-bar .cal-subscribe{display:contents}
.rs-bar h3,.rs-bar .cal-subscribe-note{display:none}
.rs-bar .cal-subscribe-actions{display:flex;align-items:center;gap:12px}
.rs-bar a.i-btn{min-height:30px!important;height:30px;padding:0 14px;font-size:12.5px}
.rs-bar .cal-copy-link{font-size:12.5px;color:#5A6070}
.rs-leg{display:flex;gap:10px;flex-wrap:wrap}
.rs-leg i{display:inline-block;width:9px;height:9px;border-radius:2px;margin-right:5px;vertical-align:0}
.rs-two{display:grid;grid-template-columns:1fr 1fr;gap:0 20px;align-items:start;padding-block:0 6px}
.rs-mod{display:flex;justify-content:space-between;gap:10px;margin-top:4px;padding:1px 8px;background:#0A0F1A;color:#F6F4F0;font-size:12px;font-weight:700;line-height:1.3}
.rs-two>div>.rs-mod:first-child{margin-top:0}
.rs-mod span{font-weight:600;opacity:.75;white-space:nowrap}
.rs-list{list-style:none}
.rs-r{display:grid;grid-template-columns:72px 34px minmax(0,1fr) 30px;gap:5px;padding:0 0 0 6px;border-bottom:1px solid #E1DDD5;font-size:11.5px;line-height:1.2;border-left:3px solid #BFD3FF;align-items:baseline}
.rs-r.m{border-left-color:#E8A0B4}.rs-r.s{border-left-color:#E2CFA4}
.rs-d{font-weight:800;white-space:nowrap}.rs-t{color:#5A6070;font-variant-numeric:tabular-nums;white-space:nowrap}
.rs-n a{color:#0A0F1A;text-decoration:none}.rs-n a:hover{color:#1A82FF;text-decoration:underline}
.rs-w{color:#848A9A;font-weight:700;text-align:right}
.rs-note{color:#848A9A;font-weight:600;font-size:11px}
.rs-pause{font-size:11px;color:#848A9A;font-weight:600;padding:1px 0 1px 9px;border-bottom:1px dashed #E1DDD5}
.rs-end{font-size:11.5px;line-height:1.3;color:#848A9A;padding-block:2px 6px}
@media (max-width:760px){.rs-two{grid-template-columns:1fr}.rs-r{grid-template-columns:70px 40px 1fr 30px}.rs-leg{margin-left:0}}
"""
leg = ('<span class="rs-leg"><span><i style="background:#E8A0B4"></i>Встреча</span><span><i style="background:#BFD3FF"></i>Лекция</span>'
       '<span><i style="background:#E2CFA4"></i>Самостоятельно</span><span>К — Кулешов, П — Петренко</span></span>')
sections = [('s-cal', '—', 'Календарь потока', '')] if DATES else []
for n, g in enumerate(groups):
    kick, _, rest = g['name'].partition(' · ')
    num = 'М0' if kick.startswith('Вводный') else ('М' + kick.split()[-1] if kick.startswith('Модуль') else '·')
    sections.append((f's-m{n}', num, (rest or g['name']) + (f' ({g["note"]})' if g['note'] else ''), g['dates']))
END = 'Все встречи — созвоны в чате потока в Яндекс Телемост. Время московское. Нашли неточность в датах — напишите в чат потока.' if DATES else 'Встречи и лекции проходят онлайн, созвоном в чате потока в Яндекс Телемосте. Дни и время назначаются с набором группы.'
if not DATES: CSS += '.rs-r{grid-template-columns:66px minmax(0,1fr) 30px!important;padding-block:3px!important;font-size:13px!important}.rs-mod{padding:4px 8px!important;margin-top:10px!important;font-size:13px!important}.rs-end{font-size:12.5px!important;padding-block:10px!important}'
main = f"""<section class="i-band i-title-band"><div class="rs-head"><h1 class="i-display i-h1">{"Расписание" if DATES else "План"}<span class="g">{" потока" if DATES else " занятий"}</span></h1><div class="rs-bar" id="s-cal">{cal}{leg}</div></div><p class="i-lead">{D["lead"] if DATES else ""}</p></section>
<div class="i-band i-wrap rs-two"><div>{colA}</div><div>{colB}</div></div>
<div class="i-band i-wrap rs-end">{END}</div>"""
script = """<script>
(function () {
  var copy = document.getElementById('calCopy');
  if (!copy) return;
  copy.addEventListener('click', function (event) {
    if (!navigator.clipboard) return; event.preventDefault();
    navigator.clipboard.writeText(copy.href).then(function () { copy.textContent = 'Адрес скопирован'; setTimeout(function () { copy.textContent = 'Скопировать адрес'; }, 2500); }).catch(function () { window.location.href = copy.href; });
  });
})();
</script>"""
html_out = page('schedule', ('Расписание потока' if DATES else 'План занятий') + ' · ИИ в редевелопменте · AI2ARCH',
                'Порядок встреч, лекций и самостоятельной работы курса «ИИ в редевелопменте».',
                'ИИ в редевелопменте', sections, main, head_extra=CSS, script=script)
(ROOT / 'redev-schedule.html').write_text(html_out, encoding='utf-8')
print('ok', len(groups), 'групп, колонки:', cut, len(groups) - cut)
