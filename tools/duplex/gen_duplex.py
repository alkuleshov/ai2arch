#!/usr/bin/env python3
"""Страница предложения для студии DЮПЛЕКС → /home/claude/ai2arch/corp/duplex.html (ai2arch.ru/corp/duplex).
Стиль страницы ИСП (corp/isp): швейцарская сетка, видимые линии, двухцветные заголовки.
Страница шифруется паролем (AES-GCM, PBKDF2). Пароль в репозиторий не кладём: переменная DPX_PASS при сборке.
Без DPX_PASS или с --plain открытая версия пишется только в /tmp/duplex_plain.html."""
import re, html, sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from data_duplex import *

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "corp", "duplex.html")


def t(s):
    """экранирование + неразрывные пробелы после коротких слов и перед тире"""
    s = html.escape(s, quote=False)
    for _ in range(2):
        s = re.sub(r'(?<![\w-])([А-Яа-яЁёA-Za-z]{1,2}) ', '\\1&nbsp;', s)
    s = s.replace(' — ', '&nbsp;— ').replace(' → ', '&nbsp;→ ')
    s = re.sub(r'(\d) (₽|ч|часа|часов|минут|человек|дней|года|%)', '\\1&nbsp;\\2', s)
    s = re.sub(r'(\d) (\d{3})', '\\1&nbsp;\\2', s)
    return s


def build():
    gains = "".join(f'<li><span class="tk">{t(a)}</span><span class="tz">{t(b)}</span><span class="td">{t(c)}</span></li>'
                    for a, b, c in GAINS)
    mods = []
    for n, title, sub, who, dur, what, speed, res in MODULES:
        g = f' <span class="g">{t(sub)}</span>' if sub else ''
        li = "".join(f'<li>{t(x)}</li>' for x in what)
        sp = f'\n        <p class="mod-sp"><b>Ускоряем</b>{t(speed)}</p>' if speed else ''
        mods.append(f'''
  <article class="band mod" id="m{n}">
    <div class="grid mod-g">
      <div class="mod-n"><span class="nn">{n}</span></div>
      <div class="mod-main">
        <h3 class="display mod-title">{t(title)}{g}</h3>
        <p class="mod-meta"><b>{t(who)}</b><span>{t(dur)}</span></p>
        <ul class="sq">{li}</ul>{sp}
      </div>
      <div class="mod-side"><div class="box"><h4>Результат</h4><p>{t(res)}</p></div></div>
    </div>
  </article>''')
    mods = "".join(mods)
    princ = "".join(f'<div class="pr"><small>{k:02d}</small><b>{t(a)}</b><p>{t(d)}</p></div>'
                    for k, (a, d) in enumerate(PRINCIPLES, 1))
    rules = "".join(f'<li>{t(r)}</li>' for r in DATA_RULES)
    exps = "".join(f'''
    <div class="exp">
      <div>
        <p class="exp-k">{t(E["k"])}</p>
        <h3>{t(E["t"])}</h3>
        <ul class="tags">{"".join(f"<li>{t(x)}</li>" for x in E["topics"])}</ul>
      </div>
      <div class="box"><h4>{t(E["box"])}</h4><ul class="sq">{"".join(f"<li>{t(x)}</li>" for x in E["left"])}</ul></div>
    </div>''' for E in EXPERIENCE)
    toc = "".join(f'<li><a href="#{i}"><span class="toc-n">{k:02d}</span><b>{t(n)}</b><span>{t(d)}</span></a></li>'
                  for k, (i, n, d) in enumerate(TOC, 1))
    packs = "".join(f'''
      <div class="pk{" pk-rec" if p["rec"] else ""}">
        <p class="pk-k"><span class="pk-id">{p["id"]}</span>{"<span class=\"pk-tag\">Рекомендуем</span>" if p["rec"] else ""}</p>
        <h3>{t(p["name"])}</h3>
        <p class="pk-price">{t(p["price"])}</p>
        <p class="pk-h">{t(p["hours"])}<br>{t(p["who"])}</p>
        <p class="pk-w">{t(p["what"])}</p>
      </div>''' for p in PACKS)
    steps = "".join(f'<li><span class="st-n">{k}</span><b>{t(a)}</b><p>{t(d)}</p></li>'
                    for k, (a, d) in enumerate(STEPS, 1))

    def rub(v): return f"{v:,.0f}".replace(",", "\u00a0") + "\u00a0₽"
    st = CFG["start"]
    rows = [f'''<li class="cf-r cf-r--fix"><label class="cf-c"><input type="checkbox" checked disabled><span><b><i>00</i>{t(st["name"])}</b><small>{t(st["who"])}, 30&nbsp;минут, входит всегда</small></span></label><span class="cf-d"></span><span class="cf-n"></span><output class="cf-p">{rub(st["price"])}</output></li>''']
    opts = "".join(f'<option value="{n}">{n}</option>' for n in range(1, 21))
    for m in CFG["mods"]:
        ov = 'disabled' if m["price"][0] is None else ''
        rows.append(f'''<li class="cf-r" data-id="{m["id"]}"><label class="cf-c"><input type="checkbox" class="cf-on"><span><b><i>{m["id"]}</i>{t(m["name"])}</b><small>{t(m["who"])}</small></span></label><span class="cf-d" role="group" aria-label="Глубина"><button type="button" data-l="0" {ov}>Обзор</button><button type="button" data-l="1">Практика</button></span><label class="cf-n"><select aria-label="Человек в группе">{opts}</select><span>чел.</span></label><output class="cf-p">—</output></li>''')
    cfx, g0 = [], None
    for x in CFG["extras"]:
        if x["g"] != g0:
            g0 = x["g"]; cfx.append(f'<li class="cf-g">{t(g0)}</li>')
        cfx.append(f'''<li><label><input type="checkbox" value="{x["id"]}"><span><b>{t(x["name"])}</b><small>{t(x["note"])}</small></span><em>{t(x["from"])}</em></label></li>''')
    cfx = "".join(cfx) + f'<li class="cf-xn">{t(CFG["extras_note"])}</li>'
    stages = "".join(f'''
      <div class="stg">
        <p class="stg-k">{t(S["k"])}</p>
        <h3>{t(S["t"])}</h3>
        <p class="stg-p">{t(S["p"])}</p>
        <p class="stg-d">{t(S["d"])}</p>
        <ul class="sq">{"".join(f"<li>{t(x)}</li>" for x in S["l"])}</ul>
      </div>''' for S in STAGES)
    qup = "".join(f'<div class="pr"><small>{k:02d}</small><b>{t(a)}</b><p>{t(d)}</p></div>'
                  for k, (a, d) in enumerate(QWEN_UP, 1))
    agents = "".join(f'<li><span class="tk">{t(a)}</span><span class="tz">{t(b)}</span><span class="td">{t(c)}</span></li>'
                     for a, b, c in AGENTS)
    terms = "".join(f'<li><b>{t(a)}</b><span>{t(b)}</span></li>' for a, b in TERMS)
    dg = CFG["diag"]
    diagrow = f'''<li class="cf-r cf-r--fix cf-r--dg"><label class="cf-c"><input type="checkbox" id="cfDiag" checked><span><b>{t(dg["name"])}</b><small>{t(dg["who"])}</small></span></label><span class="cf-d"></span><span class="cf-n"></span><output class="cf-p">{rub(dg["price"])}</output></li>'''
    cfrows = diagrow + "".join(rows)
    reco = "".join(f'<li><b>{t(a)}</b><span>{t(b)}</span></li>' for a, b in RECO)
    css = CSS
    return PAGE.replace("__CSS__", css).replace("__LEAD__", t(HERO_LEAD)).replace("__NOTE__", t(HERO_NOTE)) \
        .replace("__GAINS__", gains).replace("__MODS__", mods).replace("__PRINC__", princ) \
        .replace("__RULES__", rules).replace("__NRULES__", str(len(DATA_RULES))) \
        .replace("__EXPS__", exps).replace("__TOC__", toc).replace("__ABOUT__", t(ABOUT)) \
        .replace("__STAMP1__", t(STAMP[0])).replace("__STAMP2__", t(STAMP[1])) \
        .replace("__CFROWS__", cfrows).replace("__CFX__", cfx).replace("__RECO__", reco).replace("__TEACH1__", t(TEACH[0])).replace("__TEACH2__", t(TEACH[1])) \
        .replace("__CFG__", json.dumps(CFG, ensure_ascii=False)).replace("__CFGJS__", CFGJS) \
        .replace("__STAGES__", stages).replace("__QUP__", qup).replace("__QLEAD__", t(QWEN_LEAD)) \
        .replace("__AGENTS__", agents).replace("__ANOTE__", t(AGENTS_NOTE)).replace("__TERMS__", terms) \
        .replace("__PACKS__", packs).replace("__PNOTE__", t(PRICE_NOTE)).replace("__STEPS__", steps)


