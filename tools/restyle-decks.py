#!/usr/bin/env python3
"""Переводит презентации курса в единый стиль: python3 tools/restyle-decks.py redev-hbu.html [...]
Меняет только цвета, шрифт, скругления (кроме пилюль и кругов) и подключает assets/deck.css.
Тексты не трогает (проверка по видимому тексту). Повторный запуск безопасен."""
import re, sys
MAP = {'#1A6BFF':'#2B4FD8','#BFD3FF':'#BED0EE','#EAF1FF':'#DFE7F6','#F6F8FC':'#EFECE6','#F3F6FC':'#EFECE6',
       '#E1E5EE':'#D9D4CA','#D5DBE6':'#D9D4CA','#5B6475':'#5A6070','#9AA4B8':'#6E7484','#2A2F3E':'#1E2636',
       # старые фиолетовые метки «расширенный» -> нейтральная серая метка
       '#F3F0FF':'#EFECE6','#6B3FD4':'#5A6070','#DCD3FF':'#D9D4CA',
       # чужие синие из прежних стилей -> акцент и бумага колоды
       '#6FA3FF':'#2B4FD8','#0F56D6':'#2B4FD8','#9DB8E8':'#BED0EE','#F4F8FF':'#FBFAF7','#E4EBF8':'#DFE7F6'}
LINK = '<link rel="stylesheet" href="/assets/deck.css">'
text = lambda s: re.sub(r'<[^>]+>', '', re.sub(r'<(style|script).*?</\1>', '', s, flags=re.S))

def square_rect(m):
    """Прямоугольник SVG со скруглением делаем острым; пилюли (rx ~ половина высоты) оставляем."""
    t = m.group(0)
    h = re.search(r'\bheight="([\d.]+)"', t)
    rx = re.search(r'\srx="([\d.]+)"', t)
    if not rx or not h: return t
    if float(rx.group(1)) >= float(h.group(1)) / 2 - 1: return t
    t = re.sub(r'\srx="[\d.]+"', ' rx="0"', t)
    return re.sub(r'\sry="[\d.]+"', ' ry="0"', t)

for f in sys.argv[1:]:
    a = s = open(f, encoding='utf-8').read()
    s = re.sub('|'.join(MAP), lambda m: MAP[m.group(0).upper()], s, flags=re.I)
    s = re.sub(r'Manrope\s*,', "'Inter Tight',", s) if 'style="font-family' not in s else s
    # CSS: скругления 1–24 px (в том числе многозначные) -> 0; пилюли 999px и круги 50% не трогаем
    s = re.sub(r'border-radius:\s*(?:(?:[1-9]|1\d|2[0-4])px\s*)+(?=[;}"])', 'border-radius:0', s)
    s = re.sub(r'<rect\b[^>]*>', square_rect, s)
    if LINK not in s: s = s.replace('</head>', LINK + '\n</head>', 1)
    assert LINK in s and text(a).split() == text(s).split(), f + ': изменился текст'
    open(f, 'w', encoding='utf-8').write(s); print('готово', f)
