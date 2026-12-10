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
.t-how{margin:12px 0 4px}
.t-how>summary{display:inline-flex;align-items:center;gap:8px;height:34px;padding:0 14px;border:1px solid #c9c2b2;border-radius:8px;background:#fff;color:var(--ink);font:700 13px/1 var(--sans);cursor:pointer;list-style:none;transition:background .15s,color .15s,border-color .15s}
.t-how>summary::-webkit-details-marker{display:none}
.t-how>summary::before{content:"?";display:inline-grid;place-items:center;width:18px;height:18px;border-radius:50%%;background:var(--ink);color:var(--paper);font-size:11px;font-weight:800}
.t-how>summary:hover{background:var(--cobalt);border-color:var(--cobalt);color:#fff}
.t-how>summary:hover::before{background:#fff;color:var(--cobalt)}
.t-how>summary:focus-visible{outline:2px solid var(--cobalt);outline-offset:2px}
.t-how[open]>summary{background:var(--ink);border-color:var(--ink);color:var(--paper)}
.t-how[open]>summary::before{background:var(--paper);color:var(--ink)}
.t-how .hw{margin-top:10px;padding:16px 18px;background:#fff;border:1px solid #e4dfd2;border-radius:12px;max-width:76ch;font-size:13.5px;line-height:1.5}
.t-how .hw h3{margin:0 0 6px;font-size:14px;font-weight:800;letter-spacing:-.01em}
.t-how .hw p{margin:0 0 10px;color:var(--ink)}
.t-how .hw ul{margin:0 0 12px;padding-left:18px}
.t-how .hw li{margin:0 0 5px}
.t-how .hw .wh{margin:0 0 14px;padding:12px 14px;background:#FFFBE3;border:1px solid #eadf9c;border-radius:10px}
.t-how .hw .wh h3{margin-bottom:4px}
.t-how .hw .wh ul{margin:0;padding-left:18px}
.t-how .hw .wh li:last-child{margin-bottom:0}
@media print{.t-how{display:none!important}}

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


# Куда заполнять: короткая выжимка для каждой страницы, показывается первой в инструкции
WHERE = {
    "tep": ["Жёлтые поля — ваш ввод. Белые считаются сами, розовые показывают, на что смотреть.",
            "Таблица «Показатели»: в колонку «По ТЗ» вносите числа из задания на проектирование, в колонку «По ТЭП» — числа из ТЭП. Колонка Δ считается сама. Если показателя в ТЗ нет, колонку «По ТЗ» оставьте пустой: сравнение по нему пропустится.",
            "Название объекта и стадию вписывайте в блок «Объект» сверху, чтобы расчёт было легко найти в архиве.",
            "Блок «Нормы и допуски» — нормативы и допуск расхождения; предельные плотность и процент застройки берите из ГПЗУ.",
            "Подписи «По ТЗ / По ТЭП» остаются под верхней панелью при прокрутке, так что всегда видно, какая колонка какая."],
    "sverka": ["Блок «Документы»: слева поле ТЗ, справа поле ТЭП. Вставьте в них текст или загрузите файл кнопкой «Загрузить файл» (txt, docx). Из PDF скопируйте текст и вставьте.",
               "Блок «Разметка показателей»: колонки «По ТЗ» и «По ТЭП». Под каждым полем появятся кнопки с найденными числами: нажмите нужное, и оно запишется в поле. Если подходящего числа нет, впишите его сами.",
               "Блок «Нормы»: норма коэффициента эффективности, обеспеченность, предельные плотность и процент застройки. Страница находит их сама, проверьте и поправьте.",
               "Когда всё выбрано, нажмите «В калькулятор»: данные попадут в архив калькулятора ТЭП."],
    "econ": ["Жёлтые поля — ваш ввод. Белые считаются сами, розовые — убыток или проект не окупается.",
             "Блок «Объект и варианты»: название, источник цен и себестоимости, затем до трёх вариантов (А, Б, В) по столбцам: продаваемая и общая площадь, цена продажи и себестоимость за м². Пустой вариант не считается.",
             "Блок «Параметры проекта»: земля, сроки, ставка дисконтирования. Блок «Сценарии»: сдвиги цены, себестоимости и сроков для оптимистичного и пессимистичного сценариев.",
             "Блоки «Результат» и «Текст для заказчика» считаются сами. Источник цен, который вы вписали сверху, попадёт в текст."],
    "zapiska": ["Сверху выберите шаблон по типу объекта и расчёт из архива калькулятора: числа подставятся сами.",
                "Блок «Данные»: здесь можно поправить любое число руками или вписать недостающее. Расчётные значения (процент застройки, плотность, коэффициент эффективности) считаются сами, но их можно перебить.",
                "Места, где данных нет, в тексте помечены [ЗАПОЛНИТЬ: …]. Вносите их в готовый текст последним шагом, после правки данных."],
    "mini": ["Четыре вкладки сверху: «Баланс квартир», «Замечания экспертизы», «Чек-лист АР», «Банк промптов».",
             "Баланс квартир: по каждому типу вводите число квартир и общую площадь. Целевую долю в процентах берите из ТЗ, поле можно оставить пустым.",
             "Замечания экспертизы: каждое замечание — отдельная строка (раздел, замечание, ответ, ответственный, срок, статус).",
             "Чек-лист АР: отмечайте пункты галочками. Банк промптов: ищите нужный запрос и копируйте кнопкой, свой можно добавить."],
    "extract": ["Шаг 1. Нажмите «Копировать запрос для ТЭП» или «для ТЗ или ГПЗУ» и вставьте его в ИИ-чат вместе с документом.",
                "Шаг 2. Ответ чата целиком вставьте в большое поле «Ответ чата» на этой странице. ТЭП и ТЗ можно вставлять по очереди.",
                "Шаг 3. Проверьте найденные числа по фрагментам документа под полями и нажмите «В калькулятор»."],
}


def howto(slug):
    """Кнопка «Инструкция» под заголовком страницы инструмента: куда заполнять и как это работает (описание из главной среды)."""
    import gen_isp
    ids = {"tep": "t-calc", "sverka": "t-sverka", "econ": "t-econ", "zapiska": "t-zapiska", "mini": "t-mini", "extract": "t-extract"}
    card = next((c for c in gen_isp.TOOLS if c["id"] == ids.get(slug)), None)
    if not card:
        return ""
    t = gen_isp.t
    wh = "".join("<li>%s</li>" % t(x) for x in WHERE.get(slug, []))
    items = "".join("<li>%s</li>" % t(x) for x in card["items"] if not x.startswith("Следующая итерация"))
    return ('<details class="t-how"><summary>Инструкция</summary><div class="hw">'
            + ('<div class="wh"><h3>Куда заполнять</h3><ul>%s</ul></div>' % wh if wh else "")
            + '<h3>Как это работает</h3><p>%s</p><ul>%s</ul></div></details>' % (t(card["lead"]), items))


def wrap(active, body):
    """Страница инструмента: только верхняя строка среды, без бокового меню (решение 10.12.2026)."""
    h = howto(active)
    if h and "</h1>" in body:
        i = body.index("</h1>") + 5
        body = body[:i] + h + body[i:]
    return body


def bar(active):
    """Строка разделов среды. active — slug текущей страницы."""
    tabs = []
    for i, (slug, name) in enumerate(SECTIONS):
        if i == 1:
            tabs.append('<span class="env-s" aria-hidden="true"></span>')
        on = ' on" aria-current="page' if slug == active else ""
        tabs.append('<a class="env-t%s" href="/corp/%s">%s</a>' % (on, slug, name))
    return ('<nav class="env" id="env" aria-label="Разделы рабочей среды ИСП">'
            +
            '<a class="env-b" href="/corp/isp"><img src="/images/ai2arch-sign.png" alt="" width="22" height="22">'
            '<b>ИСП</b><small>Рабочая среда</small><em class="env-beta" title="Бета-версия: инструмент в тестировании">бета</em></a>' + "".join(tabs) + '</nav>'
            '<script>(function(){var n=document.getElementById("env"),a=n&&n.querySelector("a.on");'
            'var g=n&&n.querySelector(".env-burger");if(a&&a.offsetLeft+a.offsetWidth>n.clientWidth)n.scrollLeft=a.offsetLeft-(g&&g.offsetWidth?g.offsetWidth+16:80);})();</script>')


def tiles():
    """Плитки-ссылки на инструменты для раздела «Инструменты бюро» на главной странице среды."""
    return ('<div class="band"><div class="grid wrap"><nav class="tl-tiles" aria-label="Инструменты бюро">' + "".join(
        '<a class="tl-tile" href="/corp/%s"><b>%s</b><span>%s</span><i>Открыть →</i></a>' % (s, n, d) for s, n, d in TILES)
        + '</nav></div></div>')
