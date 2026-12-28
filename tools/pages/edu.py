F=[(1,'Знакомство','Задаёте вопросы чату и&nbsp;понимаете, где модели ошибаются.','Гайд «53&nbsp;способа»','бесплатно','/53','Открыть гайд','#E6D9BE','#0A0F1A'),
(2,'Прикладной пользователь','Пишете промпты под задачи профессии и&nbsp;проверяете результат.','Курс «ИИ в&nbsp;архитектуре»','5&nbsp;000&nbsp;₽ · 22&nbsp;ак.&nbsp;часа','/archi','Открыть курс','#EDC3D2','#0A0F1A'),
(3,'Рабочий процесс','Собираете цепочку сервисов: структура, таблица, расчёт, проверка.','Курс «ИИ в&nbsp;редевелопменте»','18&nbsp;900&nbsp;₽ · 72&nbsp;ак.&nbsp;часа','/redev','Открыть курс','#2B4FD8','#F6F4F0'),
(4,'Автоматизация','Подключаете ИИ к&nbsp;Revit, SketchUp и&nbsp;Blender, строите повторяемые сценарии.','Коннекторы ИИ для бюро','от&nbsp;12&nbsp;000&nbsp;₽ · с&nbsp;командой','/corp','Собрать программу','#13234B','#F6F4F0'),
(5,'Свои ИИ-инструменты','У&nbsp;бюро есть собственные сервисы и&nbsp;агенты на&nbsp;базе моделей.','Агент под процесс бюро','от&nbsp;150&nbsp;000&nbsp;₽ · внедрение','/corp/agent','Как это устроено','#0A0F1A','#F6F4F0')]
fl=''.join(f'''<li class="fl" data-n="{n}" style="--c:{c};--t:{t}"><button type="button" class="here" aria-pressed="false"><span class="fn">{n}</span><span class="ft"><b>{a}</b><small>{d}</small></span></button>
<svg class="st" viewBox="0 0 120 100" preserveAspectRatio="none" aria-hidden="true"><path d="M6 100V84H24V68H42V52H60V36H78V20H96V4H120" vector-effect="non-scaling-stroke"/></svg>
<a class="fp" href="{h}"><span><b>{p}</b><small>{pr}</small></span><em>{btn}</em></a></li>''' for n,a,d,p,pr,h,btn,c,t in F)
W=[('katarsis-4','«Катарсис»','Анастасия, студентка НИУ&nbsp;МГСУ','Спортивно-игровой комплекс, Ейск'),('donskaya-4','«Донская природа»','Александра, ЮФУ','Общественное пространство и&nbsp;детский парк'),('pionerskaya-1','Пионерская роща','Татьяна, архитектор','Благоустройство, Новороссийск'),('vual-5','«Вуаль»','Ангелина, студентка ЮФУ&nbsp;ААИ','Парк виноделов, хутор Семигорский')]
wk=''.join(f'<li><img src="images/reviews/{i}.jpg" alt="Проект {a.replace("&nbsp;"," ")}" width="1600" height="900" loading="lazy"><b>{a}</b><span>{r}</span><small>{w}</small></li>' for i,a,w,r in W)
desc='Образовательный портал лаборатории AI2ARCH: пять уровней владения ИИ для архитекторов, девелоперов и преподавателей, курсы ЮФУ с удостоверением и открытые материалы.'
lab=open('tools/pages/lab.py').read(); a=lab.index('<style>')+7; b=lab.index('/* план */'); base=lab[a:b].replace('{{','{').replace('}}','}')
open('edu.html','w').write(f'''<!doctype html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Образовательный портал AI2ARCH: ИИ в архитектуре и девелопменте</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="https://ai2arch.ru/edu">
<meta property="og:type" content="website"><meta property="og:title" content="Образовательный портал AI2ARCH"><meta property="og:description" content="{desc}"><meta property="og:url" content="https://ai2arch.ru/edu">
<link rel="icon" type="image/x-icon" href="favicon.ico">
<link rel="icon" type="image/png" sizes="32x32" href="favicon-32x32.png">
<link rel="stylesheet" href="/assets/fonts.css">
<link rel="stylesheet" href="/assets/direction.css">
<style>{base}
.from{{font-size:15px;font-weight:700}}.from a{{text-underline-offset:4px}}
.ask{{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:baseline;gap:4px 24px;margin:10px 0 14px}}.ask b{{font-size:clamp(20px,2.1vw,26px);font-weight:800}}.ask span{{font-size:15px;color:var(--muted)}}
.house{{display:flex;flex-direction:column;border:var(--w) solid var(--ink);background:var(--ink);gap:var(--w)}}
.fl{{background:#FBFAF7;display:grid;grid-template-columns:minmax(0,1fr);transition:background .3s}}
.here{{display:grid;grid-template-columns:44px minmax(0,1fr);gap:14px;align-items:start;padding:16px;border:0;background:none;color:inherit;font:inherit;text-align:left;cursor:pointer}}
.fn{{width:44px;height:44px;border:1.5px solid currentColor;border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:19px;font-weight:800}}
.ft b{{display:block;font-size:clamp(19px,1.8vw,23px);font-weight:800;line-height:1.12}}.ft small{{display:block;margin-top:5px;font-size:15px;line-height:1.35;color:var(--muted)}}
.st{{display:none}}
.fp{{display:flex;justify-content:space-between;align-items:center;gap:14px;padding:12px 16px 16px;text-decoration:none;color:inherit}}
.fp b{{display:block;font-size:17px;font-weight:800;line-height:1.2}}.fp small{{display:block;margin-top:3px;font-size:14.5px;color:var(--muted)}}
.fp em{{flex:none;font-style:normal;font-size:14.5px;font-weight:700;padding:10px 16px;border:1.5px solid currentColor;border-radius:999px}}
.fp:hover em{{background:var(--ink);color:var(--paper)}}
.fl.me{{background:#E9E5DD}}.fl.me .fn{{background:var(--ink);color:var(--paper)}}
.fl.next{{background:var(--c);color:var(--t)}}.fl.next small{{color:inherit}}.fl.next .fp em{{background:var(--paper);color:var(--ink);border-color:var(--paper)}}
@media (max-width:420px){{.fp{{flex-wrap:wrap}}}}
@media (min-width:900px){{.house{{flex-direction:column-reverse;border-bottom-width:18px}}.fl{{grid-template-columns:minmax(0,1.15fr) 120px minmax(0,1.25fr);min-height:104px}}.here{{padding:18px 20px;align-items:center}}.fp{{padding:18px 22px}}
.st{{display:block;width:120px;height:100%;min-height:104px;border-left:1px solid var(--line);border-right:1px solid var(--line)}}.st path{{fill:none;stroke:#B9B3A6;stroke-width:2}}.fl.me .st path{{stroke:var(--cobalt);stroke-width:5}}.fl.next .st{{border-color:transparent}}.fl.next .st path{{stroke:currentColor;opacity:.35}}}}
.hint{{font-size:15px;font-weight:600;margin:16px 0 60px;min-height:1.5em}}
.sec{{padding:56px 0;border-top:1.5px solid var(--ink)}}.sec h2.t{{font-size:clamp(30px,4.2vw,54px);font-weight:800;line-height:1.02;margin-bottom:26px;text-wrap:balance}}
.dark{{background:var(--navy);color:var(--paper);border:0}}.dark .g{{color:#BED0EE}}
.how{{display:grid;gap:24px}}.how h3{{font-size:22px;font-weight:800;line-height:1.15}}.how p{{margin-top:8px;color:#C9D1E6;max-width:44ch}}
.how a{{display:inline-block;margin-top:10px;font-weight:700;text-underline-offset:4px}}
.wk{{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:24px 16px}}.wk img{{display:block;width:100%;height:auto;aspect-ratio:16/9;object-fit:cover;border-radius:12px;margin-bottom:12px}}
.wk b{{display:block;font-size:18px;font-weight:800;line-height:1.2}}.wk span,.wk small{{display:block;margin-top:4px;font-size:14.5px;line-height:1.35}}.wk small{{color:var(--muted)}}
.more{{display:inline-flex;margin-top:28px}}
.in{{display:grid;gap:14px}}.in a{{display:block;padding:20px;border:1.5px solid var(--ink);border-radius:16px;background:#FBFAF7;text-decoration:none}}.in a:hover{{background:#E9E5DD}}
.in b{{display:block;font-size:19px;font-weight:800;line-height:1.15}}.in span{{display:block;margin-top:6px;font-size:14.5px;color:var(--muted)}}
.btn{{display:inline-flex;align-items:center;min-height:46px;padding:0 20px;border:1.5px solid var(--ink);border-radius:999px;background:var(--ink);color:var(--paper);font-weight:700;text-decoration:none}}.btn:hover{{background:var(--cobalt);border-color:var(--cobalt)}}
.shot{{margin:0}}
@media (min-width:900px){{.how{{grid-template-columns:repeat(3,minmax(0,1fr));gap:40px}}.wk{{grid-template-columns:repeat(4,minmax(0,1fr))}}.in{{grid-template-columns:repeat(2,minmax(0,1fr))}}}}
@media (min-width:1100px){{.in{{grid-template-columns:repeat(4,minmax(0,1fr))}}}}
footer{{border-top:1px solid var(--line);padding:26px 0 40px;font-size:14px;color:var(--muted)}}footer .wrap{{display:flex;flex-wrap:wrap;gap:8px 28px;justify-content:space-between}}
</style>
<link rel="stylesheet" href="/assets/polish.css">
</head>
<body>
<header><a href="/">AI2ARCH</a><nav><a href="#levels">С&nbsp;какого этажа начать</a><a href="#how">Откуда программы</a><a href="#works">Работы</a><a href="#doc">Удостоверение</a><a href="#in">Вход слушателям</a></nav><a class="head-apply" href="/#enroll">Записаться</a></header>
<main>
<div class="wrap" id="levels">
  <div class="top"><p class="from">Часть исследовательской <a href="/lab">лаборатории AI2ARCH</a></p>
    <h1>Образовательный <span class="g">портал</span></h1>
    <p class="lead">Пять уровней владения ИИ в&nbsp;архитектуре, девелопменте и&nbsp;дизайне. Поднимайтесь по&nbsp;одному этажу.</p></div>
  <div class="ask"><b>На&nbsp;каком вы этаже сейчас?</b><span>Нажмите на&nbsp;свой уровень, покажем следующий</span></div>
  <ol class="house" id="house">{fl}</ol>
  <p class="hint" id="hint" aria-live="polite"></p>
</div>
<section class="sec dark" id="how"><div class="wrap"><h2 class="t">Программы рождаются <span class="g">из&nbsp;исследований</span></h2>
  <div class="how"><div><h3>Сначала исследуем</h3><p>Пробуем сервисы и&nbsp;промпты на&nbsp;задачах архитектора и&nbsp;девелопера, сравниваем и&nbsp;отсеиваем.</p><a href="/53">Что уже проверили</a></div>
  <div><h3>Применяем на&nbsp;объектах</h3><p>Считаем участки и&nbsp;здания, внедряем в&nbsp;бюро. На&nbsp;практике видно, что работает.</p><a href="/object-sample">Пример разбора</a></div>
  <div><h3>Учим проверенному</h3><p>Собираем программу, пособие и&nbsp;задания. Две программы реализует Южный федеральный университет.</p><a href="/lab">Вся лаборатория</a></div></div></div></section>
<section class="sec" id="works" style="border:0"><div class="wrap"><h2 class="t">Работы <span class="g">слушателей</span></h2><ul class="wk">{wk}</ul><a class="btn more" href="/archi#student-projects">Все работы и&nbsp;отзывы</a></div></section>
<section class="sec" id="doc"><div class="wrap cert-row"><div><h2 class="t">Удостоверение <span class="g">ЮФУ</span></h2><p class="lead" style="max-width:52ch">После защиты слушатели с&nbsp;дипломом получают удостоверение о&nbsp;повышении квалификации. Без диплома сначала выдаём справку, удостоверение&nbsp;— после диплома.</p></div>
  <figure class="shot"><a class="zoom" href="images/certificate-sample.jpg"><img src="images/certificate-sample.jpg" loading="lazy" width="1449" height="995" alt="Образец удостоверения о повышении квалификации ЮФУ"><span>Рассмотреть образец</span></a></figure></div></section>
<section class="sec" id="in"><div class="wrap"><h2 class="t">Уже учитесь? <span class="g">Вам сюда</span></h2><div class="in">
  <a href="/archi-guide"><b>Пособие «ИИ в&nbsp;архитектуре»</b><span>По&nbsp;паролю из&nbsp;чата потока</span></a><a href="/redev-guide"><b>Пособие «ИИ в&nbsp;редевелопменте»</b><span>По&nbsp;паролю из&nbsp;чата потока</span></a><a href="/redev-glossary"><b>Словарь</b><span>Термины простыми словами</span></a><a href="/feedback/"><b>Отзыв о&nbsp;курсе</b><span>Около пяти минут</span></a></div></div></section>
</main>
<footer><div class="wrap"><span>AI2ARCH · 2026 · Лаборатория проектного интеллекта</span><span><a href="/object-offer">Оферта</a> · <a href="https://t.me/ai2arch" target="_blank" rel="noopener">Telegram-канал</a></span></div></footer>
<script>
(function(){{var h=document.getElementById('house'),f=[].slice.call(h.querySelectorAll('.fl')),t=document.getElementById('hint');
h.addEventListener('click',function(e){{var b=e.target.closest('.here');if(!b)return;var n=+b.parentNode.dataset.n,nx=f[Math.min(n,4)];
f.forEach(function(x){{x.classList.toggle('me',+x.dataset.n===n);x.classList.toggle('next',x===nx&&n<5);x.querySelector('.here').setAttribute('aria-pressed',String(+x.dataset.n===n))}});
t.textContent=n<5?'Следующий этаж: '+nx.querySelector('.fp b').textContent+', '+nx.querySelector('.fp small').textContent+'.':'Вы на последнем этаже. Приходите в лабораторию исследовать вместе.';
if(innerWidth<900&&n<5)nx.scrollIntoView({{block:'center',behavior:'smooth'}})}})}})();
</script>
<script src="/assets/dialogs.js" defer></script>
<script src="/assets/site-nav.js" defer></script>
</body>
</html>
''')