CFGJS = r"""
(function(){
  var C = window.CFG, d = document, list = d.getElementById('cfList');
  if(!list) return;
  var rows = [].slice.call(list.querySelectorAll('.cf-r[data-id]'));
  var byId = {}; C.mods.forEach(function(m){ byId[m.id] = m; });
  function k(n){ for(var i=0;i<C.tiers.length;i++) if(n<=C.tiers[i][0]) return C.tiers[i][1]; return C.tiers[C.tiers.length-1][1]; }
  function rub(v){ return Math.round(v).toString().replace(/\B(?=(\d{3})+(?!\d))/g,'\u00a0') + '\u00a0₽'; }
  function hrs(h){ return (Math.round(h*10)/10).toString().replace('.',','); }
  function lvl(r){ var b=r.querySelector('.cf-d button.on'); return b ? +b.dataset.l : 1; }
  function setLvl(r, l){ var m=byId[r.dataset.id]; if(m.price[l]==null) l=1; [].forEach.call(r.querySelectorAll('.cf-d button'), function(b){ b.classList.toggle('on', +b.dataset.l===l); b.setAttribute('aria-pressed', +b.dataset.l===l); }); }
  function apply(p){
    rows.forEach(function(r){ var v=p.m[r.dataset.id]; r.querySelector('.cf-on').checked=!!v; setLvl(r, v?v[0]:1); r.querySelector('select').value = v ? v[1] : 6; });
    [].forEach.call(d.querySelectorAll('#cfX input'), function(x){ x.checked = p.x.indexOf(x.value)>=0; });
    if(p.s!=null) d.getElementById('cfSup').value = String(p.s);
    d.getElementById('cfDiag').checked = p.a!==0;
    calc();
  }
  function state(){
    var dg=d.getElementById('cfDiag').checked, out=[], tot=C.start.price + (dg ? C.diag.price : 0), h=C.start.hours;
    rows.forEach(function(r){
      var m=byId[r.dataset.id], on=r.querySelector('.cf-on').checked, l=lvl(r), n=+r.querySelector('select').value;
      r.classList.toggle('off', !on);
      var pr = m.price[l]*k(n);
      r.querySelector('.cf-p').textContent = on ? rub(pr) : rub(pr);
      if(on){ tot+=pr; h+=m.hours[l]; out.push({m:m, l:l, n:n, p:pr}); }
    });
    var sup=+d.getElementById('cfSup').value, xs=[].filter.call(d.querySelectorAll('#cfX input'), function(x){ return x.checked; }).map(function(x){ return x.value; });
    return {mods:out, tot:tot + sup*C.support, base:tot, h:h, sup:sup, xs:xs, dg:dg};
  }
  function code(S){
    return S.mods.map(function(o){ return o.m.id + (o.l ? 'p' : 'o') + o.n; }).join('.') + '~' + S.xs.join('.') + '~' + S.sup + '~' + (S.dg ? 1 : 0);
  }
  function decode(c){
    try{
      var a=c.split('~'), m={};
      (a[0]||'').split('.').forEach(function(t){ var r=/^(\d\d)([op])(\d{1,2})$/.exec(t); if(r && byId[r[1]]) m[r[1]]=[r[2]==='p'?1:0, Math.min(20, Math.max(1, +r[3]))]; });
      return {m:m, x:(a[1]||'').split('.').filter(Boolean), s:Math.min(12, Math.max(0, +(a[2]||0))), a:a[3]==='0' ? 0 : 1};
    }catch(e){ return null; }
  }
  function link(S){ return C.url + '?c=' + encodeURIComponent(code(S)) + '#build'; }
  function calc(){
    var S=state();
    d.getElementById('cfTot').textContent = rub(S.tot); d.getElementById('cfBarTot').textContent = rub(S.tot);
    d.getElementById('cfMeta').textContent = (S.dg ? 'Аналитика, ' : '') + 'Старт и ' + S.mods.length + ' ' + (S.mods.length===1 ? 'модуль' : (S.mods.length>=2 && S.mods.length<=4 ? 'модуля' : 'модулей')) + ', около ' + hrs(S.h) + ' ч занятий' + (S.sup ? ', сопровождение ' + S.sup + ' мес.' : '');
    d.getElementById('cfXs').textContent = S.xs.length ? 'Плюс отдельным КП: ' + S.xs.length + ' ' + (S.xs.length===1 ? 'задача' : (S.xs.length<=4 ? 'задачи' : 'задач')) : '';
    return S;
  }
  function copy(s){
    if(navigator.clipboard && window.isSecureContext){ return navigator.clipboard.writeText(s).then(function(){ return true; }, function(){ return legacy(s); }); }
    return Promise.resolve(legacy(s));
  }
  function legacy(s){ var t=d.createElement('textarea'); t.value=s; t.setAttribute('readonly',''); t.style.position='fixed'; t.style.opacity='0'; d.body.appendChild(t); t.select(); var ok=false; try{ ok=d.execCommand('copy'); }catch(e){} d.body.removeChild(t); return ok; }
  var st=d.getElementById('cfSt');
  list.addEventListener('click', function(e){ var b=e.target.closest('.cf-d button'); if(!b || b.disabled) return; var r=b.closest('.cf-r'); r.querySelector('.cf-on').checked=true; setLvl(r, +b.dataset.l); calc(); });
  d.querySelector('.cf').addEventListener('change', calc);
  [].forEach.call(d.querySelectorAll('.cf-pre button'), function(b){ b.addEventListener('click', function(){ var p=C.presets[b.dataset.p]; apply({m:p.m, x:p.x, s:0}); }); });
  d.getElementById('cfLink').addEventListener('click', function(){
    var u=link(calc());
    copy(u).then(function(ok){ st.textContent = ok ? 'Ссылка скопирована. Страница откроется с этим выбором после ввода пароля.' : u; });
  });
  d.getElementById('cfBarSend').addEventListener('click', function(){ d.getElementById('cfLink').click(); });
  var bar=d.getElementById('cfBar'), sum=d.querySelector('.cf-sum'), inB=false, sumV=false;
  function bv(){ bar.hidden = !(inB && !sumV); }
  if('IntersectionObserver' in window){
    new IntersectionObserver(function(e){ inB=e[0].isIntersecting; bv(); }).observe(d.querySelector('.cf-main'));
    new IntersectionObserver(function(e){ sumV=e[0].isIntersecting; bv(); }).observe(sum);
  }
  var q = new URLSearchParams(location.search).get('c'), p = q && decode(q);
  apply(p && Object.keys(p.m).length ? p : {m:C.presets.B.m, x:[], s:0});
})();
"""


