#!/usr/bin/env python3
"""Закрыть целую страницу курса тем же паролем, что и методическое пособие.

Страница шифруется целиком (AES-GCM) ключом пособия, поэтому слушатель вводит пароль один раз:
после входа в пособие (или в любую закрытую страницу) остальные страницы курса открываются сами.

  GUIDE_PASS=... python3 tools/gate/page_gate.py lock redev-guide.html redev-glossary.html ...
  GUIDE_PASS=... python3 tools/gate/page_gate.py open redev-guide.html redev-glossary.html > plain.html
Правка закрытой страницы: open → правка (или пересборка своим скриптом) → lock.
"""
import sys, os, re, json, base64, html
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from guide_gate import kdf, passwords, MARK_B, MARK_E, b64
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

COURSES = {'redev-guide.html': ('ИИ в редевелопменте', 'redev.html'), 'archi-guide.html': ('ИИ в архитектуре', 'archi.html')}
ub = base64.b64decode

def guide_key(guide):
    h = open(guide, encoding='utf-8').read()
    d = json.loads(re.search(r'>(\{.*\})<', h[h.index(MARK_B):h.index(MARK_E)], re.S).group(1))
    for p in passwords():
        for wiv, wc in d['w']:
            try: return AESGCM(kdf(p, ub(d['s']))).decrypt(ub(wiv), ub(wc), None), d
            except Exception: pass
    sys.exit('Пароль не подошёл')

SHELL = '''<!doctype html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>%(title)s</title>
<meta name="robots" content="noindex, nofollow">
<link rel="icon" type="image/x-icon" href="favicon.ico">
<link rel="icon" type="image/png" sizes="32x32" href="favicon-32x32.png">
<link rel="stylesheet" href="/assets/fonts.css">
<link rel="stylesheet" href="/assets/course-gate.css">
</head>
<body class="cg">
<header><a href="index.html" aria-label="AI2ARCH — на главную"><img src="images/ai2arch-sign.png" alt="" width="36" height="36"><span><b>AI2ARCH</b><small>%(course)s</small></span></a></header>
<main hidden>
  <p>Материалы для слушателей курса</p>
  <h1>%(name)s</h1>
  <form id="cgForm"><input id="cgPw" type="password" placeholder="Пароль курса" aria-label="Пароль курса" autocomplete="current-password"><button type="submit">Войти</button></form>
  <p id="cgMsg" role="status">Пароль тот же, что у&nbsp;методического пособия. Вводится один раз.</p>
  <nav><a href="%(land)s">Страница курса</a><a href="https://t.me/alkuleshov" target="_blank" rel="noopener">Забыли пароль? Напишите</a></nav>
</main>
<noscript><p>Для входа включите JavaScript.</p></noscript>
<script type="application/json" id="cgData">%(data)s</script>
<script src="/assets/course-gate.js"></script>
</body>
</html>
'''

def lock(guide, paths):
    K, d = guide_key(guide); course, land = COURSES[os.path.basename(guide)]
    for p in paths:
        h = open(p, encoding='utf-8').read()
        if 'id="cgData"' in h: print(p, '— уже закрыта'); continue
        title = html.unescape(re.search(r'<title>(.*?)</title>', h, re.S).group(1)).strip()
        iv = os.urandom(12)
        data = {'v': 1, 'it': d['it'], 's': d['s'], 'w': d['w'], 'id': d['id'], 'iv': b64(iv), 'c': b64(AESGCM(K).encrypt(iv, h.encode(), None))}
        open(p, 'w', encoding='utf-8').write(SHELL % {'title': html.escape(title), 'name': html.escape(re.split(r' [·|—] ', title)[0]), 'course': course, 'land': land, 'data': json.dumps(data, separators=(',', ':'))})
        print(p, '— закрыта')

def opened(guide, path):
    K, _ = guide_key(guide); h = open(path, encoding='utf-8').read()
    d = json.loads(re.search(r'id="cgData">(\{.*?\})</script>', h, re.S).group(1))
    return AESGCM(K).decrypt(ub(d['iv']), ub(d['c']), None).decode()

if __name__ == '__main__':
    if len(sys.argv) < 4: sys.exit(__doc__)
    if sys.argv[1] == 'lock': lock(sys.argv[2], sys.argv[3:])
    elif sys.argv[1] == 'open': sys.stdout.write(opened(sys.argv[2], sys.argv[3]))
    else: sys.exit(__doc__)
