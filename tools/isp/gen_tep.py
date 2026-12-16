#!/usr/bin/env python3
"""Калькулятор ТЭП для бюро → corp/tep.html (под паролем бюро ISP_PASS).
Одностраничный, без внешних запросов, данные только в браузере пользователя. Пример объекта — учебный."""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen_isp as G
import env_nav

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "..", "corp", "tep.html")
CSS = re.search(r"<style>(.*?)</style>", G.build(), re.S).group(1).replace(env_nav.CSS + env_nav.CSS_HOME, "") + env_nav.CSS

EXTRA = r"""
body{padding-bottom:48px}
.t-bar{position:sticky;top:0;z-index:50;display:flex;align-items:center;gap:6px;padding:9px var(--pad-r) 9px var(--pad);background:rgba(246,244,240,.94);-webkit-backdrop-filter:blur(10px);backdrop-filter:blur(10px);border-bottom:1px solid #d9d3c6;overflow-x:auto;white-space:nowrap;scrollbar-width:none}
.t-bar::-webkit-scrollbar{display:none}
.t-bar b{flex:none;font-weight:800;letter-spacing:-.03em;font-size:14px;margin-right:10px}
.t-bar button,.t-btn,.t-arch .it button{flex:none;height:30px;padding:0 12px;border:1px solid #c9c2b2;border-radius:8px;background:#fff;color:var(--ink);font:600 12.5px/1 var(--sans);cursor:pointer;transition:background .15s,color .15s,border-color .15s,box-shadow .15s,transform .15s}
.t-bar button:hover,.t-btn:hover,.t-arch .it button:hover{background:var(--cobalt);border-color:var(--cobalt);color:#fff;box-shadow:0 2px 8px rgba(30,60,200,.25);transform:translateY(-1px)}
.t-bar button:active,.t-btn:active,.t-arch .it button:active{transform:translateY(0);box-shadow:none}
.t-bar button:focus-visible,.t-btn:focus-visible,.t-arch .it button:focus-visible{outline:2px solid var(--cobalt);outline-offset:2px}
.t-bar .pri,.t-btn.pri{background:var(--ink);border-color:var(--ink);color:var(--paper)}
.t-bar .pri:hover,.t-btn.pri:hover{background:var(--cobalt);border-color:var(--cobalt);color:#fff}
.t-arch .it button{height:28px;padding:0 10px;font-size:12px;margin-left:4px}
.t-wrap{max-width:980px;padding-block:22px}
.t-wrap h1{margin:0 0 8px;font-size:clamp(28px,5.4vw,44px)}
.t-sec{margin:16px 0 0;padding:18px 20px 20px;background:#fff;border:1px solid #e2dccf;border-radius:14px;box-shadow:0 1px 2px rgba(40,30,10,.04)}
.t-sec h2{margin:0 0 12px;font-size:clamp(18px,2.6vw,22px);font-weight:800;letter-spacing:-.03em;line-height:1.1}
.t-hint{font-size:13px;line-height:1.45;color:var(--muted);max-width:76ch;margin:0 0 10px}
.t-name{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:12px;margin-bottom:2px}
.t-in{width:100%;height:40px;padding:0 12px;border:1px solid #d6cfbd;border-radius:8px;background:#FFFBE3;color:var(--ink);font:600 15.5px/1 var(--sans);font-variant-numeric:tabular-nums;text-align:right;transition:border-color .15s,box-shadow .15s,background .15s}
.t-in:hover{border-color:#a99f85}
.t-in.l{text-align:left}
.t-in:focus{outline:0;border-color:var(--cobalt);box-shadow:0 0 0 3px rgba(30,60,200,.18);background:#fff}
.t-in::placeholder{color:#b7ab7a;font-weight:500}
select.t-in{text-align:left}
.t-hd{display:grid;grid-template-columns:minmax(0,1.4fr) minmax(0,1fr) minmax(0,1fr) 76px;gap:10px;padding:0 0 8px;border-bottom:1px solid #d9d3c6;font-size:11px;font-weight:700;letter-spacing:.08em;text-transform:uppercase;color:var(--gray)}
.t-hd span:nth-child(n+2){text-align:right}
.t-r{display:grid;grid-template-columns:minmax(0,1.4fr) minmax(0,1fr) minmax(0,1fr) 76px;gap:10px;align-items:center;padding:7px 0;border-bottom:1px solid #eee9de}
.t-r:last-child{border-bottom:0}
.t-r label{font-size:14px;font-weight:700;line-height:1.2}
.t-r label small{display:block;font-weight:500;color:var(--muted);font-size:12px;margin-top:2px}
.t-d{text-align:right;font-size:13.5px;font-weight:800;font-variant-numeric:tabular-nums}
.t-d.up{color:#B3261E}.t-d.dn{color:#B3261E}.t-d.ok{color:var(--gray);font-weight:600}
.t-c{height:40px;display:flex;align-items:center;justify-content:flex-end;padding:0 12px;font-size:15.5px;font-weight:700;font-variant-numeric:tabular-nums;background:#F6F4F0;border:1px solid #e4dfd2;border-radius:8px}
.t-c.bad{background:var(--blush);border-color:#e8b9b3}
.t-c.na{color:var(--gray);font-weight:500}
.t-two{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px}
.t-two .f label{display:block;font-size:12.5px;font-weight:700;margin-bottom:5px;color:var(--muted)}
.t-out{margin:0;padding:0;list-style:none;counter-reset:q}
.t-out li{counter-increment:q;position:relative;padding:12px 14px 12px 46px;margin-bottom:8px;border:1px solid #e2dccf;border-radius:10px;background:#fff;font-size:14.5px;line-height:1.45}
.t-out li::before{content:counter(q);position:absolute;left:13px;top:12px;width:22px;height:22px;border-radius:50%;background:var(--ink);color:var(--paper);display:grid;place-items:center;font-size:12px;font-weight:800}
.t-out li.w{background:var(--blush);border-color:#e8b9b3}
.t-out li.n{background:var(--sand);border-color:#ddd2b5}
.t-out .none{border-style:dashed;color:var(--muted)}
.t-arch{border:1px solid #e2dccf;border-radius:10px;padding:6px 14px;margin-top:6px;background:#fff}
.t-arch .it{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:8px;align-items:center;padding:9px 0;border-bottom:1px solid #eee9de}
.t-arch .it:last-child{border-bottom:0}
.t-arch .it b{font-size:14.5px}.t-arch .it small{display:block;color:var(--muted);font-size:12px}
.t-leg{display:flex;gap:14px;flex-wrap:wrap;font-size:12.5px;color:var(--muted);margin:10px 0 0}
.t-leg i{display:inline-block;width:14px;height:14px;border:1px solid #b8b09b;border-radius:4px;vertical-align:-2px;margin-right:6px}
@media(max-width:640px){
 .t-sec{padding:14px 14px 16px;border-radius:12px}
 .t-hd{display:none}
 .t-r{grid-template-columns:minmax(0,1fr) minmax(0,1fr) 64px;row-gap:4px}
 .t-r > label{grid-column:1/-1}
 .t-two{grid-template-columns:1fr}
 .t-name{grid-template-columns:1fr}
}
@media print{.t-bar,.no-print{display:none!important}.t-in{background:#fff;border-color:#999}.t-sec{border:0;box-shadow:0;padding:0}body{padding:0}}
"""

