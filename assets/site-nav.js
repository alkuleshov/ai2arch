/* Шапка внутренних страниц. Одно правило: логотип ведёт на главную, меню — по разделам этой страницы, кнопка — к заявке.
   Берёт из старой шапки ссылки по разделам и кнопку страницы (вместе с их обработчиками).
   Главную не трогает: на ней этот файл не подключён. Без JavaScript остаётся старая шапка. */
(function () {
  var hd = document.querySelector('body > header');
  if (!hd || hd.querySelector('.sn-nav')) return;

  var css = '\
  :root{--sn-h:52px}@media (min-width:900px){:root{--sn-h:60px}}\
  html body{--head:var(--sn-h);--nav-h:var(--sn-h)}\
  html body > header.sn{height:var(--sn-h)!important;min-height:0!important;padding:0 16px!important;margin:0!important;display:flex!important;align-items:center;gap:14px;background:#F6F4F0!important;border:0!important;border-bottom:1px solid #E1DDD5!important;backdrop-filter:none!important;box-sizing:border-box;z-index:60;overflow:visible!important}\
  @media (min-width:900px){html body > header.sn{padding:0 32px!important}}\
  html body > header.sn > :not(.sn-i){display:none!important}\
  header.sn .sn-i{font-family:"Inter Tight","Helvetica Neue",Arial,sans-serif;color:#0A0F1A;line-height:1.3}\
  header.sn .logo{display:flex;align-items:center;gap:10px;text-decoration:none!important;color:#0A0F1A!important;background:none!important;flex:none}\
  header.sn .logo img{border-radius:0!important;background:#0A0F1A}\
  header.sn .logo .bt{display:flex;flex-direction:column}\
  header.sn .logo .bt b{color:#0A0F1A!important}\
  header.sn .logo .bt small{display:none;color:#5A6070!important;white-space:nowrap}\
  header.sn .sn-nav{display:none;margin-left:auto;gap:22px;align-items:center}\
  header.sn .sn-nav a{font:700 14px/20px "Inter Tight",Arial,sans-serif;color:#0A0F1A!important;text-decoration:none!important;background:none!important;border:0!important;padding:8px 0!important;white-space:nowrap}\
  header.sn .sn-cta{margin:0 0 0 auto!important;display:inline-flex!important;align-items:center;justify-content:center;gap:8px;min-height:38px!important;height:38px;width:auto!important;padding:0 14px!important;border:1.5px solid #0A0F1A!important;border-radius:999px!important;background:#0A0F1A!important;color:#F6F4F0!important;font:700 13.5px "Inter Tight",Arial,sans-serif!important;white-space:nowrap;text-decoration:none!important;cursor:pointer}\
  header.sn .sn-cta:hover{background:#2B4FD8!important;border-color:#2B4FD8!important}\
  header.sn .sn-burger{flex:none;width:38px;height:38px;border:1.5px solid #0A0F1A;border-radius:10px;background:transparent;cursor:pointer;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:4px;padding:0}\
  header.sn .sn-burger i{width:16px;height:2px;background:#0A0F1A;display:block}\
  header.sn .sn-p{position:absolute;top:100%;left:0;right:0;max-height:calc(100vh - var(--sn-h));overflow:auto;background:#F6F4F0!important;border:0;border-bottom:1px solid #0A0F1A;padding:8px 10px 18px!important;margin:0;display:none;gap:0;flex-direction:column;align-items:stretch;height:auto!important;width:auto!important;box-sizing:border-box}\
  header.sn .sn-p.open{display:flex!important}\
  header.sn .sn-nav a:hover,header.sn .sn-nav [aria-current]{text-decoration:underline!important;text-underline-offset:4px}\
  header.sn .sn-p a{display:block;border-radius:8px;font:700 16px/1.3 "Inter Tight",Arial,sans-serif;color:#0A0F1A!important;text-decoration:none!important;background:none!important;flex:none;padding:11px 10px;white-space:normal}\
  header.sn small.sn-h{display:block;margin:8px 10px 2px;padding-top:10px;border-top:1px solid #E1DDD5;font:800 10.5px "Inter Tight",Arial,sans-serif;letter-spacing:.07em;text-transform:uppercase;color:#5A6070}\
  .sn-up{position:fixed;right:max(16px,env(safe-area-inset-right,0px));bottom:max(16px,env(safe-area-inset-bottom,0px));z-index:70;width:44px;height:44px;border:0;border-radius:50%;background:#0A0F1A;color:#F6F4F0;font:800 20px/1 "Inter Tight",Arial,sans-serif;cursor:pointer;opacity:0;visibility:hidden;transition:opacity .2s,visibility .2s}\
  .sn-up.on{opacity:1;visibility:visible}.sn-up:hover{background:#2B4FD8}\
  @media (max-width:900px){body.dir-corp .sn-up{bottom:92px}}\
  @media print{.sn-up{display:none!important}}\
  @media (max-width:420px){header.sn .logo .bt b{font-size:15px!important}header.sn{gap:8px}header.sn .sn-cta{padding:0 10px!important;font-size:12px!important}}\
  @media (max-width:359px){header.sn .logo .bt{display:none}}\
  @media (min-width:1100px){header.sn .logo .bt small{display:block}header.sn .sn-nav{display:flex}header.sn .sn-cta{margin-left:8px!important}header.sn .sn-burger,header.sn .sn-p{display:none!important}}\
  @media (min-width:1100px) and (max-width:1339px){header.sn .logo .bt small{display:none}header.sn .sn-nav{gap:15px}header.sn .sn-nav a{font-size:13px}}\
  @media print{html body > header.sn{display:none!important}}';

  var path = location.pathname.replace(/\.html$/, '').replace(/\/index$/, '/');
  function same(h) { return h.replace(/\/$/, '') === path.replace(/\/$/, ''); }
  function link(href, text, note) {
    var a = document.createElement('a'); a.href = href;
    if (note) { a.innerHTML = '<b></b><span></span>'; a.firstChild.textContent = text; a.lastChild.textContent = note; }
    else a.textContent = text;
    if (/^https/.test(href)) { a.target = '_blank'; a.rel = 'noopener'; }
    if (same(href)) a.setAttribute('aria-current', 'page');
    return a;
  }
  function el(tag, cls, html) {
    var e = document.createElement(tag); e.className = cls; if (html) e.innerHTML = html; return e;
  }

  var own = [].slice.call(hd.querySelectorAll('nav a')).map(function (a) {
    return [a.getAttribute('href'), a.textContent.replace('→', '').trim()];
  });
  var cta = hd.querySelector('.head-apply, .hd-btn, .head-dl');

  var st = document.createElement('style'); st.textContent = css; document.head.appendChild(st);

  var logo = el('a', 'logo sn-i', '<img src="/images/ai2arch-sign.png" alt="" width="30" height="30"><span class="bt"><b>AI2ARCH</b><small>Лаборатория проектного интеллекта</small></span>');
  logo.href = '/'; logo.setAttribute('aria-label', 'AI2ARCH — на главную');

  if (!own.length && /^\/(object-|calc)/.test(path)) own = [['/object', 'Скрининг объекта'], ['/object-sample', 'Образец паспорта'], ['/object-calc', 'Стоимость паспорта']];
  var nav = el('nav', 'sn-nav sn-i'); nav.setAttribute('aria-label', 'Разделы страницы');
  own.forEach(function (x) { nav.appendChild(link(x[0], x[1])); });
  var panel = el('nav', 'sn-p sn-i'); panel.id = 'snPanel'; panel.setAttribute('aria-label', 'Меню');
  [['/', 'Главная']].concat(own).forEach(function (x) { panel.appendChild(link(x[0], x[1])); });

  var burger = el('button', 'sn-burger sn-i', '<i></i><i></i><i></i>');
  burger.type = 'button'; burger.setAttribute('aria-label', 'Меню');
  burger.setAttribute('aria-controls', 'snPanel'); burger.setAttribute('aria-expanded', 'false');
  function toggle(open) { panel.classList.toggle('open', open); burger.setAttribute('aria-expanded', String(open)); }
  burger.addEventListener('click', function () { toggle(!panel.classList.contains('open')); });
  panel.addEventListener('click', function (e) { if (e.target.tagName === 'A') toggle(false); });
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape') toggle(false); });

  hd.classList.add('sn');
  hd.appendChild(logo);
  hd.appendChild(nav);
  if (cta) { cta.classList.add('sn-cta', 'sn-i'); hd.appendChild(cta); }
  else { burger.style.marginLeft = 'auto'; }
  hd.appendChild(burger);
  hd.appendChild(panel);
  if (getComputedStyle(hd).position === 'static') hd.style.position = 'relative';

  /* «Наверх» — если на странице нет своей кнопки */
  if (!document.getElementById('toTop')) {
    var up = el('button', 'sn-up', '↑'); up.type = 'button'; up.setAttribute('aria-label', 'Наверх');
    up.addEventListener('click', function () { window.scrollTo({ top: 0, behavior: 'smooth' }); });
    document.body.appendChild(up);
    var f = function () { up.classList.toggle('on', window.pageYOffset > 700); };
    window.addEventListener('scroll', f, { passive: true }); f();
  }
})();