CSS = r"""
:root{
  color-scheme: light;
  --paper:#F6F4F0; --grid:#E1DDD5; --ink:#0A0F1A; --gray:#848A9A; --muted:#5A6070;
  --azure:#1A82FF; --blush:#EDC3D2; --cobalt:#2B4FD8; --midnight:#13234B; --powder:#BED0EE; --sand:#E6D9BE;
  --on-dark:#F6F4F0; --on-dark-2:#EDC3D2;
  --sans:'Inter Tight', 'Helvetica Neue', Arial, system-ui, sans-serif;
  --cols:4;
  --pad:max(16px, env(safe-area-inset-left, 0px)); --pad-r:max(16px, env(safe-area-inset-right, 0px));
}
@media (min-width: 900px){ :root{ --cols:8; --pad:max(32px, env(safe-area-inset-left, 0px)); --pad-r:max(32px, env(safe-area-inset-right, 0px)); } }
*{ box-sizing:border-box; }
html{ background:var(--paper); scroll-behavior:smooth; }
body{ margin:0; background:var(--paper); color:var(--ink); font-family:var(--sans); font-size:15px; line-height:1.35; -webkit-font-smoothing:antialiased; overflow-x:clip; }
a{ color:inherit; }
:focus-visible{ outline:2px solid var(--azure); outline-offset:3px; }
.band{ position:relative; padding-left:var(--pad); padding-right:var(--pad-r); border-bottom:1px solid var(--grid); }
.grid{ display:grid; grid-template-columns:repeat(var(--cols), minmax(0,1fr)); }
.grid > *{ min-width:0; }
.display{ margin:0; font-weight:800; letter-spacing:-0.045em; line-height:.92; text-wrap:balance; }
.display .g{ color:var(--gray); }
.small{ margin:0; font-size:12.5px; line-height:1.25; font-weight:500; color:var(--muted); }
.small b{ color:var(--ink); font-weight:700; }
h4{ margin:0 0 8px; font-size:12.5px; font-weight:800; letter-spacing:-0.01em; }

/* верхняя строка */
.topbar{ position:sticky; top:0; z-index:40; display:flex; align-items:center; gap:14px; height:52px; padding:0 var(--pad-r) 0 var(--pad); background:rgba(246,244,240,.95); -webkit-backdrop-filter:blur(8px); backdrop-filter:blur(8px); border-bottom:1.5px solid var(--ink); }
.tb-brand{ font-size:15px; font-weight:800; letter-spacing:-0.035em; text-decoration:none; white-space:nowrap; }
.tb-nav{ flex:1; display:flex; align-items:center; justify-content:flex-end; gap:16px; overflow-x:auto; scrollbar-width:none; }
.tb-nav::-webkit-scrollbar{ display:none; }
.tb-nav a{ font-size:12.5px; font-weight:700; text-decoration:none; color:var(--muted); white-space:nowrap; }
.tb-nav a:hover{ color:var(--ink); }
.tb-nav a.tb-cta{ color:var(--paper); background:var(--ink); padding:7px 12px; border-radius:999px; }
@media (max-width:700px){ .tb-nav a:not(.tb-cta){ display:none; } }
[id]{ scroll-margin-top:64px; }

/* шапка */
.head{ padding-block:18px 0; }
.brand{ grid-column:1/-1; font-size:clamp(34px, 9.5vw, 46px); padding-bottom:18px; }
.brand .g{ display:block; }
.head-text{ grid-column:span 4; padding:0 14px 18px 0; font-size:15px; line-height:1.32; font-weight:600; color:var(--ink); }
.head-text--2{ font-size:12.5px; font-weight:500; color:var(--muted); }
@media (min-width:900px){ .brand{ grid-column:span 5; font-size:52px; padding-right:20px; } .head-text{ grid-column:6 / span 3; padding-top:6px; } .head-text--2{ grid-column:6 / span 3; padding-top:0; } }
.kpis{ grid-column:1/-1; display:grid; grid-template-columns:repeat(2, minmax(0,1fr)); border-top:1.5px solid var(--ink); }
.kpi{ padding:12px 12px 14px 0; border-bottom:1px solid var(--grid); }
.kpi b{ display:block; font-size:clamp(24px, 6vw, 30px); font-weight:800; letter-spacing:-0.02em; line-height:.9; }
.kpi span{ display:block; margin-top:6px; font-size:12.5px; font-weight:600; color:var(--muted); line-height:1.15; }
@media (min-width:900px){ .kpis{ grid-template-columns:repeat(4, minmax(0,1fr)); } .kpi{ border-bottom:0; padding-block:16px 18px; } .kpi + .kpi{ border-left:1px solid var(--grid); padding-left:16px; } }

/* разделы */
.sec-head{ padding-block:20px 14px; border-top:1.5px solid var(--ink); }
.sec-title{ grid-column:span 4; font-size:clamp(28px, 7.4vw, 42px); padding-bottom:12px; }
.sec-note{ grid-column:span 4; }
@media (min-width:900px){ .sec-title{ grid-column:span 5; padding-bottom:0; } .sec-note{ grid-column:6 / span 3; padding-top:6px; } }
.wrap{ padding-block:18px 24px; }
.wrap > *{ grid-column:1/-1; }

/* что получит студия */
.tasks{ list-style:none; margin:0; padding:0; }
.tasks li{ display:grid; grid-template-columns:1fr; gap:4px; padding:14px 0; border-top:1px solid var(--grid); }
.tasks li:last-child{ border-bottom:1px solid var(--grid); }
.tk{ font-size:18px; font-weight:800; letter-spacing:-0.035em; line-height:1.05; }
.tz{ font-size:14px; font-weight:500; line-height:1.3; }
.td{ justify-self:start; margin-top:4px; font-size:13px; font-weight:700; line-height:1.25; color:var(--cobalt); }
.td::before{ content:"→ "; }
@media (min-width:900px){ .tasks li{ grid-template-columns:2fr 4fr 2fr; align-items:baseline; gap:16px; } .tk{ font-size:20px; } .td{ justify-self:end; margin-top:0; text-align:right; } }

/* модули */
.mod-g{ padding-block:18px 20px; row-gap:12px; }
.mod-n{ grid-column:span 4; }
.nn{ font-size:36px; font-weight:800; letter-spacing:-0.02em; line-height:.8; }
.mod-main{ grid-column:span 4; display:flex; flex-direction:column; gap:10px; }
.mod-side{ grid-column:span 4; }
@media (min-width:900px){ .mod-n{ grid-column:span 1; } .mod-main{ grid-column:2 / span 4; padding-right:24px; } .mod-side{ grid-column:6 / span 3; } .nn{ font-size:44px; } }
.mod-title{ font-size:clamp(22px, 5.6vw, 28px); line-height:1; }
.mod-title .g{ display:block; margin-top:4px; font-size:.62em; letter-spacing:-0.035em; line-height:1; }
.mod-meta{ display:flex; flex-wrap:wrap; gap:2px 14px; margin:0; font-size:13px; line-height:1.3; }
.mod-meta b{ font-weight:700; color:var(--ink); }
.mod-meta span{ font-weight:600; color:var(--muted); }
.sq{ list-style:none; margin:0; padding:0; display:flex; flex-direction:column; gap:8px; }
.sq li{ display:grid; grid-template-columns:16px minmax(0,1fr); gap:8px; font-size:14px; line-height:1.3; font-weight:500; }
.sq li::before{ content:''; width:6px; height:6px; border-radius:50%; background:var(--cobalt); margin-top:6px; }
.box{ padding:14px 16px 16px; border-radius:10px; background:var(--midnight); color:var(--on-dark); }
.box h4{ font-size:10.5px; font-weight:700; letter-spacing:.08em; text-transform:uppercase; color:var(--blush); margin-bottom:8px; }
.box .sq li::before{ background:var(--blush); }
.box p{ margin:0; font-size:14px; line-height:1.3; font-weight:600; letter-spacing:-0.01em; }

.mod-sp{ margin:0; font-size:13.5px; line-height:1.3; font-weight:600; color:var(--cobalt); }
.mod-sp b{ display:block; margin-bottom:3px; font-size:10.5px; font-weight:700; letter-spacing:.08em; text-transform:uppercase; color:var(--ink); }

/* этапы */
.stgs{ display:grid; grid-template-columns:1fr; gap:12px; }
.stg{ display:flex; flex-direction:column; gap:8px; padding:16px 16px 18px; border-radius:12px; background:#fff; box-shadow:inset 0 0 0 1px var(--grid); }
.stg:first-child{ background:var(--midnight); color:var(--on-dark); box-shadow:none; }
.stg:first-child .stg-k{ color:var(--blush); }
.stg:first-child .stg-d{ color:rgba(246,244,240,.85); }
.stg:first-child .sq li::before{ background:var(--blush); }
.stg-k{ margin:0; font-size:10.5px; font-weight:700; letter-spacing:.08em; text-transform:uppercase; color:var(--gray); }
.stg h3{ margin:0; font-size:19px; font-weight:800; letter-spacing:-0.04em; line-height:1; }
.stg-p{ margin:0; font-size:clamp(22px, 5.6vw, 26px); font-weight:800; letter-spacing:-0.02em; line-height:.95; }
.stg-d{ margin:0 0 4px; font-size:13.5px; font-weight:500; line-height:1.35; color:var(--muted); }
.stg .sq li{ font-size:13.5px; }
@media (min-width:900px){ .stgs{ grid-template-columns:repeat(3, minmax(0,1fr)); } }
#qwen .ag-k{ margin-top:28px; }
#qwen .prs{ margin-bottom:4px; }

/* условия */
.terms{ list-style:none; margin:0; padding:0; border-top:1px solid var(--grid); }
.terms li{ display:grid; grid-template-columns:1fr; gap:4px; padding:12px 0 13px; border-bottom:1px solid var(--grid); }
.terms b{ font-size:15px; font-weight:800; letter-spacing:-0.025em; line-height:1.1; }
.terms span{ font-size:14px; font-weight:500; line-height:1.35; }
@media (min-width:900px){ .terms li{ grid-template-columns:2fr 6fr; gap:16px; align-items:baseline; } }

/* принципы */
.teach{ display:grid; grid-template-columns:1fr; gap:4px; padding:0 0 16px; }
.teach-t{ margin:0; font-size:clamp(16px, 4vw, 18px); font-weight:600; letter-spacing:-0.02em; line-height:1.3; max-width:58ch; }
@media (min-width:900px){ .teach{ grid-template-columns:2fr 6fr; gap:16px; align-items:baseline; } }
.prs{ display:grid; grid-template-columns:1fr; border-top:1px solid var(--grid); }
.pr{ padding:14px 0 16px; border-bottom:1px solid var(--grid); }
.pr small{ font-size:11px; font-weight:700; color:var(--gray); }
.pr b{ display:block; margin:6px 0 6px; font-size:17px; font-weight:800; letter-spacing:-0.035em; line-height:1.02; }
.pr p{ margin:0; font-size:13.5px; line-height:1.32; color:var(--muted); font-weight:500; }
@media (min-width:900px){ .prs{ grid-template-columns:repeat(4, minmax(0,1fr)); } .pr{ padding-right:18px; border-bottom:0; } .pr + .pr{ border-left:1px solid var(--grid); padding-left:16px; } }

/* данные: тёмная полоса */
.dark{ background:var(--midnight); color:var(--on-dark); border-bottom:0; }
.dk{ padding-block:22px 26px; row-gap:14px; }
.dk-k{ grid-column:span 4; }
.dk-k .small{ color:rgba(246,244,240,.75); }
.dk-mark{ display:block; font-size:clamp(44px, 12vw, 64px); font-weight:800; letter-spacing:-0.02em; line-height:.8; margin-top:10px; }
.dk-title{ grid-column:span 4; font-size:clamp(26px, 6.8vw, 38px); }
.dk-title .g{ color:var(--on-dark-2); }
.dk-list{ grid-column:span 4; list-style:none; margin:0; padding:0; counter-reset:r; }
.dk-list li{ counter-increment:r; display:grid; grid-template-columns:30px minmax(0,1fr); gap:10px; padding:10px 0; border-top:1px solid rgba(246,244,240,.18); font-size:14px; line-height:1.3; font-weight:500; }
.dk-list li::before{ content:counter(r); display:grid; place-items:center; width:24px; height:24px; border-radius:50%; background:var(--blush); color:var(--midnight); font-size:12px; font-weight:800; }
@media (min-width:900px){ .dk-k{ grid-column:span 2; } .dk-title{ grid-column:3 / span 6; } .dk-list{ grid-column:3 / span 6; } }

/* опыт */
.stamp{ grid-column:1/-1; justify-self:start; margin:0 0 14px; display:inline-flex; flex-wrap:wrap; align-items:center; gap:4px 8px; padding:7px 14px 8px; border-radius:999px; background:var(--midnight); color:var(--on-dark); font-size:11.5px; font-weight:700; letter-spacing:.08em; text-transform:uppercase; line-height:1.15; }
.stamp i{ width:8px; height:8px; border-radius:50%; background:var(--blush); flex:none; }
.stamp b{ font-weight:800; color:var(--blush); }
.stamp span{ color:var(--on-dark); }
.cf{ display:grid; grid-template-columns:1fr; gap:24px; }
.cf-pre{ display:flex; flex-wrap:wrap; align-items:center; gap:8px; margin:0 0 14px; }
.cf-pre span{ font-size:12.5px; font-weight:700; color:var(--muted); margin-right:4px; }
.cf-pre button, .cf-d button{ font:inherit; font-size:12.5px; font-weight:700; padding:6px 12px; border:0; background:#fff; color:var(--ink); box-shadow:inset 0 0 0 1px var(--ink); border-radius:999px; cursor:pointer; }
.cf-pre button:hover, .cf-pre button.on{ background:var(--midnight); color:var(--paper); box-shadow:none; }
.cf-d button{ box-shadow:inset 0 0 0 1px var(--grid); }
.cf-l{ list-style:none; margin:0; padding:0; border-top:1px solid var(--grid); }
.cf-r{ display:grid; grid-template-columns:1fr auto; grid-template-areas:"c p" "d n"; gap:8px 12px; align-items:center; padding:10px 0; border-bottom:1px solid var(--grid); }
.cf-c{ grid-area:c; display:flex; gap:10px; align-items:flex-start; cursor:pointer; }
.cf-c input, .cf-x input{ width:18px; height:18px; margin:2px 0 0; accent-color:var(--cobalt); flex:none; }
.cf-c b{ display:block; font-size:14.5px; font-weight:800; letter-spacing:-0.02em; }
.cf-c i{ font-style:normal; color:var(--gray); font-size:11px; font-weight:700; margin-right:8px; }
.cf-c small, .cf-x small{ display:block; font-size:12.5px; color:var(--muted); font-weight:500; margin-top:2px; }
.cf-d{ grid-area:d; display:flex; gap:6px; padding-left:28px; }
.cf-d button[disabled]{ opacity:.3; cursor:default; }
.cf-d button.on{ background:var(--midnight); color:var(--paper); box-shadow:none; }
.cf-n{ grid-area:n; display:flex; align-items:center; gap:6px; justify-self:end; font-size:12.5px; font-weight:700; color:var(--muted); }
.cf select, .cf textarea, .cf input[type=text]{ font:inherit; font-size:16px; color:var(--ink); background:#fff; border:1px solid #CFCAC0; border-radius:8px; padding:6px 8px; }
.cf-p{ grid-area:p; justify-self:end; font-size:14.5px; font-weight:700; white-space:nowrap; }
.cf-r.off .cf-d, .cf-r.off .cf-n{ opacity:.35; pointer-events:none; }
.cf-r.off .cf-p{ color:var(--gray); font-weight:600; }
.cf-more{ margin:8px 0 0; font-size:12.5px; color:var(--muted); }
.cf-sup{ display:flex; flex-wrap:wrap; align-items:center; justify-content:space-between; gap:8px; margin:18px 0 0; padding:12px 0; border-top:1px solid var(--grid); border-bottom:1px solid var(--grid); font-size:14px; font-weight:700; }
.cf-h{ margin:26px 0 6px; font-size:clamp(19px, 4.6vw, 22px); font-weight:800; letter-spacing:-0.04em; line-height:1; }
.cf-h span{ color:var(--gray); }
.cf-p2{ margin:0 0 10px; font-size:13.5px; color:var(--muted); font-weight:500; }
.cf-x{ list-style:none; margin:0; padding:0; border-top:1px solid var(--grid); }
.cf-x label{ display:grid; grid-template-columns:auto 1fr; grid-template-areas:"i t" "i e"; gap:2px 10px; padding:11px 0; border-bottom:1px solid var(--grid); cursor:pointer; }
.cf-x input{ grid-area:i; }
.cf-g{ padding:16px 0 6px; border-bottom:1px solid var(--grid); font-size:10.5px; font-weight:700; letter-spacing:.08em; text-transform:uppercase; color:var(--gray); }
.cf-xn{ padding:10px 0 0; font-size:12.5px; color:var(--muted); }
.cf-x span{ grid-area:t; }
.cf-x b{ font-size:14px; font-weight:800; letter-spacing:-0.015em; }
.cf-x em{ grid-area:e; font-style:normal; font-size:12.5px; font-weight:700; color:var(--cobalt); }
.cf-r2{ list-style:none; margin:0; padding:0; counter-reset:rc; border-top:1px solid var(--grid); }
.cf-r2 li{ counter-increment:rc; display:grid; grid-template-columns:30px minmax(0,1fr); column-gap:10px; padding:10px 0; border-bottom:1px solid var(--grid); }
.cf-r2 li::before{ content:counter(rc); grid-row:span 2; display:grid; place-items:center; width:22px; height:22px; border-radius:50%; background:var(--midnight); color:var(--blush); font-size:11.5px; font-weight:800; }
.cf-r2 b{ font-size:14px; font-weight:800; letter-spacing:-0.015em; }
.cf-r2 span{ font-size:13px; line-height:1.35; color:var(--muted); font-weight:500; }
.cf-sum{ align-self:start; padding:18px; border-radius:12px; background:var(--midnight); color:var(--on-dark); }
.cf-sk{ margin:0; font-size:10.5px; font-weight:700; letter-spacing:.08em; text-transform:uppercase; color:var(--powder); }
.cf-tot{ margin:6px 0 0; font-size:clamp(28px, 7vw, 34px); font-weight:800; letter-spacing:-0.02em; line-height:1; }
.cf-meta{ margin:8px 0 0; font-size:13px; color:var(--powder); font-weight:500; }
.cf-xs{ margin:10px 0 0; font-size:12.5px; color:var(--on-dark-2); font-weight:600; }
.cf-xs:empty{ display:none; }
.cf-sum .btn{ display:flex; justify-content:center; width:100%; margin:12px 0 0; text-align:center; cursor:pointer; font:inherit; font-size:14px; font-weight:700; }
.cf-send{ background:var(--blush) !important; color:var(--ink) !important; border-color:var(--blush) !important; }
.cf-link{ color:var(--on-dark) !important; border-color:var(--on-dark) !important; background:transparent !important; }
.cf-st{ margin:12px 0 0; font-size:12px; line-height:1.35; color:var(--powder); }
@media (min-width:700px){ .cf-r{ grid-template-columns:1fr auto auto 104px; grid-template-areas:"c d n p"; } .cf-d{ padding-left:0; } .cf-x label{ grid-template-columns:auto 1fr auto; grid-template-areas:"i t e"; } }
@media (min-width:1000px){ .cf{ grid-template-columns:5fr 2fr; gap:32px; } .cf-sum{ position:sticky; top:68px; } }
.cf-bar{ position:fixed; left:0; right:0; bottom:0; z-index:45; display:flex; align-items:center; justify-content:space-between; gap:12px; padding:10px var(--pad-r) calc(10px + env(safe-area-inset-bottom, 0px)) var(--pad); background:var(--midnight); color:var(--on-dark); }
.cf-bar[hidden]{ display:none; }
.cf-bar small{ display:block; font-size:10.5px; font-weight:700; letter-spacing:.08em; text-transform:uppercase; color:var(--powder); }
.cf-bar b{ font-size:19px; font-weight:800; letter-spacing:-0.01em; }
.cf-bar .btn{ background:var(--blush); color:var(--ink); border-color:var(--blush); cursor:pointer; font:inherit; font-weight:700; }
@media (min-width:1000px){ .cf-bar{ display:none !important; } }
@media print{ .cf-sum .btn, .cf-st, .cf-bar{ display:none !important; } }
.exps{ display:grid; gap:28px; }
.toc{ padding-top:22px; padding-bottom:22px; }
.toc-h{ margin:0 0 10px; font-size:10.5px; font-weight:700; letter-spacing:.08em; text-transform:uppercase; color:var(--gray); }
.toc-l{ list-style:none; margin:0; padding:0; display:grid; grid-template-columns:1fr; border-top:1px solid var(--grid); }
.toc-l a{ display:grid; grid-template-columns:34px 1fr; column-gap:8px; padding:8px 0; border-bottom:1px solid var(--grid); text-decoration:none; }
.toc-l a:hover b{ color:var(--azure); }
.toc-n{ font-size:11px; font-weight:700; color:var(--gray); padding-top:2px; }
.toc-l b{ font-size:14.5px; font-weight:800; letter-spacing:-0.02em; }
.toc-l a > span:last-child{ grid-column:2; font-size:12.5px; color:var(--muted); font-weight:500; }
@media (min-width:900px){ .toc-l{ grid-template-columns:1fr 1fr; column-gap:32px; } }
.exp{ display:grid; grid-template-columns:1fr; gap:18px; }
.exp-k{ margin:0 0 8px; font-size:10.5px; font-weight:700; letter-spacing:.08em; text-transform:uppercase; color:var(--gray); }
.exp h3{ margin:0; font-size:clamp(19px, 4.8vw, 23px); line-height:1.05; font-weight:800; letter-spacing:-0.04em; line-height:1; }
.tags{ display:flex; flex-wrap:wrap; gap:4px 0; list-style:none; margin:12px 0 0; padding:0; }
.tags li{ font-size:13.5px; font-weight:600; color:var(--ink); }
.tags li + li::before{ content:"·"; margin:0 8px; color:var(--gray); }
.about{ margin:22px 0 0; padding-top:14px; border-top:1px solid var(--grid); font-size:13.5px; line-height:1.35; font-weight:500; color:var(--muted); }
.note{ margin:14px 0 0; padding:10px 12px; border-left:3px solid var(--azure); background:rgba(26,130,255,.06); font-size:13.5px; line-height:1.35; font-weight:500; }
@media (min-width:900px){ .exp{ grid-template-columns:5fr 3fr; gap:32px; } }

/* варианты */
.pks{ display:grid; grid-template-columns:1fr; gap:12px; }
.pk{ display:flex; flex-direction:column; gap:8px; padding:16px; border-radius:12px; background:#fff; box-shadow:inset 0 0 0 1px var(--grid); }
.pk:nth-child(3){ background:var(--cobalt); color:var(--on-dark); box-shadow:none; }
.pk:nth-child(3) .pk-w{ color:rgba(246,244,240,.85); }
.pk:nth-child(3) .pk-id{ background:var(--paper); color:var(--cobalt); }
.pk-rec{ background:var(--midnight); color:var(--on-dark); box-shadow:none; }
.pk-k{ display:flex; justify-content:space-between; align-items:center; margin:0; }
.pk-id{ display:grid; place-items:center; width:26px; height:26px; border-radius:50%; background:var(--ink); color:var(--paper); font-weight:800; font-size:13px; }
.pk-rec .pk-id{ background:var(--blush); color:var(--midnight); }
.pk-tag{ padding:4px 10px 5px; border-radius:999px; background:var(--blush); color:var(--midnight); font-size:11.5px; font-weight:800; }
.pk h3{ margin:0; font-size:19px; font-weight:800; letter-spacing:-0.04em; line-height:1; }
.pk-price{ margin:0; font-size:clamp(26px, 6.5vw, 32px); font-weight:800; letter-spacing:-0.02em; line-height:.95; }
.pk-h{ margin:0; font-size:13px; font-weight:700; line-height:1.3; }
.pk-w{ margin:0; font-size:13.5px; font-weight:500; line-height:1.35; color:var(--muted); }
.pk-rec .pk-w{ color:rgba(246,244,240,.85); }
@media (min-width:900px){ .pks{ grid-template-columns:repeat(3, minmax(0,1fr)); } }

/* как начинаем */
.steps{ list-style:none; margin:0; padding:0; display:grid; grid-template-columns:1fr; border-top:1px solid var(--grid); }
.steps li{ display:grid; align-content:start; grid-template-columns:30px minmax(0,1fr); column-gap:10px; padding:14px 0; border-bottom:1px solid var(--grid); }
.st-n{ grid-row:span 2; font-size:22px; font-weight:800; letter-spacing:-0.02em; line-height:.9; }
.steps b{ font-size:16px; font-weight:800; letter-spacing:-0.03em; line-height:1.05; }
.steps p{ margin:4px 0 0; font-size:13.5px; line-height:1.32; color:var(--muted); font-weight:500; }
@media (min-width:900px){ .steps{ grid-template-columns:repeat(4, minmax(0,1fr)); } .steps li{ border-bottom:0; padding-right:16px; } .steps li + li{ border-left:1px solid var(--grid); padding-left:16px; } }

/* подвал */
.foot{ padding-block:22px 30px; row-gap:12px; }
.foot-a{ grid-column:span 4; }
.foot-a b{ display:block; font-size:clamp(20px, 5vw, 24px); font-weight:800; letter-spacing:-0.045em; line-height:1; }
.foot-a p{ margin:8px 0 0; font-size:13px; font-weight:600; color:var(--muted); }
.foot-b{ grid-column:span 4; display:flex; flex-wrap:wrap; gap:8px; align-items:flex-start; }
.btn{ display:inline-flex; align-items:center; height:42px; padding:0 18px; border-radius:999px; background:var(--ink); color:var(--paper); font-size:14px; font-weight:700; text-decoration:none; }
.btn-o{ background:none; color:var(--ink); border:1px solid var(--ink); }
@media (min-width:900px){ .foot-b{ grid-column:6 / span 3; justify-content:flex-end; } }

@media print{ .topbar{ display:none; } .band{ break-inside:avoid; } }
"""

