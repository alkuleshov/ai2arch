#!/usr/bin/env python3
"""Неразрывные пробелы в видимом тексте страниц: цены, числа с единицами, короткие предлоги, тире, стрелки.
Крупные заголовки h1 пропускает: там переносы заданы вручную. Меняет только пробелы: слова, теги, скрипты и промпты не трогает. Повторный запуск ничего не меняет.
Запуск: python3 tools/typograf.py index.html archi.html ..."""
import re,sys
SKIP=re.compile(r'(<!--.*?-->|<(script|style|pre|code|textarea|option|title|svg|h1)\b.*?</\2>|<[^>]+>)',re.S|re.I)
N='&nbsp;'; SP=r'[ \n]+'
RULES=[
 (re.compile(r'(?<=\d)[ \u00a0](?=\d{3}(?!\d))'),N),
 (re.compile(r'(?<=\d)'+SP+r'(?=[₽%°м]|тыс|млн|млрд|[а-яё])'),N),
 (re.compile(r'(?<=тыс\.)'+SP+r'(?=₽)|(?<=тыс)'+SP+r'(?=₽)|(?<=млн)'+SP+r'(?=₽)|(?<=млрд)'+SP+r'(?=₽)|(?<=ак\.)'+SP+r'(?=час)'),N),
 (re.compile(r'(?<=№)[ ]'),N),
 (re.compile(r'(?<=\d)–(?=\d)'),'–&#8288;'),
 (re.compile(r'(?<=[Сс]тупени) (?=\d)|(?<=[Сс]тупень) (?=\d)'),N),
 (re.compile(r'(?<![\w-])((?:в|и|с|к|о|у|а|на|по|до|от|из|за|не|ни|об|со|во|ко)) (?=\S)',re.I),r'\1'+N),
 (re.compile(r'(?<=\S) (?=[—–] )'),N),
 (re.compile(r'(?<=\S)[ ](?=[→↗]\s*$)'),N),
]
def fix(t):
    for r,s in RULES: t=r.sub(s,t)
    return t
norm=lambda s:' '.join(re.sub(r'<[^>]+>',' ',s.replace('&#8288;','').replace('&nbsp;',' ').replace('\u00a0',' ')).split())
for f in sys.argv[1:]:
    s=open(f,encoding='utf-8').read(); out=[]; p=0; ans=0
    for m in SKIP.finditer(s):
        out.append(fix(s[p:m.start()])); out.append(m.group(0)); p=m.end()
    out.append(fix(s[p:])); n=''.join(out)
    assert norm(n)==norm(s),f
    if n!=s: open(f,'w',encoding='utf-8').write(n)
    print(f,n.count(N)-s.count(N))
