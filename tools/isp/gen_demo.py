#!/usr/bin/env python3
"""Демо рабочей среды бюро для страницы ai2arch.ru/corp/sreda.

Берёт открытые (--plain) сборки пяти инструментов, заменяет пример объекта на вымышленный,
убирает упоминания бюро-заказчика и пишет страницы без пароля в corp/demo/<slug>.html.
Ключи браузерного хранилища получают префикс demo_, поэтому демо не смешивается с архивом рабочей среды.
Если в результате остаётся что-то из списка FORBIDDEN, сборка останавливается с ошибкой.

Запуск из корня репозитория:  python3 tools/isp/gen_demo.py"""
import json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
OUTDIR = os.path.join(ROOT, "corp", "demo")
SLUGS = ["tep", "sverka", "econ", "zapiska", "mini"]

# Вымышленный объект: жилой дом, две секции, 17 этажей. Расхождения ТЗ и ТЭП заложены специально, чтобы было что сверять.
TEP_EX = ("var EX={oName:'Демо: жилой дом, 2 секции, 17 этажей',oStage:'Стадия П, ТЭП предварительный',"
          "kNorm:'0,8',kMode:'max',resNorm:'30',tol:'5',mop1:'1498,60',mop2:'1606,60',\n"
          " tz_total:'18500',tp_total:'19960,40',tz_flats:'',tp_flats:'13842,10',tp_flats1:'14310,55',tp_office:'412,30',tp_mop:'3105,20',"
          "tp_plot:'4200',tp_foot:'1512,00',tp_floors:'17',tz_floors:'17',tp_height:'53,60',tp_sect:'2',tz_sect:'2',"
          "tz_cnt:'368',tp_cnt:'364',tz_c_s:'112',tz_c_1:'104',tz_c_2:'120',tz_c_3:'32',tp_c_s:'112',tp_c_1:'100',tp_c_2:'120',tp_c_3:'32'};")
ECON_EX = ("var EX={oName:'Условный пример: жилой дом со встроенными помещениями',oSrc:'[указать источник цен и себестоимости]',"
           "land:'450000000',des:'8',com:'3',tax:'0',tb:'30',ss:'6',sl:'30',rate:'18',\n"
           " sp_o:'7',sp_r:'0',sp_p:'-10',sc_o:'-3',sc_r:'0',sc_p:'10',sd_o:'-2',sd_r:'0',sd_p:'6',\n"
           " vn_A:'Базовый',va_A:'13840',vt_A:'19960',vp_A:'185000',vc_A:'68000',\n"
           " vn_B:'С увеличенной долей студий',va_B:'14250',vt_B:'20400',vp_B:'188000',vc_B:'70000',vn_C:'',va_C:'',vt_C:'',vp_C:'',vc_C:''};")

BANNER = ('<div style="background:#2B4FD8;color:#fff;font:600 13px/1.4 \'Inter\',system-ui,sans-serif;padding:9px 16px;'
          'display:flex;gap:6px 16px;flex-wrap:wrap;align-items:center;justify-content:space-between">'
          '<span>Демо на вымышленном объекте. Всё, что вы введёте, хранится только в этом браузере.</span>'
          '<a href="/corp/sreda" style="color:#fff;font-weight:800;text-decoration:underline">Рабочая среда бюро и цены →</a></div>')

FORBIDDEN = ["ИСП", "Луганск", "isp_", "/corp/isp", "/corp/extract", "22470", "15195", "15887", "3883,37", "1393,23",
             "61,35", "Пацев", "Фатальч"]


def sub1(s, old, new, label):
    """Заменить ровно одно вхождение; иначе остановиться, чтобы не собрать демо по устаревшему шаблону."""
    n = s.count(old)
    if n != 1:
        sys.exit("gen_demo: «%s» найдено %d раз вместо 1 (%s)" % (old[:60], n, label))
    return s.replace(old, new)


def block(s, start, end, new, label):
    i = s.find(start)
    j = s.find(end, i)
    if i < 0 or j < 0:
        sys.exit("gen_demo: не найден блок %s" % label)
    return s[:i] + new + s[j + len(end):]


