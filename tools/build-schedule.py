#!/usr/bin/env python3
"""Расписание потока в стиле ISP: tools/schedule-rows.json → redev-schedule.html.
Строки расписания правятся в JSON (поле cells: дата, время, тема, лектор), затем: python3 tools/build-schedule.py"""
import json, re, sys, pathlib
from bs4 import BeautifulSoup
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from isp_shell import page, esc

ROOT = pathlib.Path(__file__).resolve().parent.parent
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

cal = D['cal'].replace('section-end-btn primary', 'i-btn')

# ---------- расписание: одна страница, два блока ----------
def srow(r):
    date, time, topic, who = r['cells']
    t = BeautifulSoup(topic, 'html.parser')
    badge = t.select_one('.meet-badge'); b = badge.get_text(strip=True) if badge else ''
    kind = ' '.join(badge.get('class', [])) if badge else ''
    bt = 'b1' if 'meeting' in kind else ('b3' if 'self' in kind else 'b2')
    main_ = t.select_one('.slot-main'); mh = main_.decode_contents() if main_ else topic
    dtxt = text(date); tm = text(time)
    when = f'<span class="rs-d">{esc(dtxt)}</span><span class="rs-t">{esc(tm)}</span>' if dtxt else f'<span class="rs-d">—</span><span class="rs-t">{esc(tm)}</span>'
    return (f'<li class="rs-r">{when}<span class="rs-n"><span class="i-bt {bt}">{esc(b)}</span> {mh}</span><span class="rs-w">{esc(text(who))}</span></li>')

def block(g):
    out = [f'<div class="rs-mod"><b>{esc(g["name"])}</b><span>{esc(g["dates"])}</span></div>']
    lis = []
    for kind, v in g['items']:
        if kind == 'pause':
            if lis: out.append('<ul class="rs-list">' + ''.join(lis) + '</ul>'); lis = []
            out.append(f'<p class="rs-pause">{esc(v)}</p>')
        else:
            lis.append(srow(v))
    if lis: out.append('<ul class="rs-list">' + ''.join(lis) + '</ul>')
    return ''.join(out)

weights = [sum(1 for k, _ in g['items'] if k == 'slot') + 1 for g in groups]
half, acc, cut = sum(weights) / 2, 0, 0
for n, w in enumerate(weights):
    acc += w
    if acc >= half: cut = n + 1; break
colA = ''.join(block(g) for g in groups[:cut]); colB = ''.join(block(g) for g in groups[cut:])

CSS = """
.i-cover{min-height:0!important}
.i-cover .i-title-band{padding-block:10px 12px!important}
.i-cover .i-h1{font-size:clamp(32px,3.6vw,52px)!important;line-height:1.05!important}
.i-cover .i-lead{font-size:14.5px!important;line-height:1.45!important;margin-top:6px!important;max-width:900px}
.i-cover .i-head{padding-block:12px 0!important}
.i-cover .i-down{display:none!important}
.rs-top{display:flex;align-items:center;gap:14px;flex-wrap:wrap;padding-block:14px 4px;font-size:13px;color:#5A6070}
.rs-top .cal-subscribe{display:flex;align-items:center;gap:12px;flex-wrap:wrap}
.rs-top h3,.rs-top .cal-sub-note{display:none}
.rs-top a.i-btn{height:32px;font-size:13px}
.rs-two{display:grid;grid-template-columns:1fr 1fr;gap:26px;align-items:start;padding-block:8px 28px}
.rs-mod{display:flex;justify-content:space-between;gap:10px;margin-top:14px;padding:6px 10px;background:#0A0F1A;color:#F6F4F0;font-size:13px;font-weight:700}
.rs-two>div>.rs-mod:first-child{margin-top:0}
.rs-mod span{font-weight:600;opacity:.75;white-space:nowrap}
.rs-list{list-style:none}
.rs-r{display:grid;grid-template-columns:58px 86px 1fr auto;gap:2px 10px;padding:6px 0;border-bottom:1px solid #E1DDD5;font-size:13px;line-height:1.32;align-items:baseline}
.rs-d{font-weight:800}.rs-t{color:#5A6070;font-variant-numeric:tabular-nums;font-size:12.5px}.rs-w{color:#848A9A;font-weight:600;font-size:12px}
.rs-n a{color:#0A0F1A;text-decoration:underline;text-decoration-color:#1A82FF;text-underline-offset:3px}
.rs-n .i-bt{font-size:10px;padding:1px 6px;margin-right:3px;vertical-align:1px}
.rs-pause{margin-top:8px;font-size:12.5px;color:#848A9A;font-weight:600;padding:5px 0;border-bottom:1px dashed #E1DDD5}
@media (max-width:1000px){.rs-two{grid-template-columns:1fr;gap:0}.rs-r{grid-template-columns:62px 1fr}.rs-n,.rs-w{grid-column:1/-1}}
"""
sections = [('s-sch', str(n + 1), g['name'].split(' · ')[-1] if ' · ' in g['name'] else g['name'], g['dates']) for n, g in enumerate(groups)]
# якоря для меню: id на блоках модулей
def anchor(block_html, n):
    return block_html.replace('<div class="rs-mod">', f'<div class="rs-mod" id="s-m{n}">', 1)
colA = ''.join(anchor(block(g), n) for n, g in enumerate(groups[:cut]))
colB = ''.join(anchor(block(g), n + cut) for n, g in enumerate(groups[cut:]))
sections = [(f's-m{n}', ('М0' if g['name'].startswith('Вводный') else 'М' + g['name'].split('·')[0].split()[-1]) if g['name'].startswith(('Вводный','Модуль')) else '·',
             g['name'].split(' · ')[-1] if ' · ' in g['name'] else g['name'], g['dates']) for n, g in enumerate(groups)]
main = f"""<section class="i-band i-title-band"><h1 class="i-display i-h1">Расписание<span class="g"> потока</span></h1><p class="i-lead">{D["lead"]}</p></section>
<div class="i-band i-wrap rs-top" id="s-cal">{cal}</div>
<div class="i-band i-wrap rs-two"><div>{colA}</div><div>{colB}</div></div>
<div class="i-band i-wrap"><p class="i-small">{esc(D["end"][0])}</p></div>"""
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
html_out = page('schedule', 'Расписание потока · ИИ в редевелопменте · AI2ARCH',
                'Расписание встреч, лекций и самостоятельной работы потока курса «ИИ в редевелопменте».',
                'ИИ в редевелопменте', sections, main, head_extra=CSS, script=script)
(ROOT / 'redev-schedule.html').write_text(html_out, encoding='utf-8')
print('ok', len(groups), 'групп, колонки:', cut, len(groups) - cut)