BODY = r"""
<div class="t-bar"><button type="button" id="bSave" class="pri">Сохранить</button><button type="button" id="bArch">Архив</button><button type="button" id="bEx">Пример</button><button type="button" id="bNew">Новый</button><button type="button" id="bPrint">Печать</button></div>
<main class="t-wrap band">
<h1 class="display">Калькулятор <span class="g">ТЭП</span></h1>
<p class="t-hint"><b>Сейчас открыт пример: ТЗ и ТЭП объекта ИСП (Луганск).</b> Кнопка «Новый» очищает поля для своего объекта, «Пример» возвращает этот. Введите показатели из ТЗ и из ТЭП. Всё считается сразу: коэффициенты, баланс, расхождения и список вопросов заказчику. Данные остаются в вашем браузере, на сервер ничего не уходит. Чтобы не потерять, нажмите «Сохранить» (архив в этом браузере) или скачайте файл JSON.</p>
<div class="t-leg"><span><i style="background:#FFF7C9"></i>поле для ввода</span><span><i style="background:#fff"></i>считается само</span><span><i style="background:var(--blush)"></i>на что смотреть</span></div>

<section class="t-sec" id="arch" style="display:none"><h2>Архив <span style="color:var(--gray)">расчётов</span></h2><div class="t-arch" id="archList"></div>
<p style="margin-top:10px"><button type="button" class="t-btn" id="bImp">Загрузить файл JSON</button> <input type="file" id="fImp" accept=".json,application/json" style="display:none"></p></section>

<section class="t-sec"><h2>Объект</h2>
<div class="t-name"><div class="f"><label class="t-hint" for="oName" style="margin:0 0 4px">Название</label><input class="t-in l" id="oName" placeholder="Например, жилой дом, Луганск"></div>
<div class="f"><label class="t-hint" for="oStage" style="margin:0 0 4px">Стадия / заметка</label><input class="t-in l" id="oStage" placeholder="Стадия П, ТЭП не окончательный"></div></div></section>

<section class="t-sec"><h2>Показатели <span style="color:var(--gray)">ТЗ и ТЭП</span></h2>
<p class="t-hint">Если показателя в ТЗ нет, оставьте поле пустым: сравнение по нему пропустится. Дроби можно писать через запятую.</p>
<div class="t-hd"><span>Показатель</span><span>По ТЗ</span><span>По ТЭП</span><span>Δ</span></div>
<div id="rows"></div></section>

<section class="t-sec"><h2>Нормы <span style="color:var(--gray)">и допуски</span></h2>
<p class="t-hint">Предельные плотность и процент застройки участка берутся из ГПЗУ (градостроительного регламента ПЗЗ). Значения СП 42.13330 даны для квартала целиком и для участка не подходят. Если поле пустое, превышение не проверяется.</p>
<div class="t-two">
<div class="f"><label for="kNorm">Норма К эффективности из ТЗ</label><input class="t-in" id="kNorm" inputmode="decimal" placeholder="0,8"></div>
<div class="f"><label for="kMode">Формулировка</label><select class="t-in" id="kMode"><option value="max">не более</option><option value="min">не менее</option></select></div>
<div class="f"><label for="kDen">Знаменатель коэффициента эффективности</label><select class="t-in" id="kDen"><option value="total">общая площадь здания</option><option value="rooms">сумма площадей всех помещений</option></select></div>
<div class="f"><label for="dNorm">Плотность застройки по ПЗЗ или ГПЗУ, не более</label><input class="t-in" id="dNorm" inputmode="decimal" placeholder="из ГПЗУ"></div>
<div class="f"><label for="dUnit">Единица плотности в документе</label><select class="t-in" id="dUnit"><option value="k">коэффициент (м²/м²)</option><option value="ha">тыс. м²/га</option></select></div>
<div class="f"><label for="fpNorm">Процент застройки по ПЗЗ или ГПЗУ, не более, %</label><input class="t-in" id="fpNorm" inputmode="decimal" placeholder="из ГПЗУ"></div>
<div class="f"><label for="resNorm">Обеспеченность, м²/чел</label><input class="t-in" id="resNorm" inputmode="decimal" placeholder="33"></div>
<div class="f"><label for="tol">Допуск расхождения, %</label><input class="t-in" id="tol" inputmode="decimal" placeholder="5"></div>
<div class="f"><label for="mop1">МОП секция 1, м²</label><input class="t-in" id="mop1" inputmode="decimal"></div>
<div class="f"><label for="mop2">МОП секция 2, м²</label><input class="t-in" id="mop2" inputmode="decimal"></div>
</div></section>

<section class="t-sec"><h2>Производные <span style="color:var(--gray)">показатели</span></h2>
<div class="t-hd"><span>Показатель</span><span>По ТЗ</span><span>По ТЭП</span><span>Δ</span></div>
<div id="drows"></div></section>

<section class="t-sec"><h2>Что проверить <span style="color:var(--gray)">и вопросы заказчику</span></h2>
<p class="t-hint">Список собирается из ваших цифр. Находка — это вопрос заказчику, а не ошибка бюро: ТЭП может быть не окончательным. Каждый пункт сверяйте с документом.</p>
<ol class="t-out" id="out"></ol>
<p style="margin-top:10px" class="no-print"><button type="button" class="t-btn pri" id="bCopy">Скопировать список</button></p></section>
</main>
"""