def generic_prompts(s):
    """В банке промптов демо оставляем только общие промпты, без материалов занятий."""
    i = s.find("PROMPTS=")
    if i < 0:
        sys.exit("gen_demo: нет PROMPTS в мини-инструментах")
    arr, end = json.JSONDecoder().raw_decode(s, i + len("PROMPTS="))
    keep = [p for p in arr if " · " not in p.get("title", "")]
    if not keep:
        sys.exit("gen_demo: в банке промптов не осталось общих промптов")
    return s[:i] + "PROMPTS=" + json.dumps(keep, ensure_ascii=False) + s[end:]


def transform(slug, s):
    # заголовок вкладки браузера
    s = s.replace("Калькулятор ТЭП · ИСП</title>", "Калькулятор ТЭП · Демо рабочей среды бюро</title>")
    s = s.replace("· Рабочая среда ИСП</title>", "· Демо рабочей среды бюро</title>")
    # строка разделов: бренд, плашка, ссылки
    s = sub1(s, "<b>ИСП</b><small>Рабочая среда</small>", "<b>Демо</b><small>Рабочая среда бюро</small>", slug)
    s = sub1(s, "<small>Рабочая среда бюро</small></a>", '<small>Рабочая среда бюро</small><em class="env-beta" title="Демо на вымышленном объекте">демо</em></a>', slug)
    s = re.sub(r'<a class="env-t[^"]*" href="/corp/extract">[^<]*</a>', "", s)
    s = re.sub(r'(<a class="env-t[^"]*" href=")/corp/isp(">)Главная(</a>)', r"\1/corp/sreda#demo\2О среде\3", s)
    s = s.replace('href="/corp/isp"', 'href="/corp/sreda"')
    s = re.sub(r'(["\'])/corp/(tep|sverka|econ|zapiska|mini)\b', r"\1/corp/demo/\2", s)
    i = s.find("</nav>")
    if i < 0:
        sys.exit("gen_demo: нет строки разделов в %s" % slug)
    s = s[:i + 6] + BANNER + s[i + 6:]
    # пример объекта
    if slug == "tep":
        s = block(s, "var EX={", "};", TEP_EX, "EX калькулятора")
        s = sub1(s, "Сейчас открыт пример: ТЗ и ТЭП объекта ИСП (Луганск).", "Сейчас открыт пример: ТЗ и ТЭП вымышленного объекта.", slug)
        s = sub1(s, "пример: ТЗ и ТЭП объекта ИСП", "пример: вымышленный объект", slug)
    if slug == "econ":
        s = block(s, "var EX={", "};", ECON_EX, "EX экономики")
    if slug == "mini":
        s = generic_prompts(s)
    s = s.replace("Например, жилой дом, Луганск", "Например, жилой дом, 2 секции")
    # хранилище браузера: отдельные ключи для демо
    s = s.replace("'isp_", "'demo_").replace('"isp_', '"demo_')
    # остальные упоминания в комментариях и подписях
    s = s.replace("рабочей среды ИСП", "рабочей среды бюро").replace("ИСП", "бюро")
    bad = [w for w in FORBIDDEN if w in s]
    if bad:
        sys.exit("gen_demo: в %s остались запрещённые строки: %s" % (slug, ", ".join(bad)))
    return s


def main():
    os.makedirs(OUTDIR, exist_ok=True)
    for slug in SLUGS:
        r = subprocess.run([sys.executable, os.path.join(HERE, "gen_%s.py" % slug), "--plain"], cwd=ROOT,
                           capture_output=True, text=True)
        if r.returncode:
            sys.exit("gen_demo: ошибка сборки %s\n%s" % (slug, r.stderr))
        src = "/tmp/%s_plain.html" % slug
        s = transform(slug, open(src, encoding="utf-8").read())
        out = os.path.join(OUTDIR, slug + ".html")
        open(out, "w", encoding="utf-8").write(s)
        print("demo ->", os.path.relpath(out, ROOT), len(s))


if __name__ == "__main__":
    main()
