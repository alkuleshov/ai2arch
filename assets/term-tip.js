/* Значок «i» после слова «редевелопмент»: по нажатию открывается окошко с объяснением.
   Меню, кнопки, формы и подвал пропускаются. Текст объяснения меняется здесь, в TEXT. */
(function () {
  var RE = /редевелопмент(?:ами|ах|ам|ом|ов|а|у|е|ы)?/i;
  var SKIP = 'script,style,noscript,textarea,select,button,label,form,dialog,footer,.btn,.hero-menu,.top,.lead-g,header nav,nav:not(.index),.tt';
  var TITLE = 'Редевелопмент';
  var TEXT = 'Обновление уже застроенной территории или здания с\u00a0новым назначением. Например, заброшенная фабрика становится креативным кластером.';
  var NOTE = 'От\u00a0англ. redevelopment, «повторное развитие»';

  var css = document.createElement('style');
  css.textContent =
    '.tt{white-space:nowrap}' +
    '.tt-i{position:relative;display:inline-grid;place-items:center;box-sizing:border-box;width:clamp(14px,.46em,20px);height:clamp(14px,.46em,20px);margin-left:.22em;border:1.25px solid currentColor;border-radius:50% !important;vertical-align:.18em;cursor:pointer;opacity:.6;transition:opacity .15s;-webkit-tap-highlight-color:transparent}' +
    '.tt-i::before{content:"i";font:700 10px/1 "Inter Tight",system-ui,sans-serif;letter-spacing:0}' +
    '.tt-i::after{content:"";position:absolute;inset:-11px -9px}' +
    '.tt-i:hover,.tt-i[aria-expanded=true]{opacity:1}' +
    '.tt-i:focus-visible{outline:2px solid currentColor;outline-offset:2px;opacity:1}' +
    '.tt-pop{position:absolute;z-index:9999;box-sizing:border-box;width:300px;max-width:calc(100vw - 32px);padding:16px 18px;background:#F6F4F0;color:#0A0F1A;border:1px solid #0A0F1A;border-radius:14px !important;font:400 14px/1.45 "Inter Tight",system-ui,sans-serif;letter-spacing:0;text-align:left}' +
    '.tt-pop[hidden]{display:none}' +
    '.tt-pop b{display:block;margin:0 28px 6px 0;font-size:16px;font-weight:800;letter-spacing:-.02em}' +
    '.tt-pop small{display:block;margin-top:8px;font-size:12px;color:#5b6072}' +
    '.tt-x{position:absolute;top:6px;right:6px;width:36px;height:36px;padding:0;border:0;background:none;color:inherit;font:400 20px/1 system-ui,sans-serif;cursor:pointer}';

  var pop, cur;
  function close(back) {
    if (!cur) return;
    pop.hidden = true; cur.setAttribute('aria-expanded', 'false');
    if (back) cur.focus({ preventScroll: true });
    cur = null;
  }
  function open(i) {
    if (cur === i) return close();
    close();
    if (!pop) {
      pop = document.createElement('div');
      pop.className = 'tt-pop'; pop.id = 'tt-pop'; pop.setAttribute('role', 'dialog'); pop.setAttribute('aria-label', TITLE);
      pop.innerHTML = '<b></b><span></span><small></small><button type="button" class="tt-x" aria-label="Закрыть">×</button>';
      pop.children[0].textContent = TITLE; pop.children[1].textContent = TEXT; pop.children[2].textContent = NOTE;
      pop.children[3].addEventListener('click', function () { close(true); });
      document.body.appendChild(pop);
    }
    cur = i; i.setAttribute('aria-expanded', 'true'); pop.hidden = false;
    var r = i.getBoundingClientRect(), w = document.documentElement.clientWidth, h = pop.offsetHeight;
    var x = Math.max(16, Math.min(r.left + r.width / 2 - 40, w - pop.offsetWidth - 16));
    var y = r.bottom + 10 + h > innerHeight - 8 && r.top - h - 10 > 64 ? r.top - h - 10 : r.bottom + 10;
    pop.style.left = '0'; pop.style.top = '0';
    var o = pop.getBoundingClientRect();
    pop.style.left = x - o.left + 'px'; pop.style.top = y - o.top + 'px';
  }

  function mark() {
    var w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT), n, list = [];
    while ((n = w.nextNode())) if (RE.test(n.data) && !n.parentElement.closest(SKIP)) list.push(n);
    if (!list.length) return;
    document.head.appendChild(css);
    list.forEach(function (t) {
      var m = RE.exec(t.data), word = t.splitText(m.index);
      word.splitText(m[0].length);
      var s = document.createElement('tt-w'), i = document.createElement('tt-i');
      s.className = 'tt'; i.className = 'tt-i';
      i.setAttribute('role', 'button'); i.tabIndex = 0;
      i.setAttribute('aria-label', 'Что такое редевелопмент'); i.setAttribute('aria-expanded', 'false');
      word.parentNode.insertBefore(s, word); s.appendChild(word); s.appendChild(i);
      i.addEventListener('click', function (e) { e.preventDefault(); e.stopPropagation(); open(i); });
      i.addEventListener('keydown', function (e) { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); e.stopPropagation(); open(i); } });
    });
    document.addEventListener('click', function (e) { if (cur && !pop.contains(e.target)) close(); });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape') close(true); });
    addEventListener('resize', function () { close(); });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', mark); else mark();
})();
