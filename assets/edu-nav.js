/* Верхняя полоса учебной части портала — как в рабочей среде бюро: пособия, расписание, словарь, гайд, выход на сайт.
   Подключается сразу после <body>. */
(function () {
  var items = [['/portal', 'Все материалы'], ['/archi-guide', 'ИИ в архитектуре'], ['/redev-guide', 'ИИ в редевелопменте'],
               ['/redev-schedule', 'Расписание'], ['/redev-glossary', 'Словарь'], ['/53', 'Гайд «53 способа»']];
  var path = location.pathname.replace(/\.html$/, '');
  var st = document.createElement('style');
  st.textContent = '\
  .edu{position:relative;z-index:80;height:44px;display:flex;align-items:center;gap:2px;padding:0 16px;box-sizing:border-box;background:#0A0F1A;color:#F6F4F0;overflow-x:auto;overflow-y:hidden;scrollbar-width:none;font-family:"Inter Tight","Helvetica Neue",Arial,sans-serif;-webkit-font-smoothing:antialiased}\
  .edu::-webkit-scrollbar{display:none}\
  .edu a{flex:none;height:32px;display:inline-flex;align-items:center;padding:0 12px;border-radius:8px!important;color:rgba(246,244,240,.82);text-decoration:none;font-size:13px;font-weight:600;letter-spacing:-.01em;white-space:nowrap}\
  .edu a:hover{background:rgba(246,244,240,.12);color:#fff}\
  .edu a.on{background:#F6F4F0;color:#0A0F1A}\
  .edu a:focus-visible{outline:2px solid #BED0EE;outline-offset:-2px}\
  .edu a.edu-b{gap:9px;padding:0 12px 0 0;color:#F6F4F0;background:none}\
  .edu-b img{display:block;width:22px;height:22px}.edu-b b{font-size:14px;font-weight:800;letter-spacing:-.03em}.edu-b small{font-size:12px;font-weight:600;color:rgba(246,244,240,.65)}\
  .edu i{flex:none;width:1px;height:20px;margin:0 8px;background:rgba(246,244,240,.25)}\
  .edu .edu-x{margin-left:auto}\
  .edu-up{position:fixed;right:max(16px,env(safe-area-inset-right,0px));bottom:max(16px,env(safe-area-inset-bottom,0px));z-index:50;width:44px;height:44px;border:0;border-radius:50%!important;background:#0A0F1A;color:#F6F4F0;font:800 20px/1 "Inter Tight",Arial,sans-serif;cursor:pointer;opacity:0;visibility:hidden;transition:opacity .2s,visibility .2s}\
  .edu-up.on{opacity:1;visibility:visible}\
  .i-app .i-cover{min-height:calc(100svh - 98px)}@media (min-width:1100px){.i-app .i-cover{min-height:calc(100svh - 44px)}}\
  @media (max-width:700px){.edu{padding:0 10px}.edu-b small{display:none}}\
  @media (min-width:1100px){html{scroll-padding-top:44px}.edu{position:sticky;top:0}.i-app .i-side{top:44px;height:calc(100vh - 44px)}.mode-side .rail{top:60px!important;max-height:calc(100vh - 76px)!important}}\
  @media print{.edu,.edu-up{display:none!important}}';
  document.head.appendChild(st);
  var n = document.createElement('nav'); n.className = 'edu'; n.setAttribute('aria-label', 'Учебные материалы');
  n.innerHTML = '<a class="edu-b" href="/" title="На главную"><img src="/images/ai2arch-sign.png" alt="" width="22" height="22"><b>AI2ARCH</b><small>Обучение</small></a><i></i>' +
    items.map(function (x) {
      var on = path === x[0] || (x[0] === '/redev-guide' && /^\/redev-read-/.test(path));
      return '<a href="' + x[0] + '"' + (on ? ' class="on" aria-current="page"' : '') + '>' + x[1] + '</a>';
    }).join('') + '<a class="edu-x" href="/">На сайт →</a>';
  document.body.insertBefore(n, document.body.firstChild);
  window.eduH = function () { return getComputedStyle(n).position === 'sticky' ? n.offsetHeight : 0; };
  var on = n.querySelector('.on'); if (on && on.offsetLeft + on.offsetWidth > n.clientWidth) n.scrollLeft = on.offsetLeft - 60;
  var up = document.createElement('button'); up.type = 'button'; up.className = 'edu-up'; up.textContent = '↑'; up.setAttribute('aria-label', 'Наверх');
  up.addEventListener('click', function () { window.scrollTo({ top: 0, behavior: 'smooth' }); });
  document.body.appendChild(up);
  window.addEventListener('scroll', function () { up.classList.toggle('on', window.pageYOffset > 900); }, { passive: true });
})();
