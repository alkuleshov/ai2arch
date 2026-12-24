# -*- coding: utf-8 -*-
"""Рабочая среда ИСП: одно меню разделов для главной страницы среды (corp/isp) и всех инструментов (corp/<slug>).
Верхняя строка (тёмная) — разделы среды, одинаковая на всех страницах. Под ней — кнопки конкретной страницы
(в инструментах: сохранить, пример, загрузить; на главной: содержание). Используется gen_isp.py, gen_tep.py и tools_common.py."""

import re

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
.t-bar .how-btn{margin-left:auto;display:inline-flex;align-items:center;gap:6px}
.t-bar .how-btn i{display:inline-grid;place-items:center;width:16px;height:16px;border-radius:50%%;background:var(--ink);color:var(--paper);font:800 10.5px/1 var(--sans);font-style:normal}
@media (max-width:700px){.t-bar .how-btn{order:-1;margin-left:0;padding:0 8px}.t-bar .how-btn .how-t{display:none}}
.t-bar .how-btn:hover i{background:#fff;color:var(--cobalt)}
dialog.how-d{width:min(440px,calc(100vw - 28px));max-height:calc(100vh - 60px);margin:auto;padding:0;border:0;border-radius:14px;background:#fff;color:var(--ink);box-shadow:0 18px 60px rgba(10,15,26,.28);font:400 13.5px/1.5 var(--sans)}
dialog.how-d::backdrop{background:rgba(10,15,26,.42)}
.how-d .hd{display:flex;align-items:center;justify-content:space-between;gap:12px;padding:14px 16px 10px;border-bottom:1px solid #eee9dc}
.how-d .hd b{font-size:14px;font-weight:800;letter-spacing:-.01em}
.how-d .hd button{flex:none;width:30px;height:30px;border:1px solid #c9c2b2;border-radius:8px;background:#fff;color:var(--ink);font:600 16px/1 var(--sans);cursor:pointer}
.how-d .hd button:hover{background:var(--ink);border-color:var(--ink);color:var(--paper)}
.how-d ol{margin:0;padding:12px 18px 16px 36px;overflow:auto}
.how-d li{margin:0 0 7px}
.how-d li:last-child{margin:0}
@media print{.how-btn,.how-d{display:none!important}}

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
    "tep": ["Жёлтые поля — ваш ввод, белые считаются сами, розовые — на что смотреть.",
            "В «Показатели» числа из задания вносите в колонку «По ТЗ», числа из ТЭП — в «По ТЭП». Разница считается сама. Нет показателя в ТЗ — оставьте поле пустым.",
            "Название и стадию объекта впишите в блок «Объект»: так расчёт легко найти в архиве.",
            "Предельные плотность и процент застройки берите из ГПЗУ и вносите в «Нормы и допуски».",
            "«Сохранить» кладёт расчёт в архив этого браузера, для общей папки есть выгрузка в файл."],
    "sverka": ["В «Документы» вставьте текст ТЗ слева и ТЭП справа или загрузите файл (txt, docx). Из PDF скопируйте текст.",
               "В «Разметке показателей» под каждым полем появятся найденные числа: нажмите нужное, оно запишется в поле. Нет подходящего — впишите сами.",
               "Нормы страница находит сама: проверьте и поправьте.",
               "«В калькулятор» отправляет данные в архив калькулятора ТЭП."],
    "econ": ["Жёлтые поля — ваш ввод, белые считаются сами, розовые — убыток или не окупается.",
             "В «Объект и варианты» вносите до трёх вариантов (А, Б, В): площади, цену продажи и себестоимость за м². Пустой вариант не считается.",
             "В «Параметры проекта» — земля, сроки, ставка дисконтирования. В «Сценарии» — сдвиги цены, себестоимости и сроков.",
             "Источник цен впишите сверху: он попадёт в текст для заказчика. Результат и текст считаются сами."],
    "zapiska": ["Это записка раздела 3 «Объемно-планировочные и архитектурные решения» по аналогу бюро: структура и подпункты а)–з(2)) пункта 13 постановления № 87.",
                "Сверху выберите расчёт из архива калькулятора: этажность, площади, квартиры подставятся сами.",
                "Раскройте группы полей и заполните отмеченные звёздочкой; остальные поля добавляют в текст предложения. Составы стен, кровли и окон вставьте из карточки согласования материалов. Если нужного варианта нет в списке, выберите «свой вариант» и впишите текст. Квартиры по типам можно взять из баланса квартир. Если в объекте несколько секций разной этажности, в группе «Таблица ТЭП» отметьте «Колонки секций», выберите число секций и впишите этажность и высоту каждой секции: в тексте появится описание секций, в ТЭП — диапазон и значения по секциям, а проверка по ГПЗУ пойдёт по самой высокой секции. Для общего стилобата отметьте «Здание со стилобатной частью» и укажите число уровней. Для кровли есть вариант «несколько типов кровли», для отделки квартир — «свой вариант» (например, стройвариант с уточнениями), а другие зоны с особыми условиями (подтопление, кладбище и т. д.) вписываются списком в конце группы про участок. В таблице ТЭП есть поля «Количество помещений в здании / секции» «Количество работников» и «Площадь офисов / коммерции». Для зданий со стилобатом отметьте «Здание со стилобатной частью»: в таблице ТЭП появятся строки про стилобат (застройка, эксплуатируемая кровля, МОП, кладовые, автостоянка, офисы, машино-места), без отметки их нет. Если нужны значения по секциям, отметьте «Показатели по секциям», выберите число секций и впишите значения в таблицу: в ТЭП появятся колонки секций, а без отметки (секция одна) их нет.",
                "«Другая редакция» меняет формулировки всей записки, ↻ у подпункта — только его. Факты берутся только из полей.",
                "«Скачать для Word» даёт файл с таблицами; жёлтые пометки — заполнить, красные — проверить."],
    "mini": ["Вкладки сверху: баланс квартир, замечания экспертизы, чек-лист АР, банк промптов.",
             "Баланс, «Проверить квартирографию»: по каждому типу вводите число квартир и среднюю площадь одной квартиры (студии 29 м²). Доли и площадь считаются сами, цель в процентах — из ТЗ.",
             "Баланс, «Подобрать по структуре»: задайте проценты по типам и общее число квартир или площадь квартир, получите штуки. Типы добавляются и удаляются под таблицей; если сумма процентов не 100, нажмите «Нормализовать». Если в ТЗ площадь типа дана диапазоном, впишите «от» и «до»: результат покажется и по средним, и как «от–до». Колонка «Группа» объединяет типы (например, студии и однокомнатные), доля группы проверяется отдельно.",
             "Замечания: одна строка — одно замечание, выгрузка в CSV.",
             "Банк промптов: найдите запрос и скопируйте кнопкой."],
    "extract": ["Нажмите «Копировать запрос для ТЭП» или «для ТЗ или ГПЗУ» и вставьте его в ИИ-чат вместе с документом.",
                "Ответ чата целиком вставьте в поле «Ответ чата». ТЭП и ТЗ можно по очереди.",
                "Проверьте числа по фрагментам документа и нажмите «В калькулятор»."],
}
NAMES = {"tep": "Калькулятор ТЭП", "sverka": "Сверка ТЗ и ТЭП", "econ": "Экономика", "zapiska": "Записка", "mini": "Мини-инструменты", "extract": "Данные из PDF"}


HOW_JS = ('<script>(function(){var d=document.getElementById("howD"),b=document.getElementById("howB");if(!d||!b)return;'
          'b.addEventListener("click",function(){if(d.showModal)d.showModal();else d.setAttribute("open","");});'
          'd.querySelector(".hd button").addEventListener("click",function(){d.close();});'
          'd.addEventListener("click",function(e){if(e.target===d)d.close();});})();</script>')


def howto(slug):
    """Окно «Как заполнять»: (кнопка для панели, разметка окна) или None."""
    import gen_isp
    wh = WHERE.get(slug)
    if not wh:
        return None
    t = gen_isp.t
    btn = '<button type="button" class="how-btn" id="howB" aria-haspopup="dialog" aria-label="Инструкция" title="Инструкция"><i>?</i><span class="how-t">Инструкция</span></button>'
    dlg = ('<dialog class="how-d" id="howD" aria-label="Как заполнять"><div class="hd"><b>Как заполнять · %s</b>'
           '<button type="button" aria-label="Закрыть">×</button></div><ol>%s</ol></dialog>'
           % (NAMES.get(slug, ""), "".join("<li>%s</li>" % t(x) for x in wh)))
    return btn, dlg


def wrap(active, body):
    """Страница инструмента: только верхняя строка среды, без бокового меню (решение 10.12.2026)."""
    h = howto(active)
    if h:
        btn, dlg = h
        i = body.find('<div class="t-bar"')
        if i >= 0:
            depth, j = 0, i
            for m in re.finditer(r"<div\b|</div>", body[i:]):
                depth += 1 if m.group().startswith("<div") else -1
                if depth == 0:
                    j = i + m.start()
                    break
            body = body[:j] + btn + body[j:]
            body += dlg + HOW_JS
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
            '<b>ИСП</b><small>Рабочая среда</small></a>' + "".join(tabs) + '</nav>'
            '<script>(function(){var n=document.getElementById("env"),a=n&&n.querySelector("a.on");'
            'var g=n&&n.querySelector(".env-burger");if(a&&a.offsetLeft+a.offsetWidth>n.clientWidth)n.scrollLeft=a.offsetLeft-(g&&g.offsetWidth?g.offsetWidth+16:80);})();</script>')


def tiles():
    """Плитки-ссылки на инструменты для раздела «Инструменты бюро» на главной странице среды."""
    return ('<div class="band"><div class="grid wrap"><nav class="tl-tiles" aria-label="Инструменты бюро">' + "".join(
        '<a class="tl-tile" href="/corp/%s"><b>%s</b><span>%s</span><i>Открыть →</i></a>' % (s, n, d) for s, n, d in TILES)
        + '</nav></div></div>')
