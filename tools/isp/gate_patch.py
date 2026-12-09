# -*- coding: utf-8 -*-
"""Вход по паролю один раз для всех страниц бюро (corp/*).
Пароли (бюро и ведущего) запоминаются в браузере (localStorage, общий для ai2arch.ru) после первого верного ввода; остальные страницы
открываются сами: каждая выводит свой ключ из сохранённого пароля. Если сохранённые пароли не подошли (страница с другим паролем или пароль сменили), показывается обычная форма. Забыть пароль на компьютере: очистить данные сайта в браузере.
apply(html) применяется к оболочке в gen_isp.py и к уже собранным страницам без пересборки (шифрованный блок не трогается)."""
import sys, re

PATCHES = [
    # 1) пока идёт автоматический вход, форму не показываем
    ("@media (prefers-reduced-motion:reduce){*{animation:none !important;transition:none !important}}",
     ".auto .card,.auto .prev{visibility:hidden}\n@media (prefers-reduced-motion:reduce){*{animation:none !important;transition:none !important}}"),
    # 2) пометка «пароли уже сохранены»
    ("(function(){\n  var D = ",
     "(function(){\n  try{ if(JSON.parse(localStorage.getItem('isp_pws')||'[]').length) document.documentElement.classList.add('auto'); }catch(x){}\n  var D = "),
    # 3) после верного ввода запоминаем пароль (список: пароль бюро и пароль ведущего могут отличаться)
    ("    magic(html);\n  });",
     "    try{ var L0=JSON.parse(localStorage.getItem('isp_pws')||'[]'),w0=inp.value.trim(); if(L0.indexOf(w0)<0){ L0.push(w0); localStorage.setItem('isp_pws', JSON.stringify(L0.slice(-4))); } }catch(x){}\n    magic(html);\n  });"),
    # 4) при открытии пробуем сохранённые пароли по очереди; ничего не стираем
    ("window.addEventListener('load', function(){\n    try{\n      var saved=sessionStorage.getItem('isp_k');",
     "window.addEventListener('load', function(){\n    try{\n      var L=JSON.parse(localStorage.getItem('isp_pws')||'[]');\n      if(L.length && window.crypto && crypto.subtle){\n        (function next(i){\n          if(i>=L.length){ d.documentElement.classList.remove('auto'); return; }\n          keyFrom(L[i]).then(decrypt).then(function(h){ show(h, false); }, function(){ next(i+1); });\n        })(0);\n        return;\n      }\n    }catch(x){}\n    try{\n      var saved=sessionStorage.getItem('isp_k');"),
]

def apply(html):
    if "isp_pws" in html:
        return html
    for old, new in PATCHES:
        if html.count(old) != 1:
            raise SystemExit("gate_patch: фрагмент найден %d раз(а), ожидался 1:\n%s" % (html.count(old), old[:80]))
        html = html.replace(old, new)
    return html

if __name__ == "__main__":
    for p in sys.argv[1:]:
        s = open(p, encoding="utf-8").read()
        n = apply(s)
        if n != s:
            open(p, "w", encoding="utf-8").write(n); print("пропатчено:", p)
        else:
            print("уже есть:", p)
