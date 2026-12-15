"""Наборы файлов к занятиям ИСП 14 и 16 декабря → corp/kit/nabor-14-12.zip, corp/kit/nabor-16-12.zip.

Запросы берутся из сценариев tools/isp/private/mon.md и wed16.md (в git не попадают):
блок «**Запрос ID · Название**» и следующий за ним блок кода. В наборах только учебные
и обезличенные данные: без заказчика, без адреса, без названия бюро в именах файлов.
"""
import io, os, re, sys, zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "..", "corp", "kit")
PRIV = os.path.join(HERE, "private")
BOM = "﻿"
FORBID = ("Луганск", "Базарн", "Суворов", "Фатальчук", "Пацев")


ORDER = ["У", "К", "П", "Т", "Н", "Ч", "А", "Г", "КВ", "МБ", "Е", "Р", "АГ", "Б"]


def _key(item):
    m = re.match(r"([^\d]+)(\d+)", item[0])
    return (ORDER.index(m.group(1)) if m and m.group(1) in ORDER else 99, int(m.group(2)) if m else 0)


def prompts(md):
    out = []
    for m in re.finditer(r"\*\*Запрос ([^\s·*]+) · ([^*]+)\*\*\s*\n+```\n(.*?)\n```", md, re.S):
        out.append((m.group(1), m.group(2).strip(), m.group(3).strip()))
    seen, uniq = set(), []
    for it in out:
        if it[0] not in seen:
            seen.add(it[0]); uniq.append(it)
    return sorted(uniq, key=_key)


def prompts_txt(title, items):
    lines = [title, "", "Копируйте текст между строками «-----». Квадратные скобки заменяйте своими данными.", ""]
    for pid, name, body in items:
        lines += ["=" * 60, "Запрос %s · %s" % (pid, name), "-----", body, "-----", ""]
    return "\r\n".join(lines) + "\r\n"


def fence_after(md, heading):
    m = re.search(re.escape(heading) + r".*?\n```\n(.*?)\n```", md, re.S)
    return m.group(1).strip() + "\n" if m else None


def dxf_contour():
    import ezdxf
    doc = ezdxf.new("R2010", setup=True)
    doc.units = ezdxf.units.M
    doc.layers.add("KONTUR", color=7)
    doc.layers.add("YADRO", color=1)
    doc.layers.add("PODPISI", color=8)
    msp = doc.modelspace()
    W, D = 45.0, 13.4
    cw, cd = 7.0, 5.9
    x0 = (W - cw) / 2
    msp.add_lwpolyline([(0, 0), (W, 0), (W, D), (0, D)], close=True, dxfattribs={"layer": "KONTUR"})
    msp.add_lwpolyline([(x0, D - cd), (x0 + cw, D - cd), (x0 + cw, D), (x0, D)], close=True, dxfattribs={"layer": "YADRO"})
    msp.add_text("YADRO (lifty, lestnica, lift. holl) 7,0 x 5,9", height=0.35,
                 dxfattribs={"layer": "PODPISI"}).set_placement((x0 + 0.2, D - cd / 2))
    msp.add_text("SEVER", height=0.5, dxfattribs={"layer": "PODPISI"}).set_placement((W / 2 - 0.8, D + 0.8))
    msp.add_text("Uchebnyy kontur tipovogo etazha sekcii 45,0 x 13,4 m. Ne chertezh ob'ekta.", height=0.35,
                 dxfattribs={"layer": "PODPISI"}).set_placement((0, -1.0))
    buf = io.StringIO()
    doc.write(buf)
    return buf.getvalue()


TEP_CSV = BOM + "\r\n".join([
    "показатель;значение;единица",
    "Площадь участка;3750;м²",
    "Площадь застройки;1393,23;м²",
    "Общая площадь здания;22470,18;м²",
    "Приведённая площадь квартир;15195,41;м²",
    "Площадь встроенных офисов;366,96;м²",
    "Площадь мест общего пользования;3883,37;м²",
    "Этажность;19;эт.",
    "Количество секций;2;шт.",
    "Высота здания (архитектурная);61,35;м",
    "Количество квартир;216;шт.",
    "Пожарно-техническая высота;;м",
    "Количество машино-мест;;шт.",
]) + "\r\n"

