#!/usr/bin/env python3
"""Переводит презентации курса в единый стиль: python3 tools/restyle-decks.py redev-hbu.html [...]
Меняет только цвета, шрифт и подключает assets/deck.css. Тексты не трогает. Повторный запуск безопасен."""
import re, sys
MAP = {'#1A6BFF':'#2B4FD8','#BFD3FF':'#BED0EE','#EAF1FF':'#DFE7F6','#F6F8FC':'#EFECE6','#F3F6FC':'#EFECE6',
       '#E1E5EE':'#D9D4CA','#D5DBE6':'#D9D4CA','#5B6475':'#5A6070','#9AA4B8':'#6E7484','#2A2F3E':'#1E2636'}
LINK = '<link rel="stylesheet" href="/assets/deck.css">'
text = lambda s: re.sub(r'<[^>]+>', '', re.sub(r'<(style|script).*?</\1>', '', s, flags=re.S))
for f in sys.argv[1:]:
    a = s = open(f, encoding='utf-8').read()
    s = re.sub('|'.join(MAP), lambda m: MAP[m.group(0).upper()], s, flags=re.I)
    s = re.sub(r'Manrope\s*,', "'Inter Tight',", s) if 'style="font-family' not in s else s
    s = re.sub(r'border-radius:\s*(?:[4-9]|1\d|2[0-4])px(?=[;}"])', 'border-radius:0', s)
    if LINK not in s: s = s.replace('</head>', LINK + '\n</head>', 1)
    assert LINK in s and text(a).split() == text(s).split(), f + ': изменился текст'
    open(f, 'w', encoding='utf-8').write(s); print('готово', f)