JS = r"""
(function(){
var F=[
 ['plot','Площадь участка','м²',2],['foot','Площадь застройки','м²',2],['total','Общая площадь здания','м²',2],['gfa','Суммарная поэтажная площадь надземных этажей','м²',2,'по внешним размерам здания, без подземных этажей; нужна для плотности застройки'],
 ['flats','Квартиры: приведённая площадь','м²',2,'с понижающими коэффициентами'],['flats1','Квартиры: площадь с коэффициентом 1','м²',2,'если считали отдельно'],
 ['rooms','Сумма площадей всех помещений','м²',2,'знаменатель коэффициента эффективности, если считают так'],['office','Встроенные помещения (офисы)','м²',2],['mop','Места общего пользования (МОП)','м²',2],
 ['floors','Этажность','эт.',0],['height','Высота здания','м',2],['sect','Секций','шт',0],
 ['cnt','Квартир всего','шт',0],['c_s','из них студии','шт',0],['c_1','из них однокомнатные','шт',0],['c_2','из них двухкомнатные и евро','шт',0],['c_3','из них трёхкомнатные и более','шт',0],
 ['park','Машино-места','шт',0],['fireh','Пожарно-техническая высота','м',2]
];
var D=[
 ['dens','Плотность застройки, коэффициент','суммарная поэтажная площадь надземных этажей / площадь участка (СП 42.13330, приложение Б). Знак ≈: поэтажная площадь не введена, посчитано по общей площади здания',2],['densHa','Плотность застройки, тыс. м²/га','так её часто задают ПЗЗ и ГПЗУ: коэффициент × 10',1],['fp','Процент застройки','%',1],
 ['kEff','Коэффициент эффективности по ТЗ','(общая приведённая площадь квартир + нежилые помещения коммерческого назначения) / сумма площадей всех помещений дома (знаменатель выбирается в блоке «Нормы»); норма в ТЗ — не более 0,8',3],['kEff1','То же при площади квартир с коэффициентом 1','',3],
 ['mopS','Доля МОП в общей площади','%',1],['avg','Средняя площадь квартиры','м²',1],['res','Расчётное число жителей','чел.',0],['bal','Прочие площади (общая − квартиры − офисы − МОП)','м²',2]
];
var KEY='isp_tep_archive_v1';
function $(i){return document.getElementById(i);}
function num(s){if(s==null)return NaN;s=String(s).replace(/\s| /g,'').replace(',','.');if(s==='')return NaN;var v=parseFloat(s);return isFinite(v)?v:NaN;}
function fmt(v,d){if(!isFinite(v))return '—';return v.toLocaleString('ru-RU',{minimumFractionDigits:d,maximumFractionDigits:d});}
var rows=$('rows');
F.forEach(function(f){
  var r=document.createElement('div');r.className='t-r';
  r.innerHTML='<label for="tz_'+f[0]+'">'+f[1]+', '+f[2]+(f[4]?'<small>'+f[4]+'</small>':'')+'</label>'+
   '<input class="t-in" id="tz_'+f[0]+'" inputmode="decimal" autocomplete="off" aria-label="'+f[1]+' по ТЗ">'+
   '<input class="t-in" id="tp_'+f[0]+'" inputmode="decimal" autocomplete="off" aria-label="'+f[1]+' по ТЭП">'+
   '<div class="t-d" id="d_'+f[0]+'"></div>';
  rows.appendChild(r);
});
var drows=$('drows');
D.forEach(function(d){
  var r=document.createElement('div');r.className='t-r';
  r.innerHTML='<label>'+d[1]+(d[2]?(d[2].length>20?'<small>'+d[2]+'</small>':', '+d[2]):'')+'</label><div class="t-c" id="z_'+d[0]+'"></div><div class="t-c" id="p_'+d[0]+'"></div><div class="t-d" id="dd_'+d[0]+'"></div>';
  drows.appendChild(r);
});
var IDS=[];F.forEach(function(f){IDS.push('tz_'+f[0],'tp_'+f[0]);});IDS.push('kNorm','kMode','kDen','dNorm','dUnit','fpNorm','resNorm','tol','mop1','mop2','oName','oStage');
function get(col,k){return num($((col==='z'?'tz_':'tp_')+k).value);}
function derive(col){
  var g=function(k){return get(col,k);},o={};
  var fa=isFinite(g('gfa'))?g('gfa'):g('total');o.densApprox=!isFinite(g('gfa'));o.dens=fa/g('plot');o.densHa=o.dens*10;o.fp=g('foot')/g('plot')*100;
  var off=isFinite(g('office'))?g('office'):0;
  var den=($('kDen').value==='rooms'&&isFinite(g('rooms')))?g('rooms'):g('total');
  o.kEff=(g('flats')+off)/den;o.kEff1=(g('flats1')+off)/den;
  o.mopS=g('mop')/g('total')*100;var cn=g('cnt'),tl=isFinite(num($('tol').value))?num($('tol').value):5,zc=get('z','cnt'),sn=secN();if(col==='p'&&sn>1&&isFinite(zc)&&cn>0&&Math.abs(pct(zc,cn))>tl&&Math.abs(pct(zc,cn*sn))<=tl)cn*=sn;o.avg=g('flats')/cn;
  var rn=num($('resNorm').value);var base=isFinite(g('flats1'))?g('flats1'):g('flats');
  o.res=base/rn;
  o.bal=g('total')-g('flats')-off-(isFinite(g('mop'))?g('mop'):0);
  if(!isFinite(g('mop'))||!isFinite(g('flats'))||!isFinite(g('total')))o.bal=NaN;
  return o;
}
function pct(a,b){return (isFinite(a)&&isFinite(b)&&a!==0)?(b-a)/a*100:NaN;}
var SECF={foot:1,total:1,gfa:1,flats:1,flats1:1,rooms:1,office:1,mop:1,cnt:1,c_s:1,c_1:1,c_2:1,c_3:1,park:1};
function secN(){var s=get('p','sect'),z=get('z','sect');var n=isFinite(s)&&s>1?s:(isFinite(z)&&z>1?z:NaN);return n;}
function secMatch(f,a,b,tol){var n=secN();if(!SECF[f[0]]||!isFinite(n)||!isFinite(a)||!isFinite(b)||a===0||b===0)return false;var p=pct(a,b);if(!isFinite(p)||Math.abs(p)<=tol)return false;return Math.abs(pct(a,b*n))<=tol;}
function render(){
  var tol=isFinite(num($('tol').value))?num($('tol').value):5;
  F.forEach(function(f){
    var a=get('z',f[0]),b=get('p',f[0]),d=$('d_'+f[0]),p=pct(a,b);
    if(isFinite(p)){d.textContent=(p>0?'+':'')+fmt(p,1)+' %';d.className='t-d'+(Math.abs(p)>tol?' up':' ok');}else{d.textContent='';d.className='t-d';}
    if(secMatch(f,a,b,tol)){d.textContent='= ×'+fmt(secN(),0)+' секц.';d.className='t-d ok';d.title='ТЭП дан на одну секцию: при умножении на число секций совпадает с ТЗ';}else d.title='';
  });
  var Z=derive('z'),P=derive('p'),kn=num($('kNorm').value),mode=$('kMode').value,fpn=num($('fpNorm').value);
  var dk=num($('dNorm').value);if(isFinite(dk)&&$('dUnit').value==='ha')dk=dk/10;
  D.forEach(function(d){
    var z=Z[d[0]],p=P[d[0]],ez=$('z_'+d[0]),ep=$('p_'+d[0]),dd=$('dd_'+d[0]);
    ez.textContent=isFinite(z)?fmt(z,d[3]):'—';ep.textContent=isFinite(p)?fmt(p,d[3]):'—';
    ez.className='t-c'+(isFinite(z)?'':' na');ep.className='t-c'+(isFinite(p)?'':' na');
    var q=pct(z,p);dd.textContent=isFinite(q)?((q>0?'+':'')+fmt(q,1)+' %'):'';dd.className='t-d '+(isFinite(q)&&Math.abs(q)>tol?'up':'ok');
    if(d[0]==='bal'){dd.textContent='';}
    if((d[0]==='dens'||d[0]==='densHa')){if(Z.densApprox&&isFinite(z))ez.textContent='≈ '+ez.textContent;if(P.densApprox&&isFinite(p))ep.textContent='≈ '+ep.textContent;}
    if(d[0]==='dens'&&isFinite(dk)){if(isFinite(z)&&z>dk)ez.className='t-c bad';if(isFinite(p)&&p>dk)ep.className='t-c bad';}
    if(d[0]==='densHa'&&isFinite(dk)){if(isFinite(z)&&z>dk*10)ez.className='t-c bad';if(isFinite(p)&&p>dk*10)ep.className='t-c bad';}
    if(d[0]==='fp'&&isFinite(fpn)){if(isFinite(z)&&z>fpn)ez.className='t-c bad';if(isFinite(p)&&p>fpn)ep.className='t-c bad';}
    if(d[0]==='kEff'&&isFinite(kn)&&isFinite(p)){var viol=(mode==='max'&&p>kn)||(mode==='min'&&p<kn);ep.className='t-c'+(viol?' bad':'');}
  });
  findings(Z,P,tol,kn,mode,dk,fpn);
}
var LAST=[];
function findings(Z,P,tol,kn,mode,dk,fpn){
  var L=[];
  var perSec=[];
  F.forEach(function(f){
    var a=get('z',f[0]),b=get('p',f[0]),p=pct(a,b);
    if(secMatch(f,a,b,tol)){perSec.push(f[1].toLowerCase());return;}
    if(isFinite(p)&&Math.abs(p)>tol){
      var t=['«'+f[1]+'»: по ТЗ '+fmt(a,f[3])+' '+f[2]+', по ТЭП '+fmt(b,f[3])+' '+f[2]+' ('+(p>0?'+':'')+fmt(p,1)+' %). Чем объясняется расхождение?','w'];
      L.push(t);
    }
  });
  if(perSec.length)L.push(['Секций '+fmt(secN(),0)+': по показателям «'+perSec.join('», «')+'» ТЭП совпадает с ТЗ при умножении на число секций. Похоже, эти значения в ТЭП даны на одну секцию, а не на дом. Уточнить, на что дан ТЭП, и привести к дому целиком (или к одной секции в ТЗ).','w']);
  var kp=P.kEff;
  if(isFinite(kn)&&isFinite(kp)){
    var ok=(mode==='max')?kp<=kn:kp>=kn;
    var word=mode==='max'?'не более':'не менее';
    if(!ok)L.push(['Коэффициент эффективности по ТЭП '+fmt(kp,3)+' не соответствует норме ТЗ «'+word+' '+fmt(kn,2)+'». Что делаем: корректируем ТЭП или согласуем изменение нормы с заказчиком?','w']);
    else if((mode==='max'&&kp<kn)||(mode==='min'&&kp>kn))L.push(['Коэффициент эффективности по ТЭП '+fmt(kp,3)+' формально укладывается в «'+word+' '+fmt(kn,2)+'», но заметно '+(mode==='max'?'ниже':'выше')+' нормы. Проверить формулировку: возможно, по смыслу задания должно быть наоборот («'+(mode==='max'?'не менее':'не более')+'»).','n']);
  }
  if(isFinite(Z.kEff)&&isFinite(P.kEff)&&Math.abs(pct(Z.kEff,P.kEff))>tol)L.push(['Коэффициент эффективности: по цифрам ТЗ '+fmt(Z.kEff,3)+', по ТЭП '+fmt(P.kEff,3)+'. Расхождение следует из изменения площадей.','n']);
  if(isFinite(P.kEff1)&&isFinite(P.kEff)&&Math.abs(P.kEff1-P.kEff)>0.005)L.push(['Коэффициент эффективности зависит от способа учёта квартир: '+fmt(P.kEff,3)+' с понижающими коэффициентами и '+fmt(P.kEff1,3)+' с коэффициентом 1. Уточнить, как считать по ТЗ.','n']);
  var rm=get('p','rooms'),tt=get('p','total');
  if(isFinite(rm)&&isFinite(tt)&&tt>0&&Math.abs(rm-tt)/tt>0.005){var f0=(get('p','flats')+(isFinite(get('p','office'))?get('p','office'):0));L.push(['Знаменатель коэффициента эффективности: общая площадь здания по ТЭП '+fmt(tt,2)+' м², сумма площадей всех помещений '+fmt(rm,2)+' м². Коэффициент получается '+fmt(f0/tt,3)+' и '+fmt(f0/rm,3)+' соответственно. Уточнить у заказчика, что считать знаменателем.','w']);}
  ['p','z'].forEach(function(c){var X=c==='p'?P:Z,src=c==='p'?'ТЭП':'ТЗ';
    if(isFinite(dk)&&isFinite(X.dens)&&X.dens>dk)L.push(['Плотность застройки по '+src+' '+(X.densApprox?'≈ ':'')+fmt(X.dens,2)+' ('+fmt(X.densHa,1)+' тыс. м²/га) больше предельной '+fmt(dk,2)+' ('+fmt(dk*10,1)+' тыс. м²/га). Подтвердить предельное значение по ГПЗУ и как ПЗЗ считают площадь (по внешним размерам, только надземные этажи); при превышении нужно отклонение от предельных параметров или изменение решения.','w']);
    if(isFinite(fpn)&&isFinite(X.fp)&&X.fp>fpn)L.push(['Процент застройки по '+src+' '+fmt(X.fp,1)+' % больше предельного '+fmt(fpn,1)+' %. Проверить площадь застройки и предельный процент по ГПЗУ.','w']);
  });
  if(P.densApprox&&isFinite(P.dens))L.push(['Плотность застройки посчитана по общей площади здания ('+fmt(P.dens,2)+'). По СП 42.13330 нужна суммарная поэтажная площадь надземных этажей по внешним размерам, она обычно больше общей площади. Внести её в ТЭП или запросить у автора ТЭП; предельное значение взять из ГПЗУ.','n']);
  var m1=num($('mop1').value),m2=num($('mop2').value);
  if(isFinite(m1)&&isFinite(m2)&&m1>0&&Math.abs(m2-m1)/m1>tol/100)L.push(['МОП по секциям различается: секция 1 — '+fmt(m1,2)+' м², секция 2 — '+fmt(m2,2)+' м² (разница '+fmt(Math.abs(m2-m1),2)+' м²). Объяснить различие.','w']);
  [['park','Машино-места'],['fireh','Пожарно-техническая высота']].forEach(function(x){
    var b=get('p',x[0]),a=get('z',x[0]);
    if(!isFinite(b)&&(isFinite(a)||$('tp_total').value!==''))L.push(['«'+x[1]+'» в ТЭП не заполнено. Что принять для расчёта и кто подтверждает?','n']);
  });
  LAST=L;
  var out=$('out');out.innerHTML='';
  if(!L.length){var li=document.createElement('li');li.className='none';li.textContent='Пока замечаний нет. Заполните показатели по ТЗ и ТЭП, и список появится сам.';out.appendChild(li);}
  L.forEach(function(x){var li=document.createElement('li');li.className=x[1];li.textContent=x[0];out.appendChild(li);});
}
function snapshot(){var o={};IDS.forEach(function(i){o[i]=$(i).value;});return o;}
function apply(o){IDS.forEach(function(i){$(i).value=(o&&o[i]!=null)?o[i]:(i==='kMode'?'max':(i==='kDen'?'total':(i==='dUnit'?'k':'')));});render();}
var EX={oName:'Пример ИСП: жилой дом со встроенными офисами, Луганск',oStage:'Стадия П, ТЭП не окончательный',kNorm:'0,8',kMode:'max',resNorm:'33',tol:'5',mop1:'1787,00',mop2:'2096,37',
 tz_total:'19700',tp_total:'22470,18',tz_flats:'',tp_flats:'15195,41',tp_flats1:'15887,93',tp_office:'366,96',tp_mop:'3883,37',tp_plot:'3750',tp_foot:'1393,23',tp_floors:'19',tz_floors:'19',tp_height:'61,35',tp_sect:'2',tz_sect:'2',tz_cnt:'432',tp_cnt:'216',tz_c_s:'144',tz_c_1:'72',tz_c_2:'216'};
IDS.forEach(function(i){$(i).addEventListener('input',render);$(i).addEventListener('change',render);});
function store(){try{return JSON.parse(localStorage.getItem(KEY)||'[]');}catch(e){return [];}}
function put(a){try{localStorage.setItem(KEY,JSON.stringify(a));return true;}catch(e){return false;}}
function archive(){
  var a=store(),box=$('archList');box.innerHTML='';
  if(!a.length){box.innerHTML='<p class="t-hint" style="margin:0">Сохранённых расчётов пока нет.</p>';return;}
  a.forEach(function(it,i){
    var d=document.createElement('div');d.className='it';
    d.innerHTML='<div><b></b><small></small></div><div><button type="button" data-a="open">Открыть</button><button type="button" data-a="json">JSON</button><button type="button" data-a="del">Удалить</button></div>';
    d.querySelector('b').textContent=it.name||'Без названия';d.querySelector('small').textContent=it.date;
    d.querySelector('[data-a=open]').onclick=function(){apply(it.data);window.scrollTo(0,0);};
    d.querySelector('[data-a=json]').onclick=function(){dl(it);};
    d.querySelector('[data-a=del]').onclick=function(){if(confirm('Удалить расчёт?')){a.splice(i,1);put(a);archive();}};
    box.appendChild(d);
  });
}
function dl(it){var b=new Blob([JSON.stringify(it,null,1)],{type:'application/json'});var u=URL.createObjectURL(b);var a=document.createElement('a');a.href=u;a.download=(it.name||'tep').replace(/[^\wА-Яа-яЁё.-]+/g,'_')+'.json';document.body.appendChild(a);a.click();setTimeout(function(){URL.revokeObjectURL(u);a.remove();},500);}
$('bSave').onclick=function(){
  var it={name:$('oName').value||'Без названия',date:new Date().toLocaleString('ru-RU'),data:snapshot()};
  var a=store();a.unshift(it);var ok=put(a);archive();$('arch').style.display='block';
  this.textContent=ok?'Сохранено':'Скачайте JSON';var b=this;setTimeout(function(){b.textContent='Сохранить';},1800);
  if(!ok)dl(it);
};
$('bArch').onclick=function(){var s=$('arch');s.style.display=s.style.display==='none'?'block':'none';archive();if(s.style.display==='block')s.scrollIntoView({behavior:'smooth',block:'start'});};
$('bEx').onclick=function(){apply(EX);};
$('bNew').onclick=function(){if(confirm('Очистить все поля?'))apply({});};
$('bPrint').onclick=function(){window.print();};
$('bImp').onclick=function(){$('fImp').click();};
$('fImp').onchange=function(){var f=this.files[0];if(!f)return;var r=new FileReader();r.onload=function(){try{var o=JSON.parse(r.result);apply(o.data||o);}catch(e){alert('Не удалось прочитать файл');}};r.readAsText(f);this.value='';};
$('bCopy').onclick=function(){
  var t=($('oName').value||'Объект')+': вопросы по ТЗ и ТЭП\n\n'+LAST.map(function(x,i){return (i+1)+'. '+x[0];}).join('\n');var b=this;
  function ok(){b.textContent='Скопировано';setTimeout(function(){b.textContent='Скопировать список';},1800);}
  if(navigator.clipboard)navigator.clipboard.writeText(t).then(ok);else{var ta=document.createElement('textarea');ta.value=t;document.body.appendChild(ta);ta.select();try{document.execCommand('copy');ok();}catch(e){}ta.remove();}
};
apply(EX);
if(!store().length)put([{name:EX.oName,date:'пример: ТЗ и ТЭП объекта ИСП',data:EX}]);
})();
"""

