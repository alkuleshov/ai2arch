#!/usr/bin/env python3
"""Извлечение показателей из PDF, изображений (сканы БТИ, ТЭП, ПЗЗ), DOCX и TXT. Полностью локально:
скрипт ничего не отправляет в сеть, документы остаются на компьютере бюро. Результат — JSON для калькулятора ТЭП.

Порядок работы (бесплатный первый шаг):
  1. Текст из PDF берётся напрямую (pypdf). Если страница без текстового слоя (скан), она рендерится и распознаётся OCR (Tesseract, rus+eng).
  2. Правила из fields_isp.py находят числа рядом с названиями показателей.
  3. На выходе JSON: data (поля калькулятора) и found (кандидаты с фрагментами для проверки человеком).
Следующие шаги (отдельно): открытая модель Qwen3-VL на машине с видеокартой от 12 ГБ, затем аренда GPU в РФ; российские API — только после проверки условий по данным.

Установка (один раз):  pip install pypdf pypdfium2 pillow python-docx ;  Tesseract OCR с языком rus (в Windows — установщик UB Mannheim).
Запуск:  python extract_local.py скан.pdf --role tep --name "Жилой дом, Луганск" --out tep.json
         python extract_local.py тз.docx --role tz --out tz.json
Затем на странице «Данные из PDF» загрузите JSON (или объедините ТЗ и ТЭП флагом --merge tz.json).
"""
import argparse, json, os, re, shutil, subprocess, sys, tempfile, zipfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fields_isp import FIELDS, K_NORM, RES_NORM, DENS_NORM, FP_NORM

NUM = re.compile(r"(?:\d{1,3}(?:[\s ]\d{3})+|\d+)(?:[.,]\d+)?")


def text_from_docx(path):
    try:
        import docx
        d = docx.Document(path)
        parts = [p.text for p in d.paragraphs]
        for t in d.tables:
            for row in t.rows:
                parts.append("\t".join(c.text.strip() for c in row.cells))
        return "\n".join(parts)
    except ImportError:
        with zipfile.ZipFile(path) as z:
            xml = z.read("word/document.xml").decode("utf-8")
        xml = xml.replace("</w:p>", "\n").replace("</w:tc>", "\t")
        return re.sub(r"<[^>]+>", "", xml)


def ocr_image(img_path, lang):
    exe = shutil.which("tesseract")
    if not exe:
        raise SystemExit("Не найден Tesseract OCR. Установите его (язык rus) и повторите.")
    r = subprocess.run([exe, img_path, "stdout", "-l", lang, "--psm", "6"], capture_output=True, text=True, encoding="utf-8")
    return r.stdout


def text_from_pdf(path, lang, min_chars=40):
    out, scanned = [], 0
    try:
        from pypdf import PdfReader
        pages = [(p.extract_text() or "") for p in PdfReader(path).pages]
    except ImportError:
        raise SystemExit("Нужен пакет pypdf: pip install pypdf")
    need = [i for i, t in enumerate(pages) if len(t.strip()) < min_chars]
    if need:
        try:
            import pypdfium2 as pdfium
        except ImportError:
            raise SystemExit("В PDF есть страницы-сканы. Для OCR нужен пакет pypdfium2: pip install pypdfium2 pillow")
        pdf = pdfium.PdfDocument(path)
        with tempfile.TemporaryDirectory() as td:
            for i in need:
                img = pdf[i].render(scale=3).to_pil()
                p = os.path.join(td, "p%d.png" % i)
                img.save(p)
                pages[i] = ocr_image(p, lang)
                scanned += 1
    return "\n".join(pages), scanned


def read_any(path, lang):
    ext = os.path.splitext(path)[1].lower()
    if ext == ".pdf":
        return text_from_pdf(path, lang)
    if ext in (".png", ".jpg", ".jpeg", ".tif", ".tiff", ".bmp", ".webp"):
        return ocr_image(path, lang), 1
    if ext == ".docx":
        return text_from_docx(path), 0
    return open(path, encoding="utf-8", errors="replace").read(), 0


def skip(seg, idx, ln):
    before, after = seg[max(0, idx - 4):idx], seg[idx + ln: idx + ln + 4]
    return bool(re.search(r"(?:п\.|пп\.|№|СП|ГОСТ|N)\s*$", before, re.I) or re.match(r"\s*(?:г\.|года|год\b)", after, re.I) or re.search(r"[мМ]\s*$", before))


