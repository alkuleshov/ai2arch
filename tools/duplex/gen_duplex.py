#!/usr/bin/env python3
"""Страница предложения для студии Duplex → /home/claude/ai2arch/corp/duplex.html (ai2arch.ru/corp/duplex).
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
    for n, title, sub, who, dur, what, res in MODULES:
        g = f' <span class="g">{t(sub)}</span>' if sub else ''
        li = "".join(f'<li>{t(x)}</li>' for x in what)
        mods.append(f'''
  <article class="band mod" id="m{n}">
    <div class="grid mod-g">
      <div class="mod-n"><span class="nn">{n}</span></div>
      <div class="mod-main">
        <h3 class="display mod-title">{t(title)}{g}</h3>
        <p class="mod-meta"><span class="chip">{t(who)}</span><span class="chip chip-o">{t(dur)}</span></p>
        <ul class="sq">{li}</ul>
      </div>
      <div class="mod-side"><div class="box"><h4>Остаётся у студии</h4><p>{t(res)}</p></div></div>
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

    css = CSS
    return PAGE.replace("__CSS__", css).replace("__LEAD__", t(HERO_LEAD)).replace("__NOTE__", t(HERO_NOTE)) \
        .replace("__GAINS__", gains).replace("__MODS__", mods).replace("__PRINC__", princ) \
        .replace("__RULES__", rules).replace("__NRULES__", str(len(DATA_RULES))) \
        .replace("__EXPS__", exps).replace("__TOC__", toc).replace("__ABOUT__", t(ABOUT)) \
        .replace("__PACKS__", packs).replace("__PNOTE__", t(PRICE_NOTE)).replace("__STEPS__", steps)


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
.tb-nav{ flex:1; display:flex; justify-content:flex-end; gap:16px; overflow-x:auto; scrollbar-width:none; }
.tb-nav::-webkit-scrollbar{ display:none; }
.tb-nav a{ font-size:12.5px; font-weight:700; text-decoration:none; color:var(--muted); white-space:nowrap; }
.tb-nav a:hover{ color:var(--ink); }
.tb-nav a.tb-cta{ color:var(--paper); background:var(--ink); padding:7px 12px; border-radius:999px; }
@media (max-width:700px){ .tb-nav a:not(.tb-cta){ display:none; } }
[id]{ scroll-margin-top:64px; }

/* шапка */
.head{ padding-block:22px 0; }
.brand{ grid-column:1/-1; font-size:clamp(40px, 11vw, 92px); padding-bottom:20px; }
.brand .g{ display:block; }
.head-text{ grid-column:span 4; padding:0 14px 18px 0; font-size:15px; line-height:1.32; font-weight:600; color:var(--ink); }
.head-text--2{ font-size:12.5px; font-weight:500; color:var(--muted); }
@media (min-width:900px){ .head-text{ grid-column:span 4; } .head-text--2{ grid-column:6 / span 3; padding-top:3px; } }
.kpis{ grid-column:1/-1; display:grid; grid-template-columns:repeat(2, minmax(0,1fr)); border-top:1.5px solid var(--ink); }
.kpi{ padding:12px 12px 14px 0; border-bottom:1px solid var(--grid); }
.kpi b{ display:block; font-size:clamp(28px, 7vw, 44px); font-weight:800; letter-spacing:-0.06em; line-height:.9; }
.kpi span{ display:block; margin-top:6px; font-size:12.5px; font-weight:600; color:var(--muted); line-height:1.15; }
@media (min-width:900px){ .kpis{ grid-template-columns:repeat(4, minmax(0,1fr)); } .kpi{ border-bottom:0; padding-block:16px 18px; } .kpi + .kpi{ border-left:1px solid var(--grid); padding-left:16px; } }

/* разделы */
.sec-head{ padding-block:22px 18px; border-top:3px solid var(--ink); }
.sec-title{ grid-column:span 4; font-size:clamp(32px, 8.4vw, 64px); padding-bottom:14px; }
.sec-note{ grid-column:span 4; }
@media (min-width:900px){ .sec-title{ grid-column:span 5; padding-bottom:0; } .sec-note{ grid-column:6 / span 3; padding-top:6px; } }
.wrap{ padding-block:18px 24px; }
.wrap > *{ grid-column:1/-1; }

/* что получит студия */
.tasks{ list-style:none; margin:0; padding:0; }
.tasks li{ display:grid; grid-template-columns:1fr; gap:4px; padding:14px 0; border-top:1px solid var(--grid); }
.tasks li:last-child{ border-bottom:1px solid var(--grid); }
.tk{ font-size:22px; font-weight:800; letter-spacing:-0.035em; line-height:1.05; }
.tz{ font-size:14.5px; font-weight:600; line-height:1.3; }
.td{ justify-self:start; margin-top:4px; padding:3px 9px 4px; border-radius:999px; background:var(--blush); font-size:12px; font-weight:700; line-height:1.15; }
@media (min-width:900px){ .tasks li{ grid-template-columns:2fr 4fr 2fr; align-items:baseline; gap:16px; } .tk{ font-size:26px; } .td{ justify-self:end; margin-top:0; text-align:right; } }

/* модули */
.mod-g{ padding-block:24px 26px; row-gap:16px; }
.mod-n{ grid-column:span 4; }
.nn{ font-size:56px; font-weight:800; letter-spacing:-0.07em; line-height:.8; }
.mod-main{ grid-column:span 4; display:flex; flex-direction:column; gap:14px; }
.mod-side{ grid-column:span 4; }
@media (min-width:900px){ .mod-n{ grid-column:span 1; } .mod-main{ grid-column:2 / span 4; padding-right:24px; } .mod-side{ grid-column:6 / span 3; } .nn{ font-size:72px; } }
.mod-title{ font-size:clamp(30px, 7.6vw, 48px); }
.mod-title .g{ display:block; margin-top:6px; font-size:.56em; letter-spacing:-0.035em; line-height:1; }
.mod-meta{ display:flex; flex-wrap:wrap; gap:6px; margin:0; }
.chip{ display:inline-block; padding:4px 10px 5px; border-radius:999px; background:var(--ink); color:var(--paper); font-size:12px; font-weight:700; line-height:1.1; }
.chip-o{ background:var(--powder); color:var(--ink); }
.sq{ list-style:none; margin:0; padding:0; display:flex; flex-direction:column; gap:8px; }
.sq li{ display:grid; grid-template-columns:16px minmax(0,1fr); gap:8px; font-size:14.5px; line-height:1.3; font-weight:500; }
.sq li::before{ content:''; width:10px; height:10px; border:1.5px solid var(--ink); margin-top:4px; }
.box{ padding:14px; border:1.5px solid var(--ink); background:rgba(246,244,240,.85); }
.box p{ margin:0; font-size:15px; line-height:1.3; font-weight:700; letter-spacing:-0.01em; }
.mod:nth-of-type(odd) .box{ background:var(--sand); }

/* принципы */
.prs{ display:grid; grid-template-columns:1fr; border-top:1.5px solid var(--ink); }
.pr{ padding:14px 0 16px; border-bottom:1px solid var(--grid); }
.pr small{ font-size:11px; font-weight:700; color:var(--gray); }
.pr b{ display:block; margin:6px 0 6px; font-size:21px; font-weight:800; letter-spacing:-0.035em; line-height:1.02; }
.pr p{ margin:0; font-size:13.5px; line-height:1.32; color:var(--muted); font-weight:500; }
@media (min-width:900px){ .prs{ grid-template-columns:repeat(4, minmax(0,1fr)); } .pr{ padding-right:18px; border-bottom:0; } .pr + .pr{ border-left:1px solid var(--grid); padding-left:16px; } }

/* данные: тёмная полоса */
.dark{ background:var(--midnight); color:var(--on-dark); border-bottom:0; }
.dk{ padding-block:26px 30px; row-gap:18px; }
.dk-k{ grid-column:span 4; }
.dk-k .small{ color:rgba(246,244,240,.75); }
.dk-mark{ display:block; font-size:clamp(64px, 18vw, 120px); font-weight:800; letter-spacing:-0.07em; line-height:.8; margin-top:10px; }
.dk-title{ grid-column:span 4; font-size:clamp(32px, 8.6vw, 58px); }
.dk-title .g{ color:var(--on-dark-2); }
.dk-list{ grid-column:span 4; list-style:none; margin:0; padding:0; counter-reset:r; }
.dk-list li{ counter-increment:r; display:grid; grid-template-columns:30px minmax(0,1fr); gap:10px; padding:11px 0; border-top:1px solid rgba(246,244,240,.18); font-size:15px; line-height:1.3; font-weight:600; }
.dk-list li::before{ content:counter(r); display:grid; place-items:center; width:24px; height:24px; border-radius:50%; background:var(--blush); color:var(--midnight); font-size:12px; font-weight:800; }
@media (min-width:900px){ .dk-k{ grid-column:span 2; } .dk-title{ grid-column:3 / span 6; } .dk-list{ grid-column:3 / span 6; } }

/* опыт */
.exps{ display:grid; gap:28px; }
.toc{ padding-top:22px; padding-bottom:22px; }
.toc-h{ margin:0 0 10px; font-size:10.5px; font-weight:700; letter-spacing:.08em; text-transform:uppercase; color:var(--gray); }
.toc-l{ list-style:none; margin:0; padding:0; display:grid; grid-template-columns:1fr; border-top:1.5px solid var(--ink); }
.toc-l a{ display:grid; grid-template-columns:34px 1fr; column-gap:8px; padding:10px 0; border-bottom:1px solid var(--grid); text-decoration:none; }
.toc-l a:hover b{ color:var(--azure); }
.toc-n{ font-size:11px; font-weight:700; color:var(--gray); padding-top:2px; }
.toc-l b{ font-size:15px; font-weight:800; letter-spacing:-0.02em; }
.toc-l a > span:last-child{ grid-column:2; font-size:12.5px; color:var(--muted); font-weight:500; }
@media (min-width:900px){ .toc-l{ grid-template-columns:1fr 1fr; column-gap:32px; } }
.exp{ display:grid; grid-template-columns:1fr; gap:18px; }
.exp-k{ margin:0 0 8px; font-size:10.5px; font-weight:700; letter-spacing:.08em; text-transform:uppercase; color:var(--gray); }
.exp h3{ margin:0; font-size:clamp(24px, 6vw, 34px); font-weight:800; letter-spacing:-0.04em; line-height:1; }
.tags{ display:flex; flex-wrap:wrap; gap:6px; list-style:none; margin:14px 0 0; padding:0; }
.tags li{ padding:4px 10px 5px; border-radius:999px; background:var(--powder); font-size:12.5px; font-weight:700; }
.about{ margin:22px 0 0; padding-top:14px; border-top:1px solid var(--grid); font-size:13.5px; line-height:1.35; font-weight:500; color:var(--muted); }
.note{ margin:14px 0 0; padding:10px 12px; border-left:3px solid var(--azure); background:rgba(26,130,255,.06); font-size:13.5px; line-height:1.35; font-weight:500; }
@media (min-width:900px){ .exp{ grid-template-columns:5fr 3fr; gap:32px; } }

/* варианты */
.pks{ display:grid; grid-template-columns:1fr; gap:12px; }
.pk{ display:flex; flex-direction:column; gap:10px; padding:16px; border:1.5px solid var(--ink); background:var(--paper); }
.pk-rec{ background:var(--cobalt); border-color:var(--cobalt); color:var(--on-dark); }
.pk-k{ display:flex; justify-content:space-between; align-items:center; margin:0; }
.pk-id{ display:grid; place-items:center; width:34px; height:34px; border-radius:50%; background:var(--ink); color:var(--paper); font-weight:800; font-size:16px; }
.pk-rec .pk-id{ background:var(--paper); color:var(--cobalt); }
.pk-tag{ padding:4px 10px 5px; border-radius:999px; background:var(--blush); color:var(--midnight); font-size:11.5px; font-weight:800; }
.pk h3{ margin:0; font-size:24px; font-weight:800; letter-spacing:-0.04em; line-height:1; }
.pk-price{ margin:0; font-size:clamp(34px, 9vw, 44px); font-weight:800; letter-spacing:-0.06em; line-height:.95; }
.pk-h{ margin:0; font-size:13px; font-weight:700; line-height:1.3; }
.pk-w{ margin:0; font-size:13.5px; font-weight:500; line-height:1.35; color:var(--muted); }
.pk-rec .pk-w{ color:rgba(246,244,240,.85); }
@media (min-width:900px){ .pks{ grid-template-columns:repeat(3, minmax(0,1fr)); } }

/* как начинаем */
.steps{ list-style:none; margin:0; padding:0; display:grid; grid-template-columns:1fr; border-top:1.5px solid var(--ink); }
.steps li{ display:grid; grid-template-columns:40px minmax(0,1fr); column-gap:10px; padding:14px 0; border-bottom:1px solid var(--grid); }
.st-n{ grid-row:span 2; font-size:30px; font-weight:800; letter-spacing:-0.06em; line-height:.9; }
.steps b{ font-size:19px; font-weight:800; letter-spacing:-0.03em; line-height:1.05; }
.steps p{ margin:4px 0 0; font-size:13.5px; line-height:1.32; color:var(--muted); font-weight:500; }
@media (min-width:900px){ .steps{ grid-template-columns:repeat(4, minmax(0,1fr)); } .steps li{ border-bottom:0; padding-right:16px; } .steps li + li{ border-left:1px solid var(--grid); padding-left:16px; } }

/* подвал */
.foot{ padding-block:22px 30px; row-gap:12px; }
.foot-a{ grid-column:span 4; }
.foot-a b{ display:block; font-size:clamp(26px, 7vw, 40px); font-weight:800; letter-spacing:-0.045em; line-height:1; }
.foot-a p{ margin:8px 0 0; font-size:13px; font-weight:600; color:var(--muted); }
.foot-b{ grid-column:span 4; display:flex; flex-wrap:wrap; gap:8px; align-items:flex-start; }
.btn{ display:inline-flex; align-items:center; height:42px; padding:0 18px; border-radius:999px; background:var(--ink); color:var(--paper); font-size:14px; font-weight:700; text-decoration:none; }
.btn-o{ background:none; color:var(--ink); border:1.5px solid var(--ink); }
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
<title>Duplex × AI2ARCH — обучение команды работе с ИИ</title>
<link rel="icon" type="image/x-icon" href="/favicon.ico">
<link rel="icon" type="image/png" sizes="32x32" href="/favicon-32x32.png">
<link rel="apple-touch-icon" sizes="180x180" href="/apple-touch-icon.png">
<link rel="stylesheet" href="/assets/fonts.css">
<style>__CSS__</style>
</head>
<body>
<div class="topbar">
  <a class="tb-brand" href="#top">Duplex × AI2ARCH</a>
  <nav class="tb-nav" aria-label="Разделы">
    <a href="#gains">Что получит студия</a><a href="#program">Программа</a><a href="#data">Данные</a><a href="#exp">Опыт</a><a class="tb-cta" href="#price">Варианты и стоимость</a>
  </nav>
</div>

<header class="band head" id="top">
  <div class="grid">
    <h1 class="display brand">Duplex × AI2ARCH <span class="g">Обучение команды работе с&nbsp;ИИ</span></h1>
    <p class="head-text">__LEAD__</p>
    <p class="head-text head-text--2">__NOTE__</p>
    <div class="kpis">
      <div class="kpi"><b>8</b><span>занятий онлайн, включая Старт</span></div>
      <div class="kpi"><b>5</b><span>ролей студии: от дизайнера до руководства</span></div>
      <div class="kpi"><b>≈19&nbsp;ч</b><span>практики на задачах студии</span></div>
      <div class="kpi"><b>3</b><span>варианта программы: от обзора до практикума</span></div>
    </div>
  </div>
</header>

<nav class="band toc" aria-label="Содержание"><div class="grid wrap">
  <h2 class="toc-h">Содержание</h2>
  <ol class="toc-l">__TOC__</ol>
</div></nav>

<section id="gains" aria-labelledby="gains-h">
  <div class="band sec-head"><div class="grid">
    <h2 class="display sec-title" id="gains-h">Что получит <span class="g">студия</span></h2>
    <p class="small sec-note"><b>По ролям.</b> Цветной плашкой отмечено то, что остаётся у&nbsp;команды и&nbsp;передаётся новым сотрудникам.</p>
  </div></div>
  <div class="band"><div class="grid wrap"><ul class="tasks">__GAINS__</ul></div></div>
</section>

<section id="program" aria-labelledby="program-h">
  <div class="band sec-head"><div class="grid">
    <h2 class="display sec-title" id="program-h">Программа <span class="g">по&nbsp;этапам работы студии</span></h2>
    <p class="small sec-note"><b>Онлайн, группами по&nbsp;ролям.</b> Порядок и&nbsp;состав модулей подстраиваем под студию, модули можно убрать или углубить.</p>
  </div></div>
__MODS__
</section>

<section id="how" aria-labelledby="how-h">
  <div class="band sec-head"><div class="grid">
    <h2 class="display sec-title" id="how-h">Как проходят <span class="g">занятия</span></h2>
    <p class="small sec-note">Показываю приём, команда сразу делает на&nbsp;своей задаче, вместе проверяем результат.</p>
  </div></div>
  <div class="band"><div class="grid wrap"><div class="prs">__PRINC__</div></div></div>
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
    <p class="small sec-note"><b>Онлайн, по&nbsp;конструктору ai2arch.ru/corp.</b> Модули и&nbsp;глубину можно собрать иначе.</p>
  </div></div>
  <div class="band"><div class="grid wrap">
    <div class="pks">__PACKS__</div>
    <p class="note">__PNOTE__</p>
  </div></div>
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
</body>
</html>
"""

SHELL = """<!DOCTYPE html>
<html lang="ru"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow, noarchive"><meta name="referrer" content="no-referrer"><meta name="theme-color" content="#F6F4F0">
<title>Duplex × AI2ARCH — обучение команды</title>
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
    <p class="k"><img src="/images/ai2arch-sign.png" alt="">Предложение для студии</p>
    <h1>Duplex × AI2ARCH <span class="g" id="g">Обучение команды</span></h1>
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
  /* пароль без учёта регистра и пробелов; «дюплекс» и «duplex» равнозначны */
  function norm(s){ return s.toLowerCase().replace(/\\s+/g,'').replace(/дюплекс/g,'duplex').replace(/н[еэ]в?ро/g,'neuro').replace(/неуро/g,'neuro'); }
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
    return re.sub(r'\s+', '', pw.lower()).replace('дюплекс', 'duplex').replace('неуро', 'neuro').replace('невро', 'neuro')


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
