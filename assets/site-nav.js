/* Общая шапка внутренних страниц — по образцу главной.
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
  header.sn .sn-dd > .sn-t{display:block;box-sizing:border-box;height:36px;line-height:20px!important;margin:0;-webkit-appearance:none;appearance:none;font:700 14px "Inter Tight",Arial,sans-serif;letter-spacing:-.01em;color:#0A0F1A!important;text-decoration:none!important;background:none!important;border:0;padding:8px 0;cursor:pointer;white-space:nowrap;box-shadow:none!important;transform:none!important}\
  header.sn .sn-dd > .sn-t:hover,header.sn .sn-dd > .sn-t.on{text-decoration:underline!important;text-underline-offset:4px}\
  header.sn .sn-dd{position:relative}\
  header.sn .sn-m{position:absolute;top:100%;left:-16px;min-width:270px;max-height:calc(100vh - 80px);overflow:auto;background:#FBFAF7!important;border:1px solid #0A0F1A;border-radius:12px;box-shadow:0 10px 30px rgba(10,15,26,.14);padding:8px 6px;display:none}\
  header.sn .sn-dd:hover .sn-m,header.sn .sn-dd:focus-within .sn-m{display:block}\
  header.sn .sn-m a,header.sn .sn-p a{display:block;padding:9px 10px;border-radius:8px;font:700 14px "Inter Tight",Arial,sans-serif;color:#0A0F1A!important;text-decoration:none!important;background:none;white-space:nowrap}\
  header.sn .sn-m a:hover,header.sn .sn-p a:hover{background:#F1E1E7!important}\
  header.sn .sn-cta{margin:0 0 0 auto!important;display:inline-flex!important;align-items:center;justify-content:center;gap:8px;min-height:38px!important;height:38px;width:auto!important;padding:0 14px!important;border:1.5px solid #0A0F1A!important;border-radius:999px!important;background:#0A0F1A!important;color:#F6F4F0!important;font:700 13.5px "Inter Tight",Arial,sans-serif!important;white-space:nowrap;text-decoration:none!important;cursor:pointer}\
  header.sn .sn-cta:hover{background:#2B4FD8!important;border-color:#2B4FD8!important}\
  header.sn .sn-burger{flex:none;width:38px;height:38px;border:1.5px solid #0A0F1A;border-radius:10px;background:transparent;cursor:pointer;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:4px;padding:0}\
  header.sn .sn-burger i{width:16px;height:2px;background:#0A0F1A;display:block}\
  header.sn .sn-p{position:absolute;top:100%;left:0;right:0;max-height:calc(100vh - var(--sn-h));overflow:auto;background:#F6F4F0!important;border:0;border-bottom:1px solid #0A0F1A;padding:8px 10px 18px!important;margin:0;display:none;gap:0;flex-direction:column;align-items:stretch;height:auto!important;width:auto!important;box-sizing:border-box}\
  header.sn .sn-p.open{display:flex!important}\
  header.sn .sn-p a{flex:none;font-size:16px;padding:11px 10px;white-space:normal}\
  header.sn small.sn-h{display:block;margin:8px 10px 2px;padding-top:10px;border-top:1px solid #E1DDD5;font:800 10.5px "Inter Tight",Arial,sans-serif;letter-spacing:.07em;text-transform:uppercase;color:#5A6070}\
  header.sn .sn-m a b,header.sn .sn-p a b{display:block;font-weight:800;color:#0A0F1A!important}\
  header.sn .sn-m a span,header.sn .sn-p a span{display:block;margin-top:2px;font-size:12px;font-weight:600;color:#5A6070!important}\
  header.sn .sn-m [aria-current="page"],header.sn .sn-p [aria-current="page"]{background:#E9E5DD!important}\
  .sn-up{position:fixed;right:max(16px,env(safe-area-inset-right,0px));bottom:max(16px,env(safe-area-inset-bottom,0px));z-index:70;width:44px;height:44px;border:0;border-radius:50%;background:#0A0F1A;color:#F6F4F0;font:800 20px/1 "Inter Tight",Arial,sans-serif;cursor:pointer;opacity:0;visibility:hidden;transition:opacity .2s,visibility .2s}\
  .sn-up.on{opacity:1;visibility:visible}.sn-up:hover{background:#2B4FD8}\
  @media (max-width:900px){body.dir-corp .sn-up{bottom:92px}}\
  @media print{.sn-up{display:none!important}}\
  @media (max-width:420px){header.sn .logo .bt b{font-size:15px!important}header.sn{gap:8px}header.sn .sn-cta{padding:0 10px!important;font-size:12px!important}}\
  @media (max-width:359px){header.sn .logo .bt{display:none}}\
  @media (min-width:1100px){header.sn .logo .bt small{display:block}header.sn .sn-nav{display:flex}header.sn .sn-cta{margin-left:8px!important}header.sn .sn-burger,header.sn .sn-p{display:none!important}}\
  @media print{html body > header.sn{display:none!important}}';

  /* Карта портала: [адрес, название, пояснение]. Первая строка раздела — его главная страница. */
  var map = [
    ['Скрининг объекта', '/object', [
      ['/object', 'Скрининг и паспорт объекта', 'Услуга · от 15 000 ₽'],
      ['/object-sample', 'Образец паспорта', 'Посмотреть, что получите'],
      ['/object-calc', 'Стоимость паспорта', 'Калькулятор'],
      ['/calc/', 'Какая функция подойдёт зданию', 'Быстрый расчёт · бесплатно']]],
    ['Для бюро', '/corp', [
      ['/corp', 'Обучение команды', 'Программы и конструктор'],
      ['/corp/sreda', 'Рабочая среда бюро', 'Пособие и инструменты · демо'],
      ['/corp/agent', 'Агент под процесс', 'Внедрение под ключ']]],
    ['Обучение', '/edu', [
      ['/edu', 'Образовательный портал', 'С какого уровня начать'],
      ['/archi', 'ИИ в архитектуре', 'Ступень 1 · 5 000 ₽'],
      ['/redev', 'ИИ в редевелопменте', 'Ступень 2 · 18 900 ₽'],
      ['/archi-guide', 'Пособие ступени 1', 'Слушателям · по паролю'],
      ['/redev-guide', 'Пособие ступени 2', 'Слушателям · по паролю'],
      ['/feedback/', 'Оставить отзыв', 'Выпускникам']]],
    ['Лаборатория', '/lab', [
      ['/lab', 'План лаборатории', 'Чем занимаемся и с чего начать'],
      ['/53', 'Гайд «53 способа»', 'Листать или скачать · бесплатно'],
      ['https://t.me/ai2arch', 'Канал «Темно-синий» ↗', 'Telegram']]]
  ];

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

  function drop(title, href, list) {
    var d = el('div', 'sn-dd'), m = el('div', 'sn-m'), b;
    if (href) { b = document.createElement('a'); b.href = href; }
    else { b = document.createElement('button'); b.type = 'button'; }
    b.className = 'sn-t'; b.textContent = title + ' ▾'; b.setAttribute('aria-haspopup', 'true');
    if (href && list.some(function (x) { return same(x[0]); })) b.classList.add('on');
    list.forEach(function (x) { m.appendChild(link(x[0], x[1], x[2])); });
    d.appendChild(b); d.appendChild(m); return d;
  }
  var nav = el('nav', 'sn-nav sn-i'); nav.setAttribute('aria-label', 'Сайт');
  map.forEach(function (g) { nav.appendChild(drop(g[0], g[1], g[2])); });
  if (own.length) nav.appendChild(drop('На странице', '', own));

  var panel = el('nav', 'sn-p sn-i'); panel.id = 'snPanel'; panel.setAttribute('aria-label', 'Меню');
  function group(title, list) {
    if (!list.length) return;
    if (title) { var h = el('small', 'sn-h'); h.textContent = title; panel.appendChild(h); }
    list.forEach(function (x) { panel.appendChild(link(x[0], x[1], x[2])); });
  }
  group('На этой странице', own);
  group('AI2ARCH', [['/', 'Главная'], ['/lab', 'Лаборатория']]);
  map.forEach(function (g) { group(g[0], g[2]); });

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

  /* «Вы здесь»: в каком помещении лаборатории страница и куда логично пройти дальше */
  var ROOM = { arch: ['Архив', 'исследования и открытые материалы'], aud: ['Аудитория', 'образовательный портал лаборатории'],
               pol: ['Полигон', 'анализ участков и зданий'], work: ['Мастерская', 'внедрение ИИ в бюро'] };
  var NEXT = {
    '/53': ['arch', 'Хотите отработать это на своём участке?', 'Курс «ИИ в архитектуре» ведёт от данных до презентации за 2,5 недели.', '/archi', 'Открыть курс'],
    '/archi': ['aud', 'Хотите считать экономику проекта?', 'На второй ступени доводите реальный объект до концепции с расчётами.', '/redev', 'Вторая ступень'],
    '/redev': ['aud', 'Объект есть, а разбирать самому некогда?', 'Сделаем анализ за вас и покажем, до какой цены он окупается.', '/object', 'Скрининг объекта'],
    '/object': ['pol', 'Хотите научиться считать объекты сами?', 'Тот же метод разбираем на курсе «ИИ в редевелопменте».', '/redev', 'Открыть курс'],
    '/object-sample': ['pol', 'Нужен такой же разбор вашего объекта?', 'Начните со скрининга: неделя и 15 000 ₽.', '/object', 'Заказать скрининг'],
    '/object-calc': ['pol', 'Рано для паспорта?', 'Скрининг за 15 000 ₽ покажет, стоит ли идти дальше.', '/object', 'Скрининг объекта'],
    '/calc': ['pol', 'Нужны цифры по реальному рынку?', 'Проверим документы, ограничения и цену входа за неделю.', '/object', 'Скрининг объекта'],
    '/corp': ['work', 'Команда обучена. Что останется в бюро?', 'Рабочая среда: пособие с правилами и пять инструментов на вашем сервере.', '/corp/sreda', 'Рабочая среда'],
    '/corp/sreda': ['work', 'Есть процесс, который повторяется каждый проект?', 'Его может взять на себя агент, с замером часов до и после.', '/corp/agent', 'Агент под процесс'],
    '/corp/agent': ['work', 'Команда ещё не работает с ИИ?', 'Начните с обучения на своих проектах.', '/corp', 'Обучение команды']
  };
  var nx = NEXT[path.replace(/\/$/, '')], foot = document.querySelector('body > footer') || document.querySelector('footer');
  if (nx) {
    var st2 = document.createElement('style');
    st2.textContent = '.sn-room{background:#F6F4F0;border-top:1.5px solid #0A0F1A;color:#0A0F1A;font-family:"Inter Tight","Helvetica Neue",Arial,sans-serif}' +
      '.sn-room>div{max-width:1200px;margin:0 auto;padding:40px 24px;box-sizing:border-box;display:grid;gap:24px 48px}' +
      '.sn-room .rp{display:flex;align-items:center;gap:18px;text-decoration:none!important;color:#0A0F1A!important}' +
      '.sn-room .rp svg{flex:none;width:112px;height:76px}.sn-room .rp b{display:block;font-size:18px;font-weight:800;line-height:1.2}' +
      '.sn-room .rp span span{display:block;margin-top:3px;font-size:14px;line-height:1.35;color:#5A6070}.sn-room .rp u{display:block;margin-top:6px;font-size:14px;font-weight:700;text-underline-offset:4px}' +
      '.sn-room h2{margin:0!important;font-size:clamp(24px,3vw,36px)!important;font-weight:800!important;line-height:1.08!important;color:#0A0F1A!important;text-wrap:balance}' +
      '.sn-room p{margin:8px 0 16px!important;font-size:16px!important;line-height:1.4!important;color:#5A6070!important;max-width:56ch}' +
      '.sn-room .rb{display:inline-flex;align-items:center;min-height:46px;padding:0 20px;border-radius:999px!important;background:#0A0F1A!important;color:#F6F4F0!important;font-size:15px;font-weight:700;text-decoration:none!important}.sn-room .rb:hover{background:#2B4FD8!important}' +
      '@media (min-width:900px){.sn-room>div{grid-template-columns:minmax(0,1.5fr) minmax(0,1fr);align-items:center}}@media print{.sn-room{display:none}}';
    document.head.appendChild(st2);
    var C = { arch: '#E6D9BE', aud: '#EDC3D2', pol: '#BED0EE', work: '#13234B' }, r = nx[0];
    var fill = function (k) { return k === r ? C[k] : '#FBFAF7'; };
    var bx = el('section', 'sn-room', '<div><div><h2></h2><p></p><a class="rb"></a></div><a class="rp" href="/lab"><svg viewBox="0 0 112 76" aria-hidden="true"><path fill="#0A0F1A" d="M0 0h112v76H0z"/>' +
      '<path fill="' + fill('arch') + '" d="M4 4h42v24H4z"/><path fill="' + fill('aud') + '" d="M50 4h58v24H50z"/><path fill="#F6F4F0" d="M0 32h108v12H0z"/><path fill="' + fill('pol') + '" d="M4 48h58v24H4z"/><path fill="' + fill('work') + '" d="M66 48h42v24H66z"/></svg><span><b></b><span></span><u>План лаборатории</u></span></a></div>');
    var nbs = function (t) { return t.replace(/(\d) (?=\d{3})/g, '$1\u00a0').replace(/ ₽/g, '\u00a0₽').replace(/(^| )(и|в|с|на|до|за|не|от) /g, '$1$2\u00a0'); };
    bx.setAttribute('aria-label', 'Куда дальше');
    bx.querySelector('h2').textContent = nbs(nx[1]); bx.querySelector('p').textContent = nbs(nx[2]);
    var go = bx.querySelector('.rb'); go.href = nx[3]; go.textContent = nx[4];
    bx.querySelector('.rp b').textContent = 'Вы здесь: ' + ROOM[r][0]; bx.querySelector('.rp span span').textContent = nbs(ROOM[r][1]);
    if (foot) foot.parentNode.insertBefore(bx, foot); else document.body.appendChild(bx);
  }

  /* «Наверх» — если на странице нет своей кнопки */
  if (!document.getElementById('toTop')) {
    var up = el('button', 'sn-up', '↑'); up.type = 'button'; up.setAttribute('aria-label', 'Наверх');
    up.addEventListener('click', function () { window.scrollTo({ top: 0, behavior: 'smooth' }); });
    document.body.appendChild(up);
    var f = function () { up.classList.toggle('on', window.pageYOffset > 700); };
    window.addEventListener('scroll', f, { passive: true }); f();
  }
})();
