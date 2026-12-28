seat=''.join(f'<rect x="{70+c*30}" y="{12+r*24}" width="18" height="14" rx="3"/>' for r in range(3) for c in range(9))
D={
'arch':'<svg viewBox="0 0 360 90" aria-hidden="true"><g>'+''.join(f'<rect x="{6+i*60}" y="8" width="46" height="74"/><path d="M{6+i*60} 26h46M{6+i*60} 44h46M{6+i*60} 62h46"/>' for i in range(5))+'<circle cx="334" cy="45" r="16"/></g></svg>',
'aud':f'<svg viewBox="0 0 360 90" aria-hidden="true"><g><rect x="10" y="20" width="26" height="46"/><path d="M50 6v78"/>{seat}</g></svg>',
'pol':'<svg viewBox="0 0 360 90" aria-hidden="true"><g><path d="M8 82 26 10 330 6 350 80Z" stroke-dasharray="8 6"/><path d="M90 24h110v24h-44v26H90z" fill="currentColor" fill-opacity=".16"/><path d="M236 28h56v34h-56z"/>'+''.join(f'<circle cx="{x}" cy="{y}" r="8"/>' for x,y in((52,30),(48,58),(218,66),(316,24),(312,62)))+'</g></svg>',
'work':'<svg viewBox="0 0 360 90" aria-hidden="true"><g>'+''.join(f'<rect x="{14+i*86}" y="26" width="66" height="36"/><circle cx="{30+i*86}" cy="14" r="7"/><circle cx="{64+i*86}" cy="14" r="7"/><circle cx="{30+i*86}" cy="74" r="7"/><circle cx="{64+i*86}" cy="74" r="7"/>' for i in range(4))+'</g></svg>'}
def room(id,n,name,txt,href,cls):
    return f'''<section class="room {cls}" id="{id}" aria-labelledby="{id}-h">
        <i class="door" aria-hidden="true"></i>
        <div class="rm-h"><span class="rm-n">{n}</span><h2 id="{id}-h">{name}</h2></div>
        <p class="rm-t">{txt}</p>
        <div class="rm-d">{D[cls]}<a class="rm-in" href="{href}">Войти&nbsp;→</a></div>
        <div class="rm-go" hidden></div>
      </section>'''