PAGE = """<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow, noarchive">
<meta name="referrer" content="no-referrer">
<meta name="color-scheme" content="light">
<meta name="theme-color" content="#F6F4F0">
<title>DЮПЛЕКС × AI2ARCH — обучение команды работе с ИИ</title>
<link rel="icon" type="image/x-icon" href="/favicon.ico">
<link rel="icon" type="image/png" sizes="32x32" href="/favicon-32x32.png">
<link rel="apple-touch-icon" sizes="180x180" href="/apple-touch-icon.png">
<link rel="stylesheet" href="/assets/fonts.css">
<style>__CSS__</style>
</head>
<body>
<div class="topbar">
  <a class="tb-brand" href="#top">DЮПЛЕКС × AI2ARCH</a>
  <nav class="tb-nav" aria-label="Разделы">
    <a href="#plan">Этапы</a><a href="#program">Программа</a><a href="#qwen">Qwen и&nbsp;агенты</a><a href="#price">Стоимость</a><a href="#terms">Условия</a><a class="tb-cta" href="#build">Собрать программу</a>
  </nav>
</div>

<header class="band head" id="top">
  <div class="grid">
    <p class="stamp"><i></i><b>__STAMP1__</b><span>__STAMP2__</span></p>
    <h1 class="display brand">DЮПЛЕКС × AI2ARCH <span class="g">Обучение команды работе с&nbsp;ИИ</span></h1>
    <p class="head-text">__LEAD__</p>
    <p class="head-text head-text--2">__NOTE__</p>
    <div class="kpis">
      <div class="kpi"><b>3</b><span>этапа: аналитика, практикум, агенты</span></div>
      <div class="kpi"><b>13</b><span>встреч онлайн, без выезда</span></div>
      <div class="kpi"><b>19,5&nbsp;ч</b><span>практики на текущих проектах студии</span></div>
      <div class="kpi"><b>5</b><span>ролей студии: от дизайнера до руководства</span></div>
    </div>
  </div>
</header>

<nav class="band toc" aria-label="Содержание"><div class="grid wrap">
  <h2 class="toc-h">Содержание</h2>
  <ol class="toc-l">__TOC__</ol>
</div></nav>

<section id="plan" aria-labelledby="plan-h">
  <div class="band sec-head"><div class="grid">
    <h2 class="display sec-title" id="plan-h">Три этапа <span class="g">от&nbsp;аналитики до&nbsp;агентов</span></h2>
    <p class="small sec-note"><b>Каждый этап — отдельное решение студии.</b> Аналитика показывает, где ИИ ускоряет работу, и&nbsp;по&nbsp;ней собираем практикум и&nbsp;агентов.</p>
  </div></div>
  <div class="band"><div class="grid wrap"><div class="stgs">__STAGES__</div></div></div>
</section>

<section id="gains" aria-labelledby="gains-h">
  <div class="band sec-head"><div class="grid">
    <h2 class="display sec-title" id="gains-h">Что <span class="g">ускоряем</span></h2>
    <p class="small sec-note"><b>По ролям.</b> Ваши шаблоны и&nbsp;стандарты остаются как есть, ИИ встраиваем в&nbsp;них. Синим отмечено то, что остаётся у&nbsp;команды.</p>
  </div></div>
  <div class="band"><div class="grid wrap"><ul class="tasks">__GAINS__</ul></div></div>
</section>

<section id="program" aria-labelledby="program-h">
  <div class="band sec-head"><div class="grid">
    <h2 class="display sec-title" id="program-h">Программа <span class="g">практикума</span></h2>
    <p class="small sec-note"><b>Онлайн, группами по&nbsp;ролям.</b> Модуль практики — две встречи по&nbsp;1,5&nbsp;часа, между ними задание на&nbsp;вашем текущем проекте. Состав уточняем по&nbsp;итогам аналитики.</p>
  </div></div>
__MODS__
</section>

<section id="how" aria-labelledby="how-h">
  <div class="band sec-head"><div class="grid">
    <h2 class="display sec-title" id="how-h">Как проходит <span class="g">онлайн</span></h2>
    <p class="small sec-note"><b>Выезд не&nbsp;нужен.</b> Видеосвязь студии, демонстрация экрана и&nbsp;чат группы: показываем приём, команда делает на&nbsp;своём проекте, вместе проверяем результат.</p>
  </div></div>
  <div class="band"><div class="grid wrap"><div class="teach"><p class="exp-k">__TEACH1__</p><p class="teach-t">__TEACH2__</p></div><div class="prs">__PRINC__</div></div></div>
</section>

<section id="qwen" aria-labelledby="qwen-h">
  <div class="band sec-head"><div class="grid">
    <h2 class="display sec-title" id="qwen-h">Ваш Qwen <span class="g">и&nbsp;агенты</span></h2>
    <p class="small sec-note">__QLEAD__</p>
  </div></div>
  <div class="band"><div class="grid wrap">
    <p class="exp-k">Как усилить внутренний ИИ</p>
    <div class="prs">__QUP__</div>
    <p class="exp-k ag-k">Что можно отдать агентам</p>
    <ul class="tasks">__AGENTS__</ul>
    <p class="note">__ANOTE__</p>
  </div></div>
</section>

<section class="band dark" id="data" aria-labelledby="data-h">
  <div class="grid dk">
    <div class="dk-k"><p class="small">Правила данных</p><span class="dk-mark">__NRULES__</span></div>
    <h2 class="display dk-title" id="data-h">Данные клиентов <span class="g">остаются в&nbsp;студии</span></h2>
    <ol class="dk-list">__RULES__</ol>
  </div>
</section>

<section id="exp" aria-labelledby="exp-h">
  <div class="band sec-head"><div class="grid">
    <h2 class="display sec-title" id="exp-h">Опыт <span class="g">внедрения</span></h2>
    <p class="small sec-note">Название бюро не&nbsp;указываем: конфиденциальность в&nbsp;договоре обоюдная.</p>
  </div></div>
  <div class="band"><div class="grid wrap">
    <div class="exps">__EXPS__</div>
    <p class="about">__ABOUT__</p>
  </div></div>
</section>

<section id="price" aria-labelledby="price-h">
  <div class="band sec-head"><div class="grid">
    <h2 class="display sec-title" id="price-h">Варианты <span class="g">и&nbsp;стоимость</span></h2>
    <p class="small sec-note"><b>Онлайн, по&nbsp;прайсу ai2arch.ru/corp, с&nbsp;аналитикой.</b> Модули и&nbsp;глубину можно собрать иначе.</p>
  </div></div>
  <div class="band"><div class="grid wrap">
    <div class="pks">__PACKS__</div>
    <p class="note">__PNOTE__</p>
  </div></div>
</section>

<section id="build" aria-labelledby="build-h">
  <div class="band sec-head"><div class="grid">
    <h2 class="display sec-title" id="build-h">Соберите <span class="g">программу</span></h2>
    <p class="small sec-note"><b>Ориентир по&nbsp;прайсу ai2arch.ru/corp.</b> Отметьте этапы, модули и&nbsp;число людей, затем скопируйте ссылку на&nbsp;выбор.</p>
  </div></div>
  <div class="band"><div class="grid wrap">
    <div class="cf">
      <div class="cf-main">
        <div class="cf-pre"><span>Начать с&nbsp;варианта</span><button type="button" data-p="A">A · Обзор</button><button type="button" data-p="B">B · Практикум</button><button type="button" data-p="C">C · Практикум и&nbsp;агент</button></div>
        <ol class="cf-l" id="cfList">__CFROWS__</ol>
        <p class="cf-more">Больше 20&nbsp;человек в&nbsp;группе — второй поток, считаем на&nbsp;созвоне.</p>
        <label class="cf-sup">Сопровождение после обучения, 30&nbsp;000&nbsp;₽ в&nbsp;месяц
          <select id="cfSup"><option value="0">не нужно</option><option value="1">1 месяц</option><option value="3">3 месяца</option><option value="6">6 месяцев</option></select></label>
        <h3 class="cf-h">Дополнительно <span>отдельным коммерческим предложением</span></h3>
        <p class="cf-p2">Этих задач нет в&nbsp;прайсе обучения. Отметьте, что интересно: объём и&nbsp;цену обсудим отдельно, в&nbsp;итог ниже они не&nbsp;входят.</p>
        <ul class="cf-x" id="cfX">__CFX__</ul>
        <h3 class="cf-h">Рекомендуем</h3>
        <ol class="cf-r2">__RECO__</ol>
      </div>
      <aside class="cf-sum" aria-live="polite">
        <p class="cf-sk">Ориентир по&nbsp;прайсу</p>
        <p class="cf-tot" id="cfTot">—</p>
        <p class="cf-meta" id="cfMeta"></p>
        <p class="cf-xs" id="cfXs"></p>
        <button type="button" class="btn cf-send" id="cfLink">Скопировать ссылку на&nbsp;этот выбор</button>
        <p class="cf-st" id="cfSt">По&nbsp;ссылке страница откроется с&nbsp;этим выбором после ввода пароля. Её можно переслать руководителю студии.</p>
      </aside>
    </div>
  </div></div>
  <div class="cf-bar" id="cfBar" hidden><span><small>Ориентир</small><b id="cfBarTot">—</b></span><button type="button" class="btn" id="cfBarSend">Скопировать ссылку</button></div>
</section>

<section id="terms" aria-labelledby="terms-h">
  <div class="band sec-head"><div class="grid">
    <h2 class="display sec-title" id="terms-h">Условия <span class="g">работы</span></h2>
    <p class="small sec-note"><b>Как мы работаем.</b> NDA, договор, оплата и&nbsp;документы по&nbsp;каждому этапу.</p>
  </div></div>
  <div class="band"><div class="grid wrap"><ul class="terms">__TERMS__</ul></div></div>
</section>

<section id="start" aria-labelledby="start-h">
  <div class="band sec-head"><div class="grid">
    <h2 class="display sec-title" id="start-h">Как <span class="g">начинаем</span></h2>
  </div></div>
  <div class="band"><div class="grid wrap"><ol class="steps">__STEPS__</ol></div></div>
</section>

<footer class="band">
  <div class="grid foot">
    <div class="foot-a"><b>Александр Кулешов</b><p>AI2ARCH · лаборатория проектного интеллекта</p></div>
    <div class="foot-b"><a class="btn" href="https://t.me/alkuleshov">Написать в&nbsp;Telegram</a><a class="btn btn-o" href="https://ai2arch.ru/corp">Конструктор программ</a></div>
  </div>
</footer>
<script>window.CFG=__CFG__;</script>
<script>__CFGJS__</script>
</body>
</html>
"""