TZ_TXT = "\r\n".join([
    "Выдержка из задания на проектирование (учебная, кратко, без данных заказчика)",
    "",
    "1. Объект: многоэтажный жилой дом со встроенными помещениями общественно-делового назначения, 2 секции, стадия П.",
    "2. Общая площадь здания — 19 700 м².",
    "3. Количество квартир — 432, в том числе: студии — 144, однокомнатные — 72, евро-двухкомнатные — 216.",
    "4. Коэффициент эффективности = (общая приведённая площадь квартир + площадь нежилых помещений коммерческого назначения) / сумма площадей всех помещений дома. Коэффициент не должен превышать 0,8.",
    "5. Пожарная безопасность — в соответствии с СП 2.13130.2012.",
    "6. Машино-места и площадки — по действующим нормативам, в границах участка.",
]) + "\r\n"


def check_list():
    sys.path.insert(0, HERE)
    import gen_mini
    lines = ["Базовый чек-лист проверки раздела АР (из рабочей среды бюро, «Мини-инструменты» → «Чек-лист АР»).",
             "Нормативные значения не приводятся: берутся из действующих редакций СП.", ""]
    for grp, items in gen_mini.CHECK:
        lines.append(grp)
        lines += ["- " + x for x in items]
        lines.append("")
    return "\r\n".join(lines) + "\r\n"


def normy(md):
    m = re.search(r"### Список сводов для (?:базы норм|проекта «Нормы ИСП»).*?\n(.*?)\n### ", md, re.S)
    return ("Список сводов для проекта «Нормы» в ChatGPT\r\n\r\n" + m.group(1).strip().replace("\n", "\r\n") + "\r\n") if m else None


def write_zip(name, files):
    os.makedirs(OUT, exist_ok=True)
    for fn, data in files.items():
        for w in FORBID:
            assert w not in data, (fn, w)
    path = os.path.join(OUT, name)
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for fn, data in files.items():
            zi = zipfile.ZipInfo(fn, date_time=(2026, 12, 12, 0, 0, 0))
            zi.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(zi, data.encode("utf-8"))
    print("ok", path, os.path.getsize(path), sorted(files))


def main():
    mon = open(os.path.join(PRIV, "mon.md"), encoding="utf-8").read()
    wed = open(os.path.join(PRIV, "wed16.md"), encoding="utf-8").read()
    pm, pw = prompts(mon), prompts(wed)
    files = {
        "teap_obekt.csv": TEP_CSV,
        "tz_vyderzhka.txt": TZ_TXT,
        "kontur_etazha.dxf": dxf_contour(),
        "usloviya.md": fence_after(mon, "### Условия раскладки"),
        "mebel.md": fence_after(mon, "### Словарь мебели"),
        "instrukciya_proekta_normy.txt": fence_after(mon, "### Инструкция проекта"),
        "normy_spisok.txt": normy(mon),
        "chek_list_AR.txt": check_list(),
        "ZAPROSY_14_12.txt": prompts_txt("Запросы занятия 14 декабря: Codex, презентации, тексты, нормы", pm),
    }
    assert all(files.values()), [k for k, v in files.items() if not v]
    write_zip("nabor-14-12.zip", files)
    files = {
        "ZAPROSY_16_12.txt": prompts_txt("Запросы занятия 16 декабря: чек-лист бюро, Codex на каждый день, агенты бюро", pw),
        "reglament_chernovik.txt": fence_after(wed, "### Черновик регламента"),
        "usloviya.md": fence_after(mon, "### Условия раскладки"),
        "AGENTS.md": fence_after(wed, "### Файл правил AGENTS.md"),
        "chek_list_AR.txt": check_list(),
    }
    assert all(files.values()), [k for k, v in files.items() if not v]
    write_zip("nabor-16-12.zip", files)
    print("запросов:", len(pm), len(pw))


if __name__ == "__main__":
    main()