def build():
    return ('<!DOCTYPE html>\n<html lang="ru"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1">'
            '<meta name="robots" content="noindex, nofollow, noarchive"><meta name="color-scheme" content="light"><meta name="theme-color" content="#F6F4F0">'
            '<title>Калькулятор ТЭП · ИСП</title><link rel="icon" type="image/x-icon" href="/favicon.ico">'
            '<style>' + CSS + EXTRA + env_nav.CSS_TOOLS + '</style></head><body>' + env_nav.bar('tep') + env_nav.wrap('tep', BODY) + '<script>' + JS + '</script></body></html>\n')

if __name__ == "__main__":
    G.SHELL = G.SHELL.replace("ИСП × AI2ARCH — рабочая среда", "Калькулятор ТЭП · Рабочая среда ИСП")
    plain = build()
    pw = os.environ.get("ISP_PASS")
    if "--plain" in sys.argv or not pw:
        open("/tmp/tep_plain.html", "w", encoding="utf-8").write(plain); print("plain -> /tmp/tep_plain.html")
        os.makedirs(os.path.join(HERE,"private"),exist_ok=True); open(os.path.join(HERE,"private","tep_embed.html"),"w",encoding="utf-8").write(plain)
    else:
        open(OUT, "w", encoding="utf-8").write(G.encrypt(plain, pw)); print("ok (encrypted)", OUT, os.path.getsize(OUT))
