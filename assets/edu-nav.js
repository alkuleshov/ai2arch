/* Учебные страницы: только кнопка «Наверх». Меню у каждого пособия своё, слева. */
(function () {
  var st = document.createElement('style');
  st.textContent = '.edu-up{position:fixed;right:max(16px,env(safe-area-inset-right,0px));bottom:max(16px,env(safe-area-inset-bottom,0px));z-index:50;width:44px;height:44px;border:0;border-radius:50%!important;background:#0A0F1A;color:#F6F4F0;font:800 20px/1 "Inter Tight",Arial,sans-serif;cursor:pointer;opacity:0;visibility:hidden;transition:opacity .2s,visibility .2s}.edu-up.on{opacity:1;visibility:visible}@media print{.edu-up{display:none!important}}';
  document.head.appendChild(st);
  var up = document.createElement('button'); up.type = 'button'; up.className = 'edu-up'; up.textContent = '↑'; up.setAttribute('aria-label', 'Наверх');
  up.addEventListener('click', function () { window.scrollTo({ top: 0, behavior: 'smooth' }); });
  document.body.appendChild(up);
  window.addEventListener('scroll', function () { up.classList.toggle('on', window.pageYOffset > 900); }, { passive: true });
})();
