# -*- coding: utf-8 -*-
"""Рабочая среда ИСП: одно меню разделов для главной страницы среды (corp/isp) и всех инструментов (corp/<slug>).
Верхняя строка (тёмная) — разделы среды, одинаковая на всех страницах. Под ней — кнопки конкретной страницы
(в инструментах: сохранить, пример, загрузить; на главной: содержание). Используется gen_isp.py, gen_tep.py и tools_common.py."""

ENV_H = 46  # высота строки разделов, px

# slug -> подпись в меню. "isp" — главная страница среды (бывшее методическое пособие)
SECTIONS = [
    ("isp", "Главная"),
    ("tep", "Калькулятор ТЭП"),
    ("sverka", "Сверка ТЗ и ТЭП"),
    ("econ", "Экономика"),
    ("zapiska", "Записка"),
    ("mini", "Мини-инструменты"),
    ("extract", "Данные из PDF"),
]

# Плитки инструментов для главной страницы: slug, название, одна строка, что делает
TILES = [
    ("tep", "Калькулятор ТЭП", "Показатели объекта, сверка с ТЗ, коэффициент эффективности, архив расчётов."),
    ("sverka", "Сверка ТЗ и ТЭП", "Загрузка ТЗ и ТЭП, числа из документа в поля калькулятора."),
    ("econ", "Экономика", "Три сценария, сравнение вариантов, готовый текст для заказчика."),
    ("zapiska", "Пояснительная записка", "Шаблон по типу объекта, данные из калькулятора, пометки где пусто."),
    ("mini", "Мини-инструменты", "Баланс квартир, замечания экспертизы, чек-лист АР, банк промптов."),
    ("extract", "Данные из PDF", "Сканы БТИ, ТЭП и ПЗЗ локально, без выхода данных за пределы РФ."),
]

CSS = """
.env{position:sticky;top:0;z-index:70;height:%(h)dpx;display:flex;align-items:center;gap:2px;padding:0 16px;background:#0A0F1A;color:#F6F4F0;overflow-x:auto;overflow-y:hidden;scrollbar-width:none;font-family:var(--sans,"Inter",system-ui,-apple-system,"Segoe UI",Roboto,sans-serif);-webkit-font-smoothing:antialiased}
.env::-webkit-scrollbar{display:none}
.env-b{flex:none;display:flex;align-items:center;gap:9px;margin-right:14px;color:#F6F4F0;text-decoration:none;white-space:nowrap}
.env-b img{display:block;width:22px;height:22px}
.env-b b{font-size:14px;font-weight:800;letter-spacing:-.03em}
.env-b small{font-size:12px;font-weight:600;color:rgba(246,244,240,.6)}
.env-beta{flex:none;margin-left:2px;padding:2px 7px;border-radius:999px;background:#1A82FF;color:#fff;font-style:normal;font-size:10px;font-weight:800;letter-spacing:.06em;text-transform:uppercase;line-height:1.4}
.env-s{flex:none;width:1px;height:20px;margin:0 8px;background:rgba(246,244,240,.25)}
.env a.env-t{flex:none;height:32px;display:inline-flex;align-items:center;padding:0 12px;border-radius:8px;color:rgba(246,244,240,.82);text-decoration:none;font-size:13px;font-weight:600;letter-spacing:-.01em;white-space:nowrap;transition:background .15s,color .15s}
.env a.env-t:hover{background:rgba(246,244,240,.12);color:#fff}
.env a.env-t.on{background:#F6F4F0;color:#0A0F1A}
.env a.env-t:focus-visible{outline:2px solid #1A82FF;outline-offset:2px}
@media(max-width:700px){.env{padding:0 10px}.env-b{margin-right:8px}.env-b small{display:none}}
@media print{.env{display:none!important}}
""" % {"h": ENV_H}

# Добавка для страниц инструментов: строка кнопок страницы прилипает под строкой разделов
CSS_TOOLS = """
.t-bar{top:%(h)dpx;z-index:60}
.t-bar .t-tabs{display:flex;gap:6px;margin:0;flex-wrap:nowrap}
.t-bar .t-tabs button.on{background:var(--ink);border-color:var(--ink);color:var(--paper)}
.topbar{display:none}
[id]{scroll-margin-top:%(m1)dpx}
@media (max-width:1099px){.side{top:%(h)dpx;z-index:65}.scrim{z-index:64}}
@media (min-width:1100px){.side{top:%(h)dpx;height:calc(100vh - %(h)dpx)}[id]{scroll-margin-top:%(m3)dpx}}
.env-burger{display:none;flex:none;position:sticky;left:0;z-index:3;align-items:center;gap:8px;height:32px;margin:0 8px 0 0;padding:0 12px 0 10px;border:0;border-radius:8px;background:#F6F4F0;color:#0A0F1A;font:700 12.5px/1 var(--sans,"Inter",system-ui,sans-serif);cursor:pointer}
.env-burger svg{width:14px;height:14px}
@media (max-width:1099px){.env-burger{display:inline-flex}}
/* подписи колонок ТЗ / ТЭП остаются на виду при прокрутке длинной таблицы */
.t-hd{position:sticky;top:%(sk)dpx;z-index:45;background:#fff;padding-top:8px;margin-top:0}
@media (max-width:640px){
 .t-hd{display:grid!important;grid-template-columns:minmax(0,1fr) minmax(0,1fr) 64px!important}
 .t-hd span:first-child{display:none}
 .t-hd.c2{grid-template-columns:minmax(0,1fr) minmax(0,1fr)!important}
 .t-r.w3{grid-template-columns:minmax(0,1fr) minmax(0,1fr);row-gap:4px}
 .t-r.w3>label{grid-column:1/-1}
}
@media print{.side,.scrim,.env-burger{display:none!important}.app{display:block!important}}
""" % {"h": ENV_H, "m1": 54 + ENV_H + 12, "m3": ENV_H + 66, "sk": ENV_H + 49}

