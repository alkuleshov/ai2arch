#!/usr/bin/env python3
"""Собирает все страницы бюро одной командой.
С паролем (в сайт, зашифрованные страницы corp/*.html):
    Windows PowerShell:  $env:ISP_PASS="пароль бюро"; python tools/isp/build_all.py
    macOS / Linux:       ISP_PASS="пароль бюро" python3 tools/isp/build_all.py
Без пароля или с ключом --plain страницы пишутся только во временную папку для проверки и в сайт не попадают.
Пароль нигде не сохраняется."""
import os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
STEPS = [
    ("gen_tep.py", "Калькулятор ТЭП"),       # первым: кладёт tep_embed.html для пособия
    ("gen_sverka.py", "Сверка ТЗ и ТЭП"),
    ("gen_econ.py", "Экономика"),
    ("gen_zapiska.py", "Пояснительная записка"),
    ("gen_mini.py", "Мини-инструменты"),
    ("gen_extract.py", "Данные из PDF"),
    ("gen_isp.py", "Пособие бюро (corp/isp)"),  # последним: встраивает калькулятор и описания
]

def main():
    extra = ["--plain"] if "--plain" in sys.argv else []
    if not os.environ.get("ISP_PASS") and not extra:
        print("Пароль не задан (ISP_PASS): собираю открытые версии во временную папку, в сайт они не попадут.\n")
    bad = 0
    for name, title in STEPS:
        print("→", title)
        r = subprocess.run([sys.executable, os.path.join(HERE, name)] + extra, cwd=os.path.join(HERE, "..", ".."))
        if r.returncode:
            bad += 1
            print("  ОШИБКА в", name)
    print("\nГотово." if not bad else "\nЕсть ошибки: %d." % bad)
    sys.exit(1 if bad else 0)

if __name__ == "__main__":
    main()
