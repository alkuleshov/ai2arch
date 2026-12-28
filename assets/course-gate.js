/* Вход в страницы курса: страница зашифрована ключом методического пособия (AES-GCM), пароль общий и вводится один раз. */
(function () {
  var d = document, D = JSON.parse(d.getElementById('cgData').textContent), KEY = 'guide_k_' + D.id;
  var main = d.querySelector('main'), form = d.getElementById('cgForm'), inp = d.getElementById('cgPw'), msg = d.getElementById('cgMsg'), btn = form.querySelector('button');
  var S = window.crypto && crypto.subtle;
  function b2u(s) { var b = atob(s), u = new Uint8Array(b.length); for (var i = 0; i < b.length; i++) u[i] = b.charCodeAt(i); return u; }
  function u2b(u) { var s = ''; for (var i = 0; i < u.length; i++) s += String.fromCharCode(u[i]); return btoa(s); }
  function say(t) { msg.textContent = t; msg.className = 'bad'; }
  function page(K) {
    return S.importKey('raw', K, 'AES-GCM', false, ['decrypt']).then(function (k) { return S.decrypt({ name: 'AES-GCM', iv: b2u(D.iv) }, k, b2u(D.c)); })
      .then(function (b) { return new TextDecoder().decode(b); });
  }
  function fromPass(p) {
    return S.importKey('raw', new TextEncoder().encode(p.trim().toLowerCase()), 'PBKDF2', false, ['deriveKey']).then(function (m) {
      return S.deriveKey({ name: 'PBKDF2', salt: b2u(D.s), iterations: D.it, hash: 'SHA-256' }, m, { name: 'AES-GCM', length: 256 }, false, ['decrypt']);
    }).then(function (wk) {
      var i = 0; return (function next() { if (i >= D.w.length) return Promise.reject(); var w = D.w[i++]; return S.decrypt({ name: 'AES-GCM', iv: b2u(w[0]) }, wk, b2u(w[1])).catch(next); })();
    }).then(function (K) { return new Uint8Array(K); });
  }
  /* страница пишется целиком, поэтому её скрипты и стили работают как обычно */
  function show(html) {
    var jump = '<script>window.addEventListener("load",function(){var h=decodeURIComponent(location.hash.slice(1)),e=h&&document.getElementById(h);if(e&&window.pageYOffset<5)setTimeout(function(){if(window.pageYOffset<5)e.scrollIntoView()},250)});<\/script>';
    d.open(); d.write(html.replace(/<\/body>(?![\s\S]*<\/body>)/i, function () { return jump + '</body>'; })); d.close();
  }
  function ask() { main.hidden = false; if (window.matchMedia('(hover: hover)').matches) inp.focus(); }
  if (!S) { main.hidden = false; say('Откройте страницу в современном браузере'); return; }
  var saved = null; try { saved = localStorage.getItem(KEY); } catch (e) {}
  /* писать страницу можно только после полной загрузки этой, иначе старая шапка останется сверху */
  var ready = new Promise(function (ok) { if (d.readyState === 'complete') ok(); else window.addEventListener('load', function () { setTimeout(ok, 0); }); });
  if (saved) page(b2u(saved)).then(function (h) { ready.then(function () { show(h); }); }, ask); else ask();
  form.addEventListener('submit', function (e) {
    e.preventDefault(); if (!inp.value.trim()) { inp.focus(); return; }
    btn.disabled = true;
    fromPass(inp.value).then(function (K) { return page(K).then(function (h) { try { localStorage.setItem(KEY, u2b(K)); } catch (x) {} return ready.then(function () { show(h); }); }); })
      .catch(function () { btn.disabled = false; say('Неверный пароль. Проверьте раскладку и попробуйте ещё раз.'); inp.select(); });
  });
})();