Q=[('buy','Хочу купить здание или участок'),('inv','Нужен расчёт для инвестора'),('team','Руковожу бюро или студией'),('new','Учусь или преподаю'),('pro','Веду проект редевелопмента'),('read','Хочу сначала почитать'),('stud','Уже учусь у&nbsp;вас')]
chips=''.join(f'<button type="button" data-q="{a}" aria-pressed="false">{b}</button>' for a,b in Q)
people=[('kuleshov','Александр Кулешов','Руководитель лаборатории'),('petrenko','Екатерина Петренко','Курс «ИИ в&nbsp;редевелопменте»'),('kostenko','Дарья Костенко','Раздел QGIS'),('popova','Елизавета Попова','Методист')]
pp=''.join(f'<li><img src="images/{a}.jpg" alt="" width="104" height="104" loading="lazy"><b>{b}</b><span>{c}</span></li>' for a,b,c in people)
desc='Лаборатория проектного интеллекта AI2ARCH: изучаем ИИ в архитектуре и девелопменте, проверяем на реальных объектах, учим и внедряем. Выберите задачу и пройдите по плану.'
open('lab.html','w').write(f'''<!doctype html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>План лаборатории AI2ARCH: с чего начать</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="https://ai2arch.ru/lab">
<meta property="og:type" content="website"><meta property="og:title" content="План лаборатории AI2ARCH"><meta property="og:description" content="{desc}"><meta property="og:url" content="https://ai2arch.ru/lab">
<link rel="icon" type="image/x-icon" href="favicon.ico">
<link rel="icon" type="image/png" sizes="32x32" href="favicon-32x32.png">
<link rel="stylesheet" href="/assets/fonts.css">
<style>
:root{{--ink:#0A0F1A;--paper:#F6F4F0;--muted:#5A6070;--gray:#848A9A;--line:#E1DDD5;--navy:#13234B;--cobalt:#2B4FD8;--w:10px;--head:60px}}
*{{box-sizing:border-box}}html{{scroll-behavior:smooth;scroll-padding-top:76px}}
body{{margin:0;padding-top:var(--head);background:var(--paper);color:var(--ink);font:500 16px/1.45 "Inter Tight","Helvetica Neue",Arial,sans-serif;-webkit-font-smoothing:antialiased}}
h1,h2,h3,p,ul,ol,dl,dd{{margin:0;padding:0}}ul,ol{{list-style:none}}a{{color:inherit}}
body > header{{position:fixed;top:0;left:0;right:0;height:var(--head);display:flex;align-items:center;gap:20px;padding:0 20px}}
.wrap{{max-width:1240px;margin:0 auto;padding:0 20px}}
.top{{padding:26px 0 20px;display:grid;gap:10px}}
h1{{font-size:clamp(36px,5.6vw,74px);font-weight:800;line-height:1}}.g{{color:var(--gray)}}
.lead{{max-width:none;font-size:clamp(16px,1.5vw,19px);color:var(--muted)}}
/* план */
.plan{{position:relative;background:var(--ink);padding:var(--w);display:grid;gap:var(--w);margin-bottom:22px}}
.row{{display:grid;gap:var(--w)}}
.room{{position:relative;background:#FBFAF7;padding:20px;display:flex;flex-direction:column;min-height:204px;transition:background .3s,color .3s}}
.rm-h{{display:flex;align-items:baseline;gap:10px}}
.rm-n{{flex:none;width:30px;height:30px;border:1.5px solid currentColor;border-radius:50%;display:inline-flex;align-items:center;justify-content:center;font-size:13px;font-weight:700;align-self:center}}
.room h2{{font-size:clamp(24px,2.5vw,32px);font-weight:800;line-height:1.05}}
.rm-t{{margin-top:8px;max-width:46ch;font-size:15px;line-height:1.4;color:var(--muted)}}
.rm-d{{margin-top:auto;padding-top:14px;display:flex;align-items:flex-end;justify-content:space-between;gap:20px}}
.rm-d svg{{width:min(300px,62%);height:auto;color:var(--ink);opacity:.5}}.rm-d g{{fill:none;stroke:currentColor;stroke-width:1.4}}
.rm-in{{font-weight:700;font-size:15px;text-underline-offset:4px;white-space:nowrap;padding:8px 0}}
.room:hover{{background:#fff}}
.rm-go{{margin-top:auto;padding-top:16px}}
.rm-go strong{{display:block;font-size:clamp(20px,2vw,25px);line-height:1.12;font-weight:800}}
.rm-go p{{margin-top:6px;font-size:15px;line-height:1.4;max-width:48ch}}
.rm-go div{{display:flex;flex-wrap:wrap;align-items:center;gap:10px 18px;margin-top:14px}}
.btn{{display:inline-flex;align-items:center;min-height:46px;padding:0 20px;border:1.5px solid var(--ink);border-radius:999px;background:var(--ink);color:var(--paper);font-weight:700;text-decoration:none}}
.btn:hover{{background:var(--cobalt);border-color:var(--cobalt)}}
.rm-go .alt-l{{font-weight:700;font-size:15px;text-underline-offset:4px}}
.room.on .rm-d{{display:none}}.room.on .rm-t{{color:inherit}}
.arch.on{{background:#E6D9BE}}.aud.on{{background:#EDC3D2}}.pol.on{{background:#BED0EE}}.work.on{{background:var(--navy);color:var(--paper)}}
.work.on .btn{{background:var(--paper);color:var(--ink);border-color:var(--paper)}}.work.on .btn:hover{{background:#BED0EE}}
.plan.go .room:not(.on){{opacity:1;color:#6B7080}}.plan.go .room:not(.on) h2{{color:#6B7080}}
.hall{{position:relative;background:var(--paper);padding:34px 24px}}
.hall b{{display:block;font-size:clamp(20px,2.1vw,26px);font-weight:800;line-height:1.1;margin-bottom:14px}}
.chips{{display:flex;flex-wrap:wrap;gap:8px}}
.chips button{{min-height:44px;padding:8px 16px;border:1.5px solid var(--ink);border-radius:999px;background:#fff;color:var(--ink);font-family:inherit;font-size:15px;font-weight:700;line-height:1.2;cursor:pointer;text-align:left}}
.chips button:hover{{background:#E9E5DD}}.chips button[aria-pressed=true]{{background:var(--ink);color:var(--paper)}}
:focus-visible{{outline:3px solid var(--cobalt);outline-offset:2px}}
.door,.entry{{position:absolute;background:var(--paper)}}
.route{{position:absolute;inset:0;width:100%;height:100%;pointer-events:none;overflow:visible;display:none;opacity:0}}.plan.go .route{{opacity:1}}
.route path{{fill:none;stroke:var(--cobalt);stroke-width:4;stroke-linejoin:round;stroke-linecap:round}}.route circle{{fill:var(--cobalt)}}
@media (min-width:900px){{
  .row.a{{grid-template-columns:5fr 7fr}}.row.b{{grid-template-columns:7fr 5fr}}
  .door{{width:70px;height:var(--w);right:60px}}
  .row.a .door{{bottom:calc(var(--w)*-1)}}.row.b .door{{top:calc(var(--w)*-1)}}
  .entry{{left:calc(var(--w)*-1);top:50%;width:var(--w);height:70px;transform:translateY(-50%)}}
  .hall{{padding:32px 40px 32px 64px}}
  .route{{display:block}}
}}
@media (max-width:899px){{.hall{{order:-1;padding:22px 16px}}.door,.entry{{display:none}}.room{{min-height:0;padding:16px}}.rm-d svg{{width:58%}}}}
.hint{{font-size:14px;color:var(--muted);margin-bottom:64px}}
/* метод */
.sec{{padding:56px 0;border-top:1.5px solid var(--ink)}}
.sec h2.t{{font-size:clamp(30px,4.2vw,54px);font-weight:800;line-height:1.02;margin-bottom:28px;text-wrap:balance}}
.steps{{display:grid;gap:0}}
.steps li{{display:grid;grid-template-columns:44px minmax(0,1fr);gap:4px 14px;padding:20px 0;border-top:1px solid #CFC9BD}}
.steps em{{font-style:normal;font-weight:800;color:var(--cobalt);font-size:17px;padding-top:3px}}
.steps h3{{font-size:23px;font-weight:800;line-height:1.15}}
.steps p{{grid-column:2;color:var(--muted);max-width:60ch}}.steps a{{grid-column:2;font-weight:700;text-underline-offset:4px;width:max-content;max-width:100%}}
@media (min-width:900px){{.steps{{grid-template-columns:repeat(4,minmax(0,1fr));gap:28px}}.steps li{{display:flex;flex-direction:column;align-items:flex-start;border-top:4px solid var(--ink);padding:16px 0 0}}.steps a{{margin-top:auto;padding-top:14px}}}}
.dark{{background:var(--navy);color:var(--paper);border:0}}
.nums{{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:28px 24px}}
.nums dt{{font-size:clamp(34px,4.6vw,60px);font-weight:800;line-height:1;letter-spacing:-.025em;white-space:nowrap}}
.nums dd{{margin-top:8px;font-size:15px;line-height:1.35;color:#C9D1E6;max-width:26ch}}
.nums div{{display:flex;flex-direction:column}}
@media (min-width:900px){{.nums{{grid-template-columns:repeat(5,auto);justify-content:space-between}}}}
.src{{margin-top:30px;font-size:14px;color:#C9D1E6;max-width:78ch}}
.ppl{{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:24px}}
.ppl img{{width:104px;height:104px;object-fit:cover;border-radius:12px;display:block;margin-bottom:12px}}
.ppl b{{display:block;font-size:18px;font-weight:800;line-height:1.15}}.ppl span{{display:block;margin-top:4px;font-size:14.5px;color:var(--muted)}}
@media (min-width:900px){{.ppl{{grid-template-columns:repeat(4,minmax(0,1fr))}}}}
footer{{border-top:1px solid var(--line);padding:26px 0 40px;font-size:14px;color:var(--muted)}}footer .wrap{{display:flex;flex-wrap:wrap;gap:8px 28px;justify-content:space-between}}
@media (prefers-reduced-motion:reduce){{html{{scroll-behavior:auto}}*{{transition:none!important}}}}
</style>
<link rel="stylesheet" href="/assets/polish.css">
</head>
<body>
<header><a href="/">AI2ARCH</a><a class="head-apply" href="https://t.me/alkuleshov" target="_blank" rel="noopener">Задать вопрос</a></header>
<main>
<div class="wrap">
  <div class="top">
    <h1>Лаборатория <span class="g">проектного интеллекта</span></h1>
    <p class="lead">Исследуем ИИ в&nbsp;архитектуре, девелопменте и&nbsp;дизайне. Из&nbsp;проверенного делаем услуги и&nbsp;учебные программы.</p>
  </div>
  <div class="plan" id="plan">
    <div class="row a">
      {room('r-arch','1','Архив','Здесь лежит то, что уже проверили: приёмы, промпты и&nbsp;сервисы.','/53','arch')}
      {room('r-aud','2','Аудитория','Образовательный портал: пять уровней владения ИИ, курсы ЮФУ с&nbsp;удостоверением и&nbsp;пособия.','/edu','aud')}
    </div>
    <div class="hall"><i class="entry" aria-hidden="true"></i>
      <b>С&nbsp;чем вы пришли?</b>
      <div class="chips" role="group" aria-label="С чем вы пришли">{chips}</div>
    </div>
    <div class="row b">
      {room('r-pol','3','Полигон','Разбираем участки и&nbsp;здания: что разрешено, что мешает и&nbsp;какая цена окупается.','/object','pol')}
      {room('r-work','4','Мастерская','Ставим ИИ в&nbsp;работу проектного бюро: СНГ и&nbsp;онлайн.','/corp','work')}
    </div>
    <svg class="route" aria-hidden="true"><path/><circle r="7"/></svg>
  </div>
  <p class="hint" id="hint" aria-live="polite">Выберите задачу, и&nbsp;план покажет, куда пройти.</p>
</div>

<section class="sec"><div class="wrap">
  <h2 class="t">Сначала проверяем на&nbsp;себе, <span class="g">потом учим</span></h2>
  <ol class="steps">
    <li><em>1</em><h3>Изучаем</h3><p>Пробуем сервисы и&nbsp;промпты на&nbsp;задачах архитектора. Рабочее попадает в&nbsp;открытый гайд.</p><a href="/53">Гайд «53&nbsp;способа»</a></li>
    <li><em>2</em><h3>Проверяем на&nbsp;объектах</h3><p>Считаем реальные здания: ограничения, рынок, сценарии и&nbsp;цену входа. У&nbsp;каждой цифры есть источник.</p><a href="/object-sample">Образец паспорта</a></li>
    <li><em>3</em><h3>Учим</h3><p>Проверенное становится программой. Слушатели ведут свой проект и&nbsp;защищают его.</p><a href="/archi#student-projects">Работы слушателей</a></li>
    <li><em>4</em><h3>Внедряем</h3><p>Бюро получает пособие, инструменты и&nbsp;правила работы с&nbsp;ИИ для своей команды.</p><a href="/corp/sreda">Рабочая среда бюро</a></li>
  </ol>
</div></section>

<section class="sec dark"><div class="wrap">
  <h2 class="t">Практика, на&nbsp;которой всё построено</h2>
  <dl class="nums">
    <div><dt>80+</dt><dd>проектов городской среды и&nbsp;общественных пространств</dd></div>
    <div><dt>17&nbsp;000&nbsp;м²</dt><dd>концепций редевелопмента</dd></div>
    <div><dt>5&nbsp;000&nbsp;м²</dt><dd>запущенных пространств кластеров</dd></div>
    <div><dt>22</dt><dd>слушателя в&nbsp;трёх потоках 2026&nbsp;года</dd></div>
    <div><dt>2</dt><dd>программы повышения квалификации ЮФУ</dd></div>
  </dl>
  <p class="src">Проекты, концепции и&nbsp;кластеры&nbsp;— практика руководителя лаборатории Александра Кулешова: 15+&nbsp;лет в&nbsp;архитектуре и&nbsp;девелопменте, трекер акселераторов в&nbsp;России и&nbsp;Казахстане.</p>
</div></section>

<section class="sec" style="border:0"><div class="wrap">
  <h2 class="t">Кто работает <span class="g">в&nbsp;лаборатории</span></h2>
  <ul class="ppl">{pp}</ul>
</div></section>
</main>
<footer><div class="wrap"><span>AI2ARCH · 2026 · Лаборатория проектного интеллекта</span><span><a href="/object-offer">Оферта</a> · <a href="https://t.me/ai2arch" target="_blank" rel="noopener">Telegram-канал</a></span></div></footer>
<script>
(function(){{
  var R={{
    buy:['r-pol','Скрининг объекта за 15 000 ₽','За неделю узнаете, что разрешено, где риски и до какой цены покупка окупается.','/object','Заказать скрининг','/object-sample','Посмотреть образец'],
    inv:['r-pol','Паспорт объекта от 150 000 ₽','Рынок, 3–4 сценария, финмодель и предельная цена входа. Срок 2–3 недели.','/object-calc','Рассчитать стоимость','/object-sample','Посмотреть образец'],
    team:['r-work','Обучение команды на ваших проектах','Соберите программу в конструкторе: стоимость видна сразу. После обучения можно поставить рабочую среду или агента.','/corp','Собрать программу','/corp/sreda','Рабочая среда'],
    'new':['r-aud','Курс «ИИ в архитектуре», 5 000 ₽','22 академических часа с нуля. Итог: проект по своему участку и презентация.','/archi','Открыть курс','/53','Начать с гайда'],
    pro:['r-aud','Курс «ИИ в редевелопменте», 18 900 ₽','72 академических часа. Доводите реальный объект до концепции с расчётами.','/redev','Открыть курс','/object','Заказать анализ у нас'],
    read:['r-arch','Гайд «53 способа», бесплатно','Готовые промпты и сервисы: от анализа территории до подачи проекта.','/53','Открыть гайд','https://t.me/ai2arch','Telegram-канал'],
    stud:['r-aud','Ваши пособия','Вход по паролю, который вы получили в чате потока.','/archi-guide','ИИ в архитектуре','/redev-guide','ИИ в редевелопменте']
  }};
  var plan=document.getElementById('plan'),hall=plan.querySelector('.hall'),svg=plan.querySelector('.route'),path=svg.querySelector('path'),dot=svg.querySelector('circle'),hint=document.getElementById('hint'),cur=null;
  var calm=matchMedia('(prefers-reduced-motion:reduce)').matches;
  function nb(t){{return t.replace(/(\\d) (?=\\d{{3}})/g,'$1\\u00a0').replace(/ ₽/g,'\\u00a0₽').replace(/(^| )(и|в|с|на|по|до|от|или|3–4|2–3|22|72) /g,'$1$2\\u00a0')}}
  function route(room,anim){{
    var p=plan.getBoundingClientRect(),h=hall.getBoundingClientRect(),d=room.querySelector('.door').getBoundingClientRect(),up=d.top<h.top+2;
    if(!d.width)return;
    var x0=4,y0=h.top-p.top+h.height/2,x1=32,y=up?h.top-p.top+18:h.bottom-p.top-18,x=d.left-p.left+d.width/2,y2=up?d.top-p.top-24:d.bottom-p.top+24;
    path.setAttribute('d','M'+x0+' '+y0+'H'+x1+'V'+y+'H'+x+'V'+y2);dot.setAttribute('cx',x);dot.setAttribute('cy',y2);
    path.style.transition='none';path.style.strokeDasharray='';path.style.strokeDashoffset='';
    if(anim&&!calm){{var L=path.getTotalLength();path.style.strokeDasharray=L;path.style.strokeDashoffset=L;dot.style.opacity=0;path.getBoundingClientRect();path.style.transition='stroke-dashoffset .7s ease';path.style.strokeDashoffset=0;setTimeout(function(){{dot.style.opacity=1}},650)}}else dot.style.opacity=1;
  }}
  function el(t,c,x){{var e=document.createElement(t);if(c)e.className=c;if(x)e.textContent=nb(x);return e}}
  function pick(q){{
    var r=R[q];if(!r)return;
    plan.querySelectorAll('.room').forEach(function(m){{m.classList.remove('on');m.querySelector('.rm-go').hidden=true}});
    plan.querySelectorAll('[data-q]').forEach(function(b){{b.setAttribute('aria-pressed',String(b.dataset.q===q))}});
    var room=document.getElementById(r[0]),g=room.querySelector('.rm-go'),row=el('div'),a=el('a','btn',r[4]),b=el('a','alt-l',r[6]);
    a.href=r[3];b.href=r[5];row.appendChild(a);row.appendChild(b);
    g.textContent='';g.appendChild(el('strong','',r[1]));g.appendChild(el('p','',r[2]));g.appendChild(row);g.hidden=false;
    room.classList.add('on');plan.classList.add('go');cur=room;
    hint.textContent=nb('Вам в помещение '+room.querySelector('.rm-n').textContent+', «'+room.querySelector('h2').textContent+'». '+r[1]+'.');
    if(innerWidth<900)room.scrollIntoView({{behavior:calm?'auto':'smooth',block:'start'}});else{{route(room,true);var b0=room.getBoundingClientRect();if(b0.bottom>innerHeight||b0.top<70)scrollBy({{top:b0.bottom>innerHeight?b0.bottom-innerHeight+16:b0.top-76,behavior:calm?'auto':'smooth'}})}}
  }}
  plan.addEventListener('click',function(e){{var b=e.target.closest('[data-q]');if(b)pick(b.dataset.q)}});
  addEventListener('resize',function(){{if(cur)route(cur,false)}});
}})();
</script>
<script src="/assets/site-nav.js" defer></script>
</body>
</html>
''')
open('portal.html','w').write('<!doctype html><html lang="ru"><meta charset="utf-8"><title>Лаборатория AI2ARCH</title><meta name="robots" content="noindex"><link rel="canonical" href="https://ai2arch.ru/edu"><meta http-equiv="refresh" content="0; url=/edu"><p><a href="/edu">Перейти на образовательный портал</a></p></html>\n')