def find_candidates(text, pattern, limit=6):
    out, seen = [], set()
    for m in re.finditer(pattern, text, re.I):
        if m.end() == m.start():
            continue
        ls = text.rfind("\n", 0, m.start()) + 1
        le = text.find("\n", m.start())
        if re.search(r"коэффициент\w*\s+эффективност", text[ls: le if le >= 0 else len(text)], re.I):
            continue  # строка с формулой коэффициента эффективности: числа там не показатели
        rest = text[m.end(): m.end() + 160]
        nl = rest.find("\n")
        seg, off = (rest[:nl] if nl >= 0 else rest), 0
        if not re.search(r"\d", seg) and nl >= 0 and not re.sub(r"[\s:;.\-\u2014\u2013]", "", seg):
            r2 = rest[nl + 1:]
            n2 = r2.find("\n")
            seg, off = (r2[:n2] if n2 >= 0 else r2), nl + 1
        k = 0
        for n in NUM.finditer(seg):
            if skip(seg, n.start(), len(n.group())):
                continue
            v = re.sub(r"[\s ]", "", n.group())
            if v in seen:
                continue
            seen.add(v)
            ctx = re.sub(r"\s+", " ", text[max(ls, m.start() - 40): m.end() + off + n.end() + 20])
            out.append({"value": v, "context": ctx})
            k += 1
            if k >= 2 or len(out) >= limit:
                break
        if len(out) >= limit:
            break
    return out


def extract(text, role):
    prefix = "tz_" if role == "tz" else "tp_"
    data, found = {}, {}
    for key, label, unit, pat in FIELDS:
        c = find_candidates(text, pat)
        if c:
            data[prefix + key] = c[0]["value"]
            found[prefix + key] = c
    if role == "tz":
        m = re.search(K_NORM, text, re.I)
        if m:
            data["kMode"] = "min" if re.search("менее|меньше|ниже", m.group(1), re.I) else "max"
            data["kNorm"] = m.group(2)
        m = re.search(RES_NORM, text, re.I)
        if m:
            data["resNorm"] = m.group(1)
        m = re.search(DENS_NORM, text, re.I)
        if m:
            data["dNorm"], data["dUnit"] = m.group(1), ("ha" if m.group(2) else "k")
        m = re.search(FP_NORM, text, re.I)
        if m:
            v = float(m.group(1).replace(",", "."))
            data["fpNorm"] = m.group(1) if (m.group(2) or v > 1) else ("%g" % (v * 100)).replace(".", ",")
    return data, found


def main():
    ap = argparse.ArgumentParser(description="Локальное извлечение показателей для калькулятора ТЭП")
    ap.add_argument("file")
    ap.add_argument("--role", choices=["tz", "tep"], default="tep", help="документ: ТЗ или ТЭП")
    ap.add_argument("--name", default="", help="название объекта")
    ap.add_argument("--lang", default="rus+eng", help="языки OCR")
    ap.add_argument("--out", default="", help="файл результата JSON")
    ap.add_argument("--merge", default="", help="JSON, с которым объединить результат (например, ТЗ и ТЭП в один файл)")
    ap.add_argument("--dump-text", action="store_true", help="сохранить распознанный текст рядом, для проверки")
    a = ap.parse_args()
    text, scanned = read_any(a.file, a.lang)
    data, found = extract(text, a.role)
    res = {"name": a.name or os.path.splitext(os.path.basename(a.file))[0], "data": data, "found": found,
           "source": {"file": os.path.basename(a.file), "role": a.role, "ocr_pages": scanned, "chars": len(text)}}
    if a.merge and os.path.exists(a.merge):
        prev = json.load(open(a.merge, encoding="utf-8"))
        prev["data"].update(data)
        prev.setdefault("found", {}).update(found)
        prev["name"] = a.name or prev.get("name") or res["name"]
        prev.setdefault("sources", [prev["source"]] if prev.get("source") else []).append(res["source"])
        res = prev
    out = a.out or (os.path.splitext(a.file)[0] + "_" + a.role + ".json")
    json.dump(res, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    if a.dump_text:
        open(os.path.splitext(out)[0] + ".txt", "w", encoding="utf-8").write(text)
    print("Найдено показателей: %d из %d. OCR-страниц: %d. Результат: %s" % (len(data), len(FIELDS), scanned, out))
    print("Проверьте каждое число по документу: распознавание может ошибаться.")


if __name__ == "__main__":
    main()