SHELL = """<!DOCTYPE html>
<html lang="ru"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow, noarchive"><meta name="referrer" content="no-referrer"><meta name="theme-color" content="#F6F4F0">
<title>DЮПЛЕКС × AI2ARCH — обучение команды</title>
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
    <p class="k"><img src="/images/ai2arch-sign.png" alt="">Концепция обучения</p>
    <h1>DЮПЛЕКС × AI2ARCH <span class="g" id="g">Обучение команды</span></h1>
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
  /* пароль без учёта регистра и пробелов */
  function norm(s){ return s.toLowerCase().replace(/\\s+/g,''); }
  function b64(s){ var r=atob(s), a=new Uint8Array(r.length); for(var i=0;i<r.length;i++) a[i]=r.charCodeAt(i); return a; }
  async function keyFrom(pass){
    var base=await crypto.subtle.importKey('raw', new TextEncoder().encode(norm(pass)), 'PBKDF2', false, ['deriveKey']);
    return crypto.subtle.deriveKey({name:'PBKDF2', salt:b64(D.s), iterations:D.i, hash:'SHA-256'}, base, {name:'AES-GCM', length:256}, true, ['decrypt']);
  }
  async function decrypt(key){ return new TextDecoder().decode(await crypto.subtle.decrypt({name:'AES-GCM', iv:b64(D.n)}, key, b64(D.c))); }
  function show(html){
    var hash=location.hash;
    d.open(); d.write(html); d.close();
    if(hash && hash!=='#top'){ setTimeout(function(){ var el=d.getElementById(hash.slice(1)); if(el) el.scrollIntoView(); }, 80); } else { window.scrollTo(0,0); }
  }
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
  function magic(html){
    inp.disabled=true; bt.disabled=true; er.textContent='';
    if(calm){ show(html); return; }
    var say=d.createElement('span'); say.className='say'; say.textContent='Открываем предложение'; f.querySelector('.pill').appendChild(say);
    f.classList.add('opening');
    burst(22,0); burst(16,.45); burst(10,.95);
    d.getElementById('g').classList.add('shine');
    setTimeout(function(){ d.body.classList.add('leave'); }, 1650);
    setTimeout(function(){ show(html); }, 2250);
  }
  function nope(){ er.textContent='Неверный пароль'; f.classList.remove('shake'); void f.offsetWidth; f.classList.add('shake'); inp.select(); }
  f.addEventListener('submit', async function(ev){
    ev.preventDefault(); er.textContent='';
    if(!(window.crypto&&crypto.subtle)){ er.textContent='Откройте страницу по защищённой ссылке https://'; return; }
    bt.disabled=true;
    var key, html;
    try{ key=await keyFrom(inp.value); html=await decrypt(key); }
    catch(x){ bt.disabled=false; nope(); return; }
    try{ var raw=await crypto.subtle.exportKey('raw', key); sessionStorage.setItem('dpx_k', btoa(String.fromCharCode.apply(null,new Uint8Array(raw)))); }catch(x){}
    magic(html);
  });
  window.addEventListener('load', function(){
    try{
      var saved=sessionStorage.getItem('dpx_k');
      if(saved && window.crypto && crypto.subtle){
        crypto.subtle.importKey('raw', b64(saved), {name:'AES-GCM'}, false, ['decrypt']).then(decrypt).then(function(h){ show(h); }, function(){ sessionStorage.removeItem('dpx_k'); });
      }
    }catch(x){}
  });
})();
</script></body></html>
"""


