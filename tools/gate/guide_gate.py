#!/usr/bin/env python3
"""Вход по паролю в методические пособия (redev-guide.html, archi-guide.html).

Всё, что идёт после обложки (содержание, модули, занятия), хранится в странице
зашифрованным (AES-GCM) и расшифровывается в браузере после ввода пароля.
Пароль слушателя — общий пароль потока ИЛИ e-mail, с которым он регистрировался
(регистр и пробелы не важны). Один ключ контента, «обёртка» ключа на каждый пароль.

  GUIDE_PASS="redev2026,anna@mail.ru,..."  python3 tools/gate/guide_gate.py lock redev-guide.html
  GUIDE_PASS=...                            python3 tools/gate/guide_gate.py open redev-guide.html > plain.html
Добавить слушателя: open → lock с расширенным списком паролей (или GUIDE_PASS_FILE=файл, по строке).
"""
import sys, os, re, json, base64, hashlib
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

ITER = 150000
START = '<section class="i-band i-toc i-grid" id="toc">'
END = '<footer class="i-band i-foot'
MARK_B, MARK_E = '<!--GATE:BEGIN-->', '<!--GATE:END-->'
b64 = lambda b: base64.b64encode(b).decode()
norm = lambda s: s.strip().lower()

def kdf(pw, salt):
    return PBKDF2HMAC(hashes.SHA256(), 32, salt, ITER).derive(norm(pw).encode())

def passwords():
    ps = [p for p in os.environ.get('GUIDE_PASS', '').split(',') if p.strip()]
    f = os.environ.get('GUIDE_PASS_FILE')
    if f: ps += [l for l in open(f, encoding='utf-8').read().splitlines() if l.strip()]
    if not ps: sys.exit('Нужен GUIDE_PASS или GUIDE_PASS_FILE')
    return ps

def strip_gates(html):
    """убрать старые блоки ввода кода модулей (сами лекции остаются) и открыть gated-content"""
    for cls in ('video-gate-locked', 'module-gate-preview'):
        while True:
            m = re.search(r'<div class="%s"' % cls, html)
            if not m: break
            i, depth = m.start(), 0
            for t in re.finditer(r'<div\b|</div>', html[i:]):
                depth += 1 if t.group() != '</div>' else -1
                if depth == 0: j = i + t.end(); break
            html = html[:i] + html[j:]
    return html.replace('class="gated-content"', 'class="gated-content unlocked"')

def lock(path, ps):
    h = open(path, encoding='utf-8').read()
    if MARK_B in h: sys.exit('Уже зашифровано: сначала open')
    h = strip_gates(h)
    a, b = h.index(START), h.index(END)
    inner = h[a:b]
    salt = os.urandom(16)
    course = os.path.basename(path)
    K = hashlib.sha256(('guide-key|' + course + '|' + norm(ps[0])).encode()).digest()
    iv = os.urandom(12)
    ct = AESGCM(K).encrypt(iv, inner.encode(), None)
    wraps = []
    for p in ps:
        wiv = os.urandom(12)
        wraps.append([b64(wiv), b64(AESGCM(kdf(p, salt)).encrypt(wiv, K, None))])
    data = {'v': 1, 'it': ITER, 's': b64(salt), 'iv': b64(iv), 'c': b64(ct), 'w': wraps, 'id': course}
    blob = MARK_B + '<script type="application/json" id="gateData">' + json.dumps(data, separators=(',', ':')) + '</script>' + MARK_E
    open(path, 'w', encoding='utf-8').write(h[:a] + blob + h[b:])
    print(f'{path}: зашифровано {len(inner)//1024} КБ, паролей: {len(ps)}')

def opened(path, ps):
    h = open(path, encoding='utf-8').read()
    a, b = h.index(MARK_B), h.index(MARK_E) + len(MARK_E)
    d = json.loads(re.search(r'>(\{.*\})<', h[a:b], re.S).group(1))
    salt = base64.b64decode(d['s'])
    for p in ps:
        for wiv, wc in d['w']:
            try:
                K = AESGCM(kdf(p, salt)).decrypt(base64.b64decode(wiv), base64.b64decode(wc), None); break
            except Exception: K = None
        if K: break
    if not K: sys.exit('Пароль не подошёл')
    inner = AESGCM(K).decrypt(base64.b64decode(d['iv']), base64.b64decode(d['c']), None).decode()
    return h[:a] + inner + h[b:]

if __name__ == '__main__':
    cmd, path = sys.argv[1], sys.argv[2]
    if cmd == 'lock': lock(path, passwords())
    elif cmd == 'open': sys.stdout.write(opened(path, passwords()))
    else: sys.exit(__doc__)