# Добавка для главной страницы среды: её закреплённые части уходят под строку разделов
CSS_HOME = """
.topbar{top:%(h)dpx}
[id]{scroll-margin-top:%(m1)dpx}
@media (max-width:1099px){.side{top:%(h)dpx;z-index:65}.scrim{z-index:64}}
@media (min-width:1100px){.side{top:%(h)dpx;height:calc(100vh - %(h)dpx)}[id]{scroll-margin-top:%(m2)dpx}}
.tl-tiles{grid-column:1/-1;display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px;margin:0}
.tl-tile{display:flex;flex-direction:column;gap:6px;padding:16px 18px;border:1.5px solid var(--ink);border-radius:12px;background:#fff;color:var(--ink);text-decoration:none;transition:background .15s,color .15s,transform .15s}
.tl-tile b{font-size:17px;font-weight:800;letter-spacing:-.03em}
.tl-tile span{font-size:13px;line-height:1.4;color:var(--muted)}
.tl-tile i{margin-top:auto;padding-top:6px;font-style:normal;font-size:12.5px;font-weight:700}
.tl-tile:hover{background:var(--ink);color:var(--paper);transform:translateY(-1px)}
.tl-tile:hover span{color:rgba(246,244,240,.75)}
@media (max-width:900px){.tl-tiles{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media (max-width:560px){.tl-tiles{grid-template-columns:1fr}}
""" % {"h": ENV_H, "m1": 66 + ENV_H, "m2": 12 + ENV_H}


BURGER = ('<button class="env-burger" type="button" aria-controls="side" aria-expanded="false">'
          '<svg viewBox="0 0 14 14" aria-hidden="true"><path d="M1 3h12M1 7h12M1 11h12" stroke="currentColor" stroke-width="2"/></svg>Содержание</button>')

BURGER_JS = ('<script>(function(){var b=document.querySelector(".env-burger");if(!b)return;var d=document.body;'
             'function o(v){d.classList.toggle("nav-open",v);b.setAttribute("aria-expanded",v?"true":"false");}'
             'b.addEventListener("click",function(){o(!d.classList.contains("nav-open"));});'
             'var c=document.querySelector(".sd-close");if(c)c.addEventListener("click",function(){o(false);});'
             'var s=document.querySelector(".scrim");if(s)s.addEventListener("click",function(){o(false);});'
             'document.addEventListener("keydown",function(e){if(e.key==="Escape")o(false);});})();</script>')


def wrap(active, body):
    """Страница инструмента в раме главной: то же боковое меню (содержание среды и инструменты), контент справа."""
    import gen_isp
    return ('<div class="app">' + gen_isp.side_aside("/corp/isp", active) + '<div class="main">' + body + '</div></div>'
            '<div class="scrim" aria-hidden="true"></div>' + BURGER_JS)


def bar(active):
    """Строка разделов среды. active — slug текущей страницы."""
    tabs = []
    for i, (slug, name) in enumerate(SECTIONS):
        if i == 1:
            tabs.append('<span class="env-s" aria-hidden="true"></span>')
        on = ' on" aria-current="page' if slug == active else ""
        tabs.append('<a class="env-t%s" href="/corp/%s">%s</a>' % (on, slug, name))
    return ('<nav class="env" id="env" aria-label="Разделы рабочей среды ИСП">'
            + (BURGER if active != "isp" else "") +
            '<a class="env-b" href="/corp/isp"><img src="/images/ai2arch-sign.png" alt="" width="22" height="22">'
            '<b>ИСП</b><small>Рабочая среда</small><em class="env-beta" title="Бета-версия: инструмент в тестировании">бета</em></a>' + "".join(tabs) + '</nav>'
            '<script>(function(){var n=document.getElementById("env"),a=n&&n.querySelector("a.on");'
            'var g=n&&n.querySelector(".env-burger");if(a&&a.offsetLeft+a.offsetWidth>n.clientWidth)n.scrollLeft=a.offsetLeft-(g&&g.offsetWidth?g.offsetWidth+16:80);})();</script>')


def tiles():
    """Плитки-ссылки на инструменты для раздела «Инструменты бюро» на главной странице среды."""
    return ('<div class="band"><div class="grid wrap"><nav class="tl-tiles" aria-label="Инструменты бюро">' + "".join(
        '<a class="tl-tile" href="/corp/%s"><b>%s</b><span>%s</span><i>Открыть →</i></a>' % (s, n, d) for s, n, d in TILES)
        + '</nav></div></div>')