def norm(pw):
    return re.sub(r'\s+', '', pw.lower())


def previews(plain):
    """Размытые снимки начала страницы для фона входа (размытие запечено, текст не восстановить)."""
    import base64, io
    from PIL import Image, ImageFilter
    from playwright.sync_api import sync_playwright
    tmp = "/tmp/duplex_plain.html"; open(tmp, "w", encoding="utf-8").write(plain)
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
    salt, nonce = secrets.token_bytes(16), secrets.token_bytes(12)
    key = PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=salt, iterations=iters).derive(norm(password).encode("utf-8"))
    ct = AESGCM(key).encrypt(nonce, plain.encode("utf-8"), None)
    b = lambda x: base64.b64encode(x).decode()
    pd, pm = previews(plain)
    return (SHELL.replace("__PREV_D__", pd).replace("__PREV_M__", pm)
                 .replace("__PAYLOAD__", json.dumps({"s": b(salt), "n": b(nonce), "i": iters, "c": b(ct)})))


if __name__ == "__main__":
    plain = build()
    pw = os.environ.get("DPX_PASS")
    if "--plain" in sys.argv or not pw:
        path = "/tmp/duplex_plain.html"; open(path, "w", encoding="utf-8").write(plain)
        print("plain ->", path, "(в сайт не попадает; для публикации задайте DPX_PASS)")
    else:
        open(OUT, "w", encoding="utf-8").write(encrypt(plain, pw))
        print("ok (encrypted)", OUT, os.path.getsize(OUT))
