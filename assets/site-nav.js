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
  @media print{html body > header.sn{display:none!important}}\
  /* лёгкая шапка: цвет обложки страницы, при прокрутке — бумага */\
  html body > header.sn{background:var(--sn-bg,#F6F4F0)!important;border-bottom:1px solid transparent!important;transition:background-color .2s}\
  html body > header.sn.solid{background:#F6F4F0!important;border-bottom-color:#E1DDD5!important}\
  header.sn.dark:not(.solid) .sn-i,header.sn.dark:not(.solid) .logo,header.sn.dark:not(.solid) .logo .bt b,header.sn.dark:not(.solid) .sn-nav a{color:#F6F4F0!important}\
  header.sn .sn-nav a{font-weight:600;font-size:13.5px;letter-spacing:-.005em}\
  header.sn .sn-nav a::before{content:"";display:inline-block;width:7px;height:7px;border-radius:50%;background:currentColor;margin-right:7px;vertical-align:1px}\
  header.sn .sn-cta{background:transparent!important;color:#0A0F1A!important;border-color:#0A0F1A!important;font-weight:600!important;height:36px;min-height:36px!important}\
  header.sn.dark:not(.solid) .sn-cta{color:#F6F4F0!important;border-color:#F6F4F0!important}\
  header.sn .sn-cta:hover{background:#0A0F1A!important;color:#F6F4F0!important;border-color:#0A0F1A!important}\
  header.sn.dark:not(.solid) .sn-cta:hover{background:#F6F4F0!important;color:#0A0F1A!important}\
  header.sn.dark:not(.solid) .sn-burger{border-color:#F6F4F0}header.sn.dark:not(.solid) .sn-burger i{background:#F6F4F0}\
  header.sn .sn-p a{font-weight:600}\
  @media (min-width:900px){header.sn .logo img{display:none}header.sn .logo .bt b{font-size:20px!important;font-weight:800;letter-spacing:-.04em}}\
  @media (min-width:1100px){header.sn .logo .bt small{display:none}header.sn .sn-nav{gap:28px!important}html body > header.sn .sn-nav a{font-size:13.5px!important}html body > header.sn .sn-nav{margin:0 0 0 auto!important}html body > header.sn .sn-cta.sn-i{margin:0 0 0 14px!important}}\
  html body > header.sn .sn-nav a{font-weight:600!important;letter-spacing:-.005em!important}html body > header.sn .sn-nav a::before{border-radius:50%!important}html body > header.sn .sn-burger{border-radius:10px!important}';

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
  /* в строке — только главное, остальное есть в меню телефона и ниже на странице */
  var rare = /^(Для кого|О программе|Вопросы|Формат|Отличия|Диагностика|Глубина|Условия|Среда и агент)$/;
  var row = own.length > 4 ? own.filter(function (x) { return !rare.test(x[1].replace(/\u00a0/g, ' ')); }) : own;
  row.forEach(function (x) { nav.appendChild(link(x[0], x[1])); });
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
  nav.style.cssText = 'margin:0 0 0 auto!important;flex:0 1 auto!important';
  if (cta) { cta.classList.add('sn-cta', 'sn-i'); if (own.length) cta.style.setProperty('margin-left', window.innerWidth >= 1100 ? '14px' : 'auto', 'important'); hd.appendChild(cta); }
  else { burger.style.marginLeft = 'auto'; }
  hd.appendChild(burger);
  hd.appendChild(panel);
  if (getComputedStyle(hd).position === 'static') hd.style.position = 'relative';

  /* цвет шапки = цвет обложки под ней */
  var hero = document.querySelector('.lhero, .hero'), m = hero && getComputedStyle(hero).backgroundColor.match(/[\d.]+/g);
  if (m && (m.length < 4 || +m[3] > .9)) {
    hd.style.setProperty('--sn-bg', 'rgb(' + m.slice(0, 3).join(',') + ')');
    if (m[0] * .3 + m[1] * .59 + m[2] * .11 < 130) hd.classList.add('dark');
  }
  /* левый и правый край шапки — по тексту обложки */
  var wrap = document.querySelector('.lhero .wrap, .hero .wrap, .hero > div');
  var align = function () {
    var w = window.innerWidth, l = 24;
    if (wrap && w >= 900) l = Math.max(24, Math.min(w * .2, wrap.getBoundingClientRect().left + parseFloat(getComputedStyle(wrap).paddingLeft)));
    if (w >= 900) hd.style.setProperty('padding', '0 ' + Math.round(l) + 'px', 'important'); else hd.style.removeProperty('padding');
  };
  window.addEventListener('resize', function () { align(); if (cta && own.length) cta.style.setProperty('margin-left', window.innerWidth >= 1100 ? '14px' : 'auto', 'important'); }); align();
  var paint = function () { hd.classList.toggle('solid', window.pageYOffset > 24 || panel.classList.contains('open')); };
  window.addEventListener('scroll', paint, { passive: true }); burger.addEventListener('click', paint); panel.addEventListener('click', paint); paint();

  /* «Наверх» — если на странице нет своей кнопки */
  if (!document.getElementById('toTop')) {
    var up = el('button', 'sn-up', '↑'); up.type = 'button'; up.setAttribute('aria-label', 'Наверх');
    up.addEventListener('click', function () { window.scrollTo({ top: 0, behavior: 'smooth' }); });
    document.body.appendChild(up);
    var f = function () { up.classList.toggle('on', window.pageYOffset > 700); };
    window.addEventListener('scroll', f, { passive: true }); f();
  }
})();
