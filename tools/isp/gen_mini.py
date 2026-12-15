#!/usr/bin/env python3
"""Мини-инструменты бюро → corp/mini.html (под паролем бюро ISP_PASS).
Вкладки: баланс типов квартир (проверка и подбор по структуре), реестр замечаний экспертизы, чек-лист проверки АР, банк промптов бюро.
Всё хранится в браузере компьютера (localStorage), экспорт в CSV и JSON. На сервер ничего не уходит."""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tools_common as C
import data_manual as M

# Чек-лист АР: напоминание, что проверить. Нормативные значения берутся из действующих редакций СП, здесь их нет.
CHECK = [
    ("Соответствие заданию", [
        "Площади, этажность и количество секций совпадают с ТЗ и с ТЭП",
        "Квартирография (типы и количество) совпадает с ТЗ; расхождения выписаны как вопросы заказчику",
        "Коэффициент эффективности посчитан по формуле ТЗ и укладывается в норму ТЗ",
        "Все требования ТЗ имеют ответ в проекте или в списке вопросов"]),
    ("Согласованность документации", [
        "Планы, разрезы и фасады согласованы по отметкам и этажности",
        "Экспликации и ведомости совпадают с моделью",
        "Нумерация помещений сквозная, наименования единые",
        "Оси, привязки и размеры не противоречат друг другу на разных листах"]),
    ("Квартиры", [
        "Площади комнат и кухонь не меньше нормативных (значения из действующей редакции СП)",
        "Площадь квартир с понижающими коэффициентами посчитана и сверена с ТЭП",
        "Инсоляция и естественное освещение проверены по расчёту",
        "Планировки без проходных комнат там, где это запрещено нормами"]),
    ("Эвакуация и лестницы", [
        "Ширины маршей, площадок и дверей соответствуют нормам (значения из действующих СП)",
        "Длины путей эвакуации и тупиков в пределах допустимых",
        "Количество и расположение лестничных клеток и выходов подтверждено",
        "Незадымляемость, тамбуры-шлюзы и подпор согласованы с разделом пожарной безопасности"]),
    ("Доступность для МГН", [
        "Пандусы, уклоны и ширины проходов проверены",
        "Лифты с габаритами для МГН, доступные санузлы там, где требуется",
        "Входные группы доступны с уровня земли"]),
    ("Фасады, кровля, узлы", [
        "Отметки парапетов, кровли и входов согласованы с разрезами",
        "Материалы и цвета фасадов совпадают с утверждённой концепцией",
        "Узлы и спецификации не противоречат основным видам"]),
    ("Оформление и ссылки", [
        "Штампы, листы, реквизиты и стадия заполнены",
        "Ссылки на нормативные документы даны в действующей редакции (проверено по официальному источнику)",
        "Пояснительная записка совпадает с чертежами и ТЭП"]),
]

# Банк промптов: берём из пособий (data_manual) и добавляем несколько общих
def collect_prompts():
    out = []
    for man in M.MANUALS:
        for sec in man.get("sections", []):
            for k in ("prompt", "prompt2"):
                if sec.get(k):
                    out.append({"title": "%s · %s%s" % (man["title"].split(":")[0], sec["h"], " (2)" if k == "prompt2" else ""),
                                "tag": man["title"].split(":")[0], "text": sec[k]})
    import gen_extract as E
    out += [
        {"title": "Данные для калькулятора из ТЭП", "tag": "Данные из PDF", "text": E.prompt("tep")},
        {"title": "Данные для калькулятора из ТЗ или ГПЗУ", "tag": "Данные из PDF", "text": E.prompt("tz")},
        {"title": "Поиск по нормам с источником", "tag": "Нормы",
         "text": "Ответь на вопрос только по файлам СП в этом проекте. К каждому выводу укажи документ, пункт и редакцию и дай цитату из файла. Если в файлах ответа нет, напиши «в документах нет» и не называй пункты по памяти. Вопрос: [вставьте вопрос]."},
        {"title": "Вопросы заказчику по расхождениям", "tag": "ТЗ и ТЭП",
         "text": "Вот список расхождений между ТЗ и ТЭП: [вставьте]. Составь до 10 вопросов заказчику, от самого важного. Формулируй как вопросы, а не как ошибки бюро. Для каждого: что расходится, где видно (пункт ТЗ, строка ТЭП), какой ответ нам нужен."},
        {"title": "Проверка записки на соответствие ТЭП", "tag": "Записка",
         "text": "Сверь пояснительную записку из файла с ТЭП из файла. Таблица: показатель | в записке | в ТЭП | совпадает. Числа не округляй. Если показателя нет в одном из документов, напиши «нет»."},
        {"title": "Краткое резюме замечаний экспертизы", "tag": "Экспертиза",
         "text": "Ниже замечания экспертизы: [вставьте]. Сгруппируй по разделам, выдели повторяющиеся и те, что влияют на другие разделы. Для каждой группы предложи порядок ответа. Ничего не выдумывай: если не хватает данных, напиши, каких."},
    ]
    return out

BODY = r"""
<div class="t-bar"><span class="t-tabs"><button type="button" class="on" data-p="p1">Баланс квартир</button><button type="button" data-p="p2">Замечания экспертизы</button><button type="button" data-p="p3">Чек-лист АР</button><button type="button" data-p="p4">Банк промптов</button></span></div>
<main class="t-wrap band">
<h1 class="display">Мини-<span class="g">инструменты</span></h1>
<p class="t-hint">Четыре небольших инструмента для ежедневной работы бюро. Данные хранятся в браузере этого компьютера и на сервер не уходят. Для общей папки бюро есть экспорт в файл.</p>

<div class="t-pane on" id="p1" data-m="fact"><section class="t-sec"><h2>Баланс <span style="color:var(--gray)">типов квартир</span></h2>
<div class="b-seg"><button type="button" data-m="fact" class="on">Проверить квартирографию</button><button type="button" data-m="plan">Подобрать по структуре</button></div>
<p class="t-hint b-fact">Введите по каждому типу число квартир и среднюю площадь одной квартиры (например, студии 29 м²). Доли и общая площадь считаются сами. «Цель» — доля типа по ТЗ в процентах по числу квартир, поле можно оставить пустым.</p>
<p class="t-hint b-plan">Если в ТЗ площадь типа дана диапазоном, впишите «от» и «до»: расчёт идёт по среднему, а рядом показывается диапазон. В колонке «Группа» можно объединить типы (например, «студии и однокомнатные») и задать долю группы по ТЗ. Задайте целевую структуру в процентах и общее число квартир или общую площадь квартир. Калькулятор посчитает, сколько квартир каждого типа нужно в штуках, и какая выйдет площадь. Штуки округляются до целых так, чтобы сумма сошлась с итогом.</p>
<div class="b-plan b-grid">
<div class="f"><label for="bScope">Считаем на</label><select class="t-in l" id="bScope"><option value="здание">здание</option><option value="этаж">этаж</option><option value="секцию">секцию</option></select></div>
<div class="f"><label for="bKnown">Известно</label><select class="t-in l" id="bKnown"><option value="n">общее число квартир</option><option value="s">общая площадь квартир</option><option value="ns">и число, и площадь</option></select></div>
<div class="f"><label for="bBy">Доли заданы</label><select class="t-in l" id="bBy"><option value="cnt">по числу квартир</option><option value="area">по площади</option><option value="both">по числу и по площади</option></select></div>
<div class="f" id="fN"><label for="bN">Общее число квартир, шт</label><input class="t-in" id="bN" inputmode="decimal"></div>
<div class="f" id="fA"><label for="bA">Общая площадь квартир, м²</label><input class="t-in" id="bA" inputmode="decimal"></div>
</div>
<p class="t-hint b-plan" id="bNeed" style="margin-top:8px"></p>
<div class="t-sc"><table class="t-tbl" id="bal"><thead></thead><tbody></tbody><tfoot></tfoot></table></div>
<div class="b-plan" id="bGrp"></div>
<div class="b-warn" id="bWarn" hidden></div>
<p class="t-hint" id="balNote" style="margin-top:10px"></p>
<div class="t-row"><select class="t-in l" id="bAdd" style="width:auto;height:34px"></select><select class="t-in l" id="bSet" style="width:auto;height:34px"><option value="">Набор типов…</option><option value="base">Как в калькуляторе ТЭП: 4 типа</option><option value="full">Подробный: евро отдельно, 4-комнатные, пентхаусы</option></select></div>
<div class="t-row"><button type="button" class="t-btn b-fact" id="balArc">Взять число квартир из архива калькулятора</button><button type="button" class="t-btn pri b-plan" id="bToFact">Перенести штуки в проверку</button><button type="button" class="t-btn" id="bCopy">Скопировать таблицу</button><button type="button" class="t-btn" id="balClr">Очистить числа</button></div>
<p class="t-hint b-plan" style="margin-top:10px">«Скопировать таблицу» вставляется в Excel и Word по ячейкам. Площадь квартир и средние площади типов берите в одном счёте: обе по ТЗ, обе с понижающими коэффициентами или обе без них.</p></section></div>

<div class="t-pane" id="p2"><section class="t-sec"><h2>Реестр <span style="color:var(--gray)">замечаний экспертизы</span></h2>
<p class="t-hint">Каждое замечание — строка: раздел, ответ, ответственный, срок, статус. Реестр хранится в браузере, выгружается в CSV (открывается в Excel) и JSON.</p>
<div class="t-row"><select class="t-in l" id="rfil" style="width:auto"><option value="">Все статусы</option></select><span class="t-hint" id="rcnt" style="margin:0"></span></div>
<div class="t-sc"><table class="t-tbl" id="rtb"><thead><tr><th>№</th><th>Раздел</th><th>Замечание</th><th>Ответ или решение</th><th>Ответственный</th><th>Срок</th><th>Статус</th><th></th></tr></thead><tbody></tbody></table></div>
<div class="t-row"><button type="button" class="t-btn pri" id="rAdd">Добавить замечание</button><button type="button" class="t-btn" id="rCsv">Скачать CSV</button><button type="button" class="t-btn" id="rJson">Скачать JSON</button><button type="button" class="t-btn" id="rImp">Загрузить JSON</button><input type="file" id="rFile" accept=".json,application/json" style="display:none"></div></section></div>

<div class="t-pane" id="p3"><section class="t-sec"><h2>Чек-лист <span style="color:var(--gray)">проверки АР</span></h2>
<div class="t-note">Чек-лист напоминает, что проверить. Нормативные значения здесь не приводятся: берите их из действующих редакций СП по официальному источнику.</div>
<div class="t-name"><div class="f"><label class="t-hint" for="cObj" style="margin:0 0 4px">Объект / лист / раздел</label><input class="t-in l" id="cObj"></div><div class="f"><label class="t-hint" for="cWho" style="margin:0 0 4px">Проверил</label><input class="t-in l" id="cWho"></div></div>
<div id="chk" style="margin-top:12px"></div>
<p class="t-hint" id="cProg"></p>
<div class="t-row"><button type="button" class="t-btn pri" id="cCopy">Скопировать итог</button><button type="button" class="t-btn" id="cReset">Сбросить отметки</button></div></section></div>

<div class="t-pane" id="p4"><section class="t-sec"><h2>Банк <span style="color:var(--gray)">промптов бюро</span></h2>
<p class="t-hint">Запросы из пособий бюро и ваши собственные. Подставьте данные в квадратные скобки и вставьте в чат проекта. Проверка ответа остаётся за человеком.</p>
<div class="t-row"><input class="t-in l" id="pq" placeholder="Поиск по названию и тексту" style="max-width:360px"><span class="t-hint" id="pcnt" style="margin:0"></span></div>
<div id="plist" style="margin-top:12px"></div>
<h2 style="margin-top:22px">Свой промпт</h2>
<input class="t-in l" id="pnT" placeholder="Название"><textarea class="t-ta" id="pnX" style="margin-top:8px;min-height:120px" placeholder="Текст запроса"></textarea>
<div class="t-row"><button type="button" class="t-btn pri" id="pAdd">Добавить в банк</button><button type="button" class="t-btn" id="pExp">Скачать свои (JSON)</button></div></section></div>
</main>
"""

JS = C.COMMON_JS + r"""
(function(){
tabs();
var CHECK=__CHECK__,PROMPTS=__PROMPTS__;
function esc(s){return String(s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c];});}
/* ---------- баланс квартир ---------- */
var BK='isp_balance_v3';
var PRESET={base:['Студии','Однокомнатные','Двухкомнатные и евро','Трёхкомнатные и более'],
  full:['Студии','Однокомнатные','Евродвушки (2Е)','Двухкомнатные','Евротрёшки (3Е)','Трёхкомнатные','Четырёхкомнатные и более','Пентхаусы']};
var ADDT=['Студии','Однокомнатные','Евродвушки (2Е)','Двухкомнатные','Евротрёшки (3Е)','Трёхкомнатные','Евро-четырёхкомнатные (4Е)','Четырёхкомнатные','Пятикомнатные и более','Пентхаусы','Двухуровневые','Свой тип'];
function brow(nm){return {nm:nm,n:'',a:'',t:'',q:'',lo:'',hi:'',g:''};}
var B=lsGet(BK,null);
if(!B||!B.rows||!B.rows.length){B={m:'fact',sc:'здание',kn:'n',by:'cnt',N:'',A:'',rows:PRESET.base.map(brow)};
  var o2=lsGet('isp_balance_v2',null);if(o2&&o2.length)B.rows.forEach(function(r,i){r.n=o2[i*3]||'';r.a=o2[i*3+1]||'';r.t=o2[i*3+2]||'';});}
if(!B.gt)B.gt={};
function bsave(){lsSet(BK,B);}
function sum(v){var s=0;v.forEach(function(x){if(isFinite(x))s+=x;});return s;}
function low(s){s=String(s||'').trim()||'тип без названия';return s.charAt(0).toLowerCase()+s.slice(1);}
function cut(v,d){return isFinite(v)?v.toFixed(d).replace('.',','):'';}
/* делим целое число на части пропорционально весам, сумма частей ровно T (метод наибольших остатков) */
function lr(T,w){var s=0;w.forEach(function(x){if(x>0)s+=x;});if(!(s>0)||!(T>0))return w.map(function(){return 0;});
  var raw=w.map(function(x){return x>0?T*x/s:0;}),f=raw.map(Math.floor),rest=T-sum(f),ix=raw.map(function(x,i){return i;});
  ix.sort(function(a,b){return (raw[b]-f[b])-(raw[a]-f[a]);});for(var k=0;k<rest;k++)f[ix[k%ix.length]]++;return f;}
var p1=$('p1'),bt=document.querySelector('#bal thead'),bb=document.querySelector('#bal tbody'),bf=document.querySelector('#bal tfoot');
$('bAdd').innerHTML='<option value="">＋ Добавить тип…</option>'+ADDT.map(function(t){return '<option>'+t+'</option>';}).join('');
function flags(){var P=B.by!=='area',Q=B.by!=='cnt';return {P:P,Q:Q,kN:B.kn!=='s',kS:B.kn!=='n',
  needA:!P||B.kn==='s',showA:!(P&&Q&&B.kn==='ns'),calcAvg:Q&&B.kn!=='n'};}
function inp(i,k,cls){return '<input class="t-in'+(cls?' '+cls:'')+'" data-i="'+i+'" data-k="'+k+'" value="'+esc(B.rows[i][k]||'')+'"'+(k==='nm'||k==='g'?'':' inputmode="decimal"')+'>';}
function cell(id){return '<td id="'+id+'"></td>';}
function brender(){
  p1.dataset.m=B.m;document.querySelectorAll('.b-seg button').forEach(function(b){b.classList.toggle('on',b.dataset.m===B.m);});
  $('bScope').value=B.sc;$('bKnown').value=B.kn;$('bBy').value=B.by;$('bN').value=B.N||'';$('bA').value=B.A||'';
  var F=flags(),h,x='<th></th>';
  $('fN').style.display=F.kN?'':'none';$('fA').style.display=F.kS?'':'none';
  if(B.m==='fact'){
    h='<th>Тип</th><th>Квартир, шт</th><th>Средняя площадь одной квартиры, м²</th><th>Цель, % по числу</th><th>Доля по числу</th><th>Доля по площади</th><th>Общая площадь типа, м²</th><th>Δ к цели</th>'+x;
    bb.innerHTML=B.rows.map(function(r,i){return '<tr><td>'+inp(i,'nm','nm l')+'</td><td>'+inp(i,'n')+'</td><td>'+inp(i,'a')+'</td><td>'+inp(i,'t')+'</td>'+cell('bs'+i)+cell('bp'+i)+cell('bv'+i)+cell('bd'+i)+'<td><button type="button" class="t-btn bx" data-i="'+i+'" title="Удалить тип">×</button></td></tr>';}).join('');
    bf.innerHTML='<tr><td>Итого</td>'+cell('fn')+cell('fa')+cell('ft')+cell('fs')+cell('fp')+cell('fv')+'<td></td><td></td></tr>';
  }else{
    h='<th>Тип</th><th>Группа</th>'+(F.P?'<th>Цель, % по числу</th>':'')+(F.Q?'<th>Цель, % по площади</th>':'')+(F.showA?'<th>Средняя площадь одной квартиры, м²</th><th>Диапазон площади: от, м²</th><th>до, м²</th>':'')+
      '<th>Квартир, шт</th><th class="b-rg">Диапазон, шт</th><th>Общая площадь типа, м²</th>'+(F.calcAvg?'<th>Средняя площадь по расчёту, м²</th>':'')+'<th>Доля по числу</th><th>Доля по площади</th>'+x;
    bb.innerHTML=B.rows.map(function(r,i){return '<tr><td>'+inp(i,'nm','nm l')+'</td><td>'+inp(i,'g','nm l')+'</td>'+(F.P?'<td>'+inp(i,'t')+'</td>':'')+(F.Q?'<td>'+inp(i,'q')+'</td>':'')+(F.showA?'<td>'+inp(i,'a')+'</td><td>'+inp(i,'lo')+'</td><td>'+inp(i,'hi')+'</td>':'')+
      '<td id="rn'+i+'" class="out"></td><td id="rg'+i+'" class="b-rg"></td>'+cell('rv'+i)+(F.calcAvg?cell('ra'+i):'')+cell('rs'+i)+cell('rp'+i)+'<td><button type="button" class="t-btn bx" data-i="'+i+'" title="Удалить тип">×</button></td></tr>';}).join('');
    bf.innerHTML='<tr><td>Итого</td><td></td>'+(F.P?cell('gt'):'')+(F.Q?cell('gq'):'')+(F.showA?'<td></td><td></td><td></td>':'')+'<td id="gn" class="out"></td><td id="gg" class="b-rg"></td>'+cell('gv')+(F.calcAvg?cell('ga'):'')+cell('gs')+cell('gp')+'<td></td></tr>';
    $('bNeed').textContent=F.showA?(F.needA?'Средняя площадь одной квартиры нужна по каждому типу: без неё площадь не перевести в штуки.':'Средняя площадь типов необязательна: с ней посчитается площадь квартир по типам.'+(F.Q?' Тогда же сверятся доли по площади.':(F.kS?' Тогда же сверится общая площадь.':''))):'Средняя площадь каждого типа считается сама: из общей площади и долей по площади.';
  }
  bt.innerHTML='<tr>'+h+'</tr>';
  var gl=groupList();
  $('bGrp').innerHTML=gl.length?'<p class="t-hint" style="margin:12px 0 6px">Группы типов (по ТЗ): впишите целевую долю группы, и калькулятор проверит, что доли типов в ней сходятся с группой.</p><div class="t-sc"><table class="t-tbl" id="bGt"><thead><tr><th>Группа</th><th>Цель, %</th><th>Сумма долей типов, %</th><th>Квартир, шт</th><th>Доля по числу, %</th><th>Доля по площади, %</th></tr></thead><tbody>'+gl.map(function(g,k){return '<tr><td class="l">'+esc(g)+'</td><td><input class="t-in" data-g="'+esc(g)+'" inputmode="decimal" value="'+esc(B.gt[g]||'')+'"></td><td id="gq'+k+'"></td><td id="gn'+k+'"></td><td id="gs'+k+'"></td><td id="gp'+k+'"></td></tr>';}).join('')+'</tbody></table></div>':'';
  $('bGrp').querySelectorAll('input').forEach(function(el){el.addEventListener('input',function(){B.gt[el.dataset.g]=el.value;bsave();bcalc();});});
  bb.querySelectorAll('input[data-k=g]').forEach(function(el){el.addEventListener('change',brender);});
  bb.querySelectorAll('input').forEach(function(el){el.addEventListener('input',function(){B.rows[+el.dataset.i][el.dataset.k]=el.value;bsave();bcalc();});});
  bb.querySelectorAll('.bx').forEach(function(b){b.onclick=function(){if(B.rows.length<2)return;B.rows.splice(+b.dataset.i,1);bsave();brender();};});
  bcalc();
}
function groupList(){var o=[];B.rows.forEach(function(r){var g=String(r.g||'').trim();if(g&&o.indexOf(g)<0)o.push(g);});return o;}
function wrow(k,s,label){return '<div>Сумма долей '+label+' — '+fmt(s,1)+' %, а должна быть 100 %.<button type="button" class="t-btn bnorm" data-k="'+k+'">Нормализовать до 100 %</button></div>';}
function showWarn(err,warn){var w=$('bWarn'),h=err.map(function(e){return '<div>'+e+'</div>';}).join('')+warn.map(function(x){return wrow(x[0],x[1],x[0]==='t'?'по числу':'по площади');}).join('');
  w.innerHTML=h;w.hidden=!h;w.querySelectorAll('.bnorm').forEach(function(b){b.onclick=function(){norm(b.dataset.k);};});}
function norm(k){var v=B.rows.map(function(r){var x=num(r[k]);return isFinite(x)&&x>0?x:0;}),s=sum(v);if(!(s>0))return;
  var r=v.map(function(x){return Math.round(x*1000/s)/10;}),d=Math.round((100-sum(r))*10)/10,mx=0;r.forEach(function(x,i){if(x>r[mx])mx=i;});r[mx]=Math.round((r[mx]+d)*10)/10;
  B.rows.forEach(function(row,i){row[k]=v[i]>0?String(r[i]).replace('.',','):row[k];});bsave();brender();}
var LAST=null;
function bcalc(){if(B.m==='fact')factCalc();else planCalc();}
function factCalc(){
  var R=B.rows,N=0,A=0,n=[],a=[],notes=[],tg=0,anyT=false;
  R.forEach(function(r,i){n[i]=num(r.n);a[i]=num(r.a);if(isFinite(n[i]))N+=n[i];if(isFinite(n[i])&&isFinite(a[i]))A+=n[i]*a[i];var t=num(r.t);if(isFinite(t)){tg+=t;anyT=true;}});
  var rows=[];
  R.forEach(function(r,i){
    var sh=N>0&&isFinite(n[i])?n[i]/N*100:NaN,av=(isFinite(n[i])&&n[i]>0&&isFinite(a[i]))?n[i]*a[i]:NaN,pa=A>0&&isFinite(av)?av/A*100:NaN,t=num(r.t);
    $('bs'+i).textContent=fmt(sh,1);$('bp'+i).textContent=fmt(pa,1);$('bv'+i).textContent=fmt(av,1);
    var d=(isFinite(sh)&&isFinite(t))?sh-t:NaN,c=$('bd'+i);c.textContent=isFinite(d)?((d>0?'+':'')+fmt(d,1)+' п.п.'):'';c.className=isFinite(d)&&Math.abs(d)>2?'bad':'';
    if(isFinite(d)&&Math.abs(d)>2)notes.push(low(r.nm)+': '+(d>0?'больше':'меньше')+' цели на '+fmt(Math.abs(d),1)+' п.п.');
    rows.push([r.nm,cut(n[i],0),cut(a[i],1),cut(t,1),cut(sh,1),cut(pa,1),cut(av,1),cut(d,1)]);
  });
  $('fn').textContent=N>0?fmt(N,0):'';$('fa').textContent=N>0&&A>0?fmt(A/N,1):'';$('ft').textContent=anyT?fmt(tg,1):'';$('fs').textContent=N>0?'100':'';$('fp').textContent=A>0?'100':'';$('fv').textContent=A>0?fmt(A,1):'';
  showWarn([],anyT&&Math.abs(tg-100)>0.05?[['t',tg]]:[]);
  $('balNote').textContent=N>0?('Всего квартир '+fmt(N,0)+(A>0?', общая площадь '+fmt(A,1)+' м², средняя площадь квартиры '+fmt(A/N,1)+' м².':'.')+(notes.length?' Отклонения от цели (больше 2 п.п.): '+notes.join('; ').replace(/\.$/,'')+'.':'')):'Введите число квартир по типам.';
  LAST={head:['Тип','Квартир, шт','Средняя площадь одной квартиры, м²','Цель, % по числу','Доля по числу, %','Доля по площади, %','Общая площадь типа, м²','Δ к цели, п.п.'],rows:rows,
    foot:['Итого',cut(N,0),N>0&&A>0?cut(A/N,1):'',anyT?cut(tg,1):'',N>0?'100':'',A>0?'100':'',A>0?cut(A,1):'',''],text:$('balNote').textContent};
}
function core(a){var n,A;var R=B.rows,F=flags(),N=num(B.N),S=num(B.A);
  var p=R.map(function(r){var v=num(r.t);return isFinite(v)&&v>0?v:0;}),q=R.map(function(r){var v=num(r.q);return isFinite(v)&&v>0?v:0;});
  if(F.P){
      var Nt=F.kN?Math.round(N):Math.round(S/sum(p.map(function(x,j){return x>0?x/100*a[j]:0;})));
      n=lr(Nt,p);
      A=(F.Q&&F.kS)?q.map(function(x){return S*x/100;}):n.map(function(k,j){return isFinite(a[j])?k*a[j]:NaN;});
    }else if(F.kS){
      A=q.map(function(x){return S*x/100;});var raw=A.map(function(x,j){return x>0?x/a[j]:0;});n=lr(Math.round(sum(raw)),raw);
    }else{
      n=lr(Math.round(N),q.map(function(x,j){return x>0?x/a[j]:0;}));A=n.map(function(k,j){return k*a[j];});
    }
  return {n:n,A:A};}
function planCalc(){
  var R=B.rows,F=flags(),L=R.length,i;
  var p=R.map(function(r){var v=num(r.t);return isFinite(v)&&v>0?v:0;}),q=R.map(function(r){var v=num(r.q);return isFinite(v)&&v>0?v:0;}),a=R.map(function(r){var v=num(r.a),lo=num(r.lo),hi=num(r.hi);if(isFinite(v)&&v>0)return v;if(lo>0&&hi>0)return (lo+hi)/2;if(lo>0)return lo;if(hi>0)return hi;return NaN;});
  var aLo=R.map(function(r,j){var v=num(r.lo);return v>0?v:a[j];}),aHi=R.map(function(r,j){var v=num(r.hi);return v>0?v:a[j];}),hasRg=R.some(function(r){return num(r.lo)>0||num(r.hi)>0;});
  p1.dataset.rg=hasRg&&F.showA?'1':'';
  var N=num(B.N),S=num(B.A),err=[],warn=[],sp=sum(p),sq=sum(q);
  if(F.P){if(!(sp>0))err.push('Впишите целевые доли по числу квартир.');else if(Math.abs(sp-100)>0.05)warn.push(['t',sp]);}
  if(F.Q){if(!(sq>0))err.push('Впишите целевые доли по площади.');else if(Math.abs(sq-100)>0.05)warn.push(['q',sq]);}
  if(F.kN&&!(N>0))err.push('Впишите общее число квартир.');
  if(F.kS&&!(S>0))err.push('Впишите общую площадь квартир.');
  var drv=F.P?p:q,miss=R.filter(function(r,i){return drv[i]>0&&!isFinite(a[i]);}).map(function(r){return low(r.nm);});
  if(F.needA&&miss.length)err.push('Нужна средняя площадь одной квартиры: '+miss.join(', ')+'.');
  var n=R.map(function(){return NaN;}),A=n.slice(),avg=n.slice(),note=[],ok=!err.length&&!warn.length;
  if(ok){
    var c0=core(a);n=c0.n;A=c0.A;
    avg=n.map(function(k,j){return k>0&&isFinite(A[j])?A[j]/k:NaN;});
  }
  var Ns=ok?sum(n):NaN,As=ok?sum(A):NaN,aAll=ok&&R.every(function(r,j){return !(n[j]>0)||isFinite(A[j]);}),dP=0,dQ=0,rows=[];
  for(i=0;i<L;i++){
    var sh=ok&&Ns>0?n[i]/Ns*100:NaN,pa=ok&&aAll&&As>0&&isFinite(A[i])?A[i]/As*100:NaN;
    if(F.P&&isFinite(sh))dP=Math.max(dP,Math.abs(sh-p[i]));
    var badQ=F.Q&&!F.kS&&isFinite(pa)&&Math.abs(pa-q[i])>2;if(F.Q&&isFinite(pa))dQ=Math.max(dQ,Math.abs(pa-q[i]));
    $('rn'+i).textContent=ok?fmt(n[i],0):'—';$('rv'+i).textContent=ok&&n[i]>0?fmt(A[i],1):'';if(F.calcAvg)$('ra'+i).textContent=ok?fmt(avg[i],1):'';
    $('rs'+i).textContent=fmt(sh,1);var cp=$('rp'+i);cp.textContent=fmt(pa,1);cp.className=badQ?'bad':'';
    if(ok&&q[i]>0&&!(n[i]>0))note.push('«'+R[i].nm+'»: доля площади меньше одной квартиры, тип не получил ни одной');
    var rr=[R[i].nm];if(F.P)rr.push(cut(p[i],1));if(F.Q)rr.push(cut(q[i],1));rr.push(ok?cut(n[i],0):'',ok&&isFinite(avg[i])?cut(avg[i],1):'',ok&&n[i]>0?cut(A[i],1):'',cut(sh,1),cut(pa,1));rows.push(rr);
  }
  if(F.P)$('gt').textContent=fmt(sp,1);if(F.Q)$('gq').textContent=fmt(sq,1);
  $('gn').textContent=ok?fmt(Ns,0):'—';$('gv').textContent=ok&&aAll?fmt(As,1):'';if(F.calcAvg)$('ga').textContent=ok&&aAll&&Ns>0?fmt(As/Ns,1):'';
  $('gs').textContent=ok?'100':'';$('gp').textContent=ok&&aAll?'100':'';
  var rgTxt='';
  if(ok&&hasRg&&F.showA){
    var cl=core(aLo),ch=core(aHi),nl=[],nh=[],tl=[],th=[];
    function rg(x,y,d){var u=Math.min(x,y),v=Math.max(x,y);return Math.abs(u-v)<(d?0.05:0.5)?fmt(u,d):fmt(u,d)+'–'+fmt(v,d);}
    var Nl=sum(cl.n),Nh=sum(ch.n),Al=sum(cl.A),Ah=sum(ch.A);
    for(i=0;i<L;i++){$('rg'+i).textContent=n[i]>0||cl.n[i]>0||ch.n[i]>0?rg(cl.n[i],ch.n[i],0):'';}
    $('gg').textContent=rg(Nl,Nh,0);
    rgTxt=' С учётом диапазонов площадей: квартир '+rg(Nl,Nh,0)+(isFinite(Al)&&isFinite(Ah)?', площадь квартир '+rg(Al,Ah,1)+' м²':'')+' (крайние значения: все типы с наименьшей или с наибольшей площадью). В таблице расчёт по средним значениям.';
  }else{for(i=0;i<L;i++){var cg=$('rg'+i);if(cg)cg.textContent='';}var gg=$('gg');if(gg)gg.textContent='';}
  var GL=groupList(),gTxt=[];
  GL.forEach(function(g,k){
    if(!$('gq'+k))return;
    var idx=[];R.forEach(function(r,j){if(String(r.g||'').trim()===g)idx.push(j);});
    var sh=sum(idx.map(function(j){return F.P?p[j]:q[j];})),tg=num(B.gt[g]);
    var c1=$('gq'+k);c1.textContent=fmt(sh,1);c1.className=isFinite(tg)&&Math.abs(sh-tg)>0.05?'bad':'';
    var gn=ok?sum(idx.map(function(j){return n[j];})):NaN,ga=ok&&aAll?sum(idx.map(function(j){return A[j];})):NaN;
    $('gn'+k).textContent=ok?fmt(gn,0):'';$('gs'+k).textContent=ok&&Ns>0?fmt(gn/Ns*100,1):'';$('gp'+k).textContent=ok&&aAll&&As>0?fmt(ga/As*100,1):'';
    if(isFinite(tg)&&Math.abs(sh-tg)>0.05)gTxt.push('группа «'+g+'»: сумма долей типов '+fmt(sh,1)+' %, цель '+fmt(tg,1)+' %');
  });
  var blank=!(sp>0)&&!(sq>0)&&!(N>0)&&!(S>0);showWarn(blank?[]:err,warn);
  var txt='';
  if(ok){
    var W={'здание':'На здание','этаж':'На этаж','секцию':'На секцию'}[B.sc]||'На здание';
    txt=W+': '+fmt(Ns,0)+' кв. — '+R.map(function(r,j){return n[j]>0?low(r.nm)+' '+fmt(n[j],0):null;}).filter(Boolean).join(', ')+'.';
    if(aAll&&As>0)txt+=' Площадь квартир '+fmt(As,1)+' м², средняя квартира '+fmt(As/Ns,1)+' м².';
    else if(F.kS&&Ns>0)txt+=' Средняя квартира '+fmt(S/Ns,1)+' м². Чтобы получить площадь каждого типа, впишите средние площади типов или задайте доли по площади.';
    else txt+=' Чтобы получить площадь квартир, впишите среднюю площадь каждого типа.';
    if(F.P&&dP>0.05)txt+=' После округления до целых квартир доли по числу отличаются от цели не больше чем на '+fmt(dP,1)+' п.п.';
    if(F.Q&&!F.kS&&aAll)txt+=dQ>2?' При этих средних площадях доли по площади расходятся с целью до '+fmt(dQ,1)+' п.п. (выделено): поправьте средние площади или доли.':' Доли по площади при этих средних площадях совпадают с целью (отличие до '+fmt(dQ,1)+' п.п.).';
    if(F.calcAvg&&F.showA)txt+=' Средняя площадь по расчёту — та, при которой площадь типа разложится ровно на целое число квартир.';
    if(F.kS&&!(F.Q)&&aAll){var dS=As-S;txt+=' По средним площадям выходит '+fmt(As,1)+' м² из '+fmt(S,1)+' м²'+(Math.abs(dS)>=0.05?' ('+(dS>0?'+':'−')+fmt(Math.abs(dS),1)+' м²).':'.');}
    if(!F.P&&F.kN){var dN=Ns-N;if(dN)txt+=' Из площади и средних площадей выходит '+fmt(Ns,0)+' квартир, а задано '+fmt(N,0)+' ('+(dN>0?'+':'−')+fmt(Math.abs(dN),0)+'): проверьте средние площади.';}
    if(rgTxt)txt+=rgTxt;
    if(gTxt.length)txt+=' Расхождение с целями групп: '+gTxt.join('; ')+'.';
    if(note.length)txt+=' '+note.join('; ')+'.';
  }else txt='Результат появится, когда будут заполнены поля выше.';
  $('balNote').textContent=txt;
  var head=['Тип'];if(F.P)head.push('Цель, % по числу');if(F.Q)head.push('Цель, % по площади');head.push('Квартир, шт','Средняя площадь, м²','Общая площадь типа, м²','Доля по числу, %','Доля по площади, %');
  var foot=['Итого'];if(F.P)foot.push(cut(sp,1));if(F.Q)foot.push(cut(sq,1));foot.push(ok?cut(Ns,0):'',ok&&aAll&&Ns>0?cut(As/Ns,1):'',ok&&aAll?cut(As,1):'',ok?'100':'',ok&&aAll?'100':'');
  LAST={head:head,rows:rows,foot:foot,text:txt,n:n,avg:avg,ok:ok};
}
document.querySelectorAll('.b-seg button').forEach(function(b){b.onclick=function(){B.m=b.dataset.m;bsave();brender();};});
[['bScope','sc'],['bKnown','kn'],['bBy','by']].forEach(function(x){$(x[0]).onchange=function(){B[x[1]]=this.value;bsave();brender();};});
[['bN','N'],['bA','A']].forEach(function(x){$(x[0]).addEventListener('input',function(){B[x[1]]=this.value;bsave();bcalc();});});
$('bAdd').onchange=function(){var v=this.value;this.value='';if(!v)return;B.rows.push(brow(v==='Свой тип'?'Новый тип':v));bsave();brender();
  var ins=bb.querySelectorAll('input.nm');var last=ins[ins.length-1];if(last&&v==='Свой тип'){last.focus();last.select();}};
$('bSet').onchange=function(){var v=this.value;this.value='';if(!v)return;
  var has=B.rows.some(function(r){return r.n||r.a||r.t||r.q;});if(has&&!confirm('Заменить список типов? Числа по текущим типам будут сброшены.'))return;
  B.rows=PRESET[v].map(brow);bsave();brender();};
$('balClr').onclick=function(){if(!confirm('Очистить все числа в балансе? Список типов останется.'))return;B.rows.forEach(function(r){r.n='';r.a='';r.t='';r.q='';});B.N='';B.A='';bsave();brender();};
$('bCopy').onclick=function(){if(!LAST)return;var t=[LAST.head].concat(LAST.rows,[LAST.foot]).map(function(r){return r.join('\t');}).join('\n')+'\n\n'+LAST.text;copyText(t,this,'Скопировать таблицу');};
$('bToFact').onclick=function(){if(!LAST||!LAST.ok){alert('Сначала заполните поля, чтобы получился результат');return;}
  B.rows.forEach(function(r,i){r.n=String(LAST.n[i]);if(isFinite(LAST.avg[i])&&LAST.n[i]>0)r.a=String(Math.round(LAST.avg[i]*10)/10).replace('.',',');});
  B.m='fact';bsave();brender();$('balNote').textContent+=' Штуки перенесены из подбора по структуре.';};
$('balArc').onclick=function(){var arc=lsGet('isp_tep_archive_v1',[]);if(!arc.length){alert('Архив калькулятора пуст в этом браузере');return;}
  var same=B.rows.length===4&&B.rows.every(function(r,i){return r.nm===PRESET.base[i];});
  if(!same){if(!confirm('В калькуляторе 4 типа квартир. Заменить текущий список типов на них?'))return;B.rows=PRESET.base.map(brow);}
  var d=arc[0].data||{};['c_s','c_1','c_2','c_3'].forEach(function(x,i){var v=d['tp_'+x]||d['tz_'+x];if(v)B.rows[i].n=v;});bsave();brender();
  $('balNote').textContent+=' Подставлено из расчёта «'+(arc[0].name||'без названия')+'». Проверьте, на что даны числа: на секцию или на дом.';};
brender();
/* ---------- реестр замечаний ---------- */
var RK='isp_remarks_v1',SEC=['АР','КР','ОВ','ВК','ЭОМ','СС','ПОС','ПБ','ООС','Другое'],ST=['Новое','В работе','Отвечено','Принято','Снято'];
var R=lsGet(RK,[]);
var rf=$('rfil');ST.forEach(function(s){var o=document.createElement('option');o.value=s;o.textContent=s;rf.appendChild(o);});
function sel(opts,v,cls){return '<select class="t-in l '+cls+'">'+opts.map(function(o){return '<option'+(o===v?' selected':'')+'>'+o+'</option>';}).join('')+'</select>';}
function rrender(){
  var tb=document.querySelector('#rtb tbody');tb.innerHTML='';var f=rf.value,shown=0;
  R.forEach(function(r,i){
    if(f&&r.s!==f)return;shown++;
    var tr=document.createElement('tr');tr.style.verticalAlign='top';
    tr.innerHTML='<td style="text-align:left">'+(i+1)+'</td><td>'+sel(SEC,r.sec,'f-sec')+'</td><td><textarea class="t-ta f-t" style="min-height:70px;min-width:200px">'+esc(r.t||'')+'</textarea></td><td><textarea class="t-ta f-a" style="min-height:70px;min-width:200px">'+esc(r.a||'')+'</textarea></td><td><input class="t-in l f-w" value="'+esc(r.w||'')+'"></td><td><input class="t-in l f-d" value="'+esc(r.d||'')+'" placeholder="дд.мм"></td><td>'+sel(ST,r.s,'f-s')+'</td><td><button type="button" class="t-btn f-x">Удалить</button></td>';
    function bind(c,k){tr.querySelector(c).addEventListener('input',function(){R[i][k]=this.value;lsSet(RK,R);cnt();});}
    bind('.f-sec','sec');bind('.f-t','t');bind('.f-a','a');bind('.f-w','w');bind('.f-d','d');
    tr.querySelector('.f-s').addEventListener('change',function(){R[i].s=this.value;lsSet(RK,R);cnt();});
    tr.querySelector('.f-sec').addEventListener('change',function(){R[i].sec=this.value;lsSet(RK,R);});
    tr.querySelector('.f-x').onclick=function(){if(confirm('Удалить замечание '+(i+1)+'?')){R.splice(i,1);lsSet(RK,R);rrender();}};
    tb.appendChild(tr);
  });cnt();
}
function cnt(){var c={};R.forEach(function(r){c[r.s]=(c[r.s]||0)+1;});$('rcnt').textContent='Всего '+R.length+(R.length?': '+ST.filter(function(s){return c[s];}).map(function(s){return s.toLowerCase()+' '+c[s];}).join(', '):'');}
rf.onchange=rrender;
$('rAdd').onclick=function(){R.push({sec:'АР',t:'',a:'',w:'',d:'',s:'Новое'});lsSet(RK,R);rf.value='';rrender();};
function csv(){var q=function(x){return '"'+String(x==null?'':x).replace(/"/g,'""')+'"';};var rows=[['№','Раздел','Замечание','Ответ или решение','Ответственный','Срок','Статус']].concat(R.map(function(r,i){return [i+1,r.sec,r.t,r.a,r.w,r.d,r.s];}));return '﻿'+rows.map(function(r){return r.map(q).join(';');}).join('\r\n');}
$('rCsv').onclick=function(){dlText('zamechaniya-ekspertizy.csv',csv(),'text/csv;charset=utf-8');};
$('rJson').onclick=function(){dlText('zamechaniya-ekspertizy.json',JSON.stringify(R,null,1),'application/json');};
$('rImp').onclick=function(){$('rFile').click();};
$('rFile').onchange=function(){var f=this.files[0];if(!f)return;var fr=new FileReader();fr.onload=function(){try{var o=JSON.parse(fr.result);if(!Array.isArray(o))throw 0;R=o;lsSet(RK,R);rrender();}catch(e){alert('Не удалось прочитать файл');}};fr.readAsText(f);this.value='';};
rrender();
/* ---------- чек-лист АР ---------- */
var CK='isp_check_ar_v1',cs=lsGet(CK,{checked:{},obj:'',who:''});
var cbox=$('chk'),total=0;
CHECK.forEach(function(g,gi){
  var d=document.createElement('div');d.style.marginBottom='14px';d.innerHTML='<h3 style="margin:0 0 6px;font-size:15px">'+g[0]+'</h3>';
  g[1].forEach(function(it,ii){total++;var id='ck_'+gi+'_'+ii;var l=document.createElement('label');l.style.cssText='display:flex;gap:10px;align-items:flex-start;padding:6px 0;border-bottom:1px solid #eee9de;font-size:14px;line-height:1.4;cursor:pointer';
    l.innerHTML='<input type="checkbox" id="'+id+'" style="margin-top:3px"'+(cs.checked[id]?' checked':'')+'><span>'+esc(it)+'</span>';
    l.querySelector('input').addEventListener('change',function(){cs.checked[id]=this.checked;cprog();});d.appendChild(l);});
  cbox.appendChild(d);
});
$('cObj').value=cs.obj||'';$('cWho').value=cs.who||'';
$('cObj').addEventListener('input',function(){cs.obj=this.value;lsSet(CK,cs);});$('cWho').addEventListener('input',function(){cs.who=this.value;lsSet(CK,cs);});
function cprog(){var n=0;Object.keys(cs.checked).forEach(function(k){if(cs.checked[k])n++;});lsSet(CK,cs);$('cProg').textContent='Отмечено '+n+' из '+total+'.';}
cprog();
$('cReset').onclick=function(){if(!confirm('Сбросить все отметки?'))return;cs.checked={};lsSet(CK,cs);document.querySelectorAll('#chk input').forEach(function(c){c.checked=false;});cprog();};
$('cCopy').onclick=function(){var t='Проверка АР: '+(cs.obj||'объект не указан')+(cs.who?' · проверил '+cs.who:'')+'\n\nНе пройдено:\n',k=0,p=0;
  CHECK.forEach(function(g,gi){g[1].forEach(function(it,ii){if(cs.checked['ck_'+gi+'_'+ii])p++;else{k++;t+=k+'. ['+g[0]+'] '+it+'\n';}});});
  if(!k)t+='все пункты отмечены\n';t+='\nПройдено '+p+' из '+total+'.';copyText(t,this,'Скопировать итог');};
/* ---------- банк промптов ---------- */
var PK='isp_prompts_v1',mine=lsGet(PK,[]);
function all(){return PROMPTS.map(function(p){return {title:p.title,tag:p.tag,text:p.text,own:false};}).concat(mine.map(function(p,i){return {title:p.title,tag:'Свои',text:p.text,own:true,i:i};}));}
function prender(){
  var q=$('pq').value.trim().toLowerCase(),box=$('plist');box.innerHTML='';var n=0;
  all().forEach(function(p){
    if(q&&(p.title+' '+p.text).toLowerCase().indexOf(q)<0)return;n++;
    var d=document.createElement('div');d.className='t-sec';d.style.margin='8px 0 0';d.style.padding='12px 14px';
    d.innerHTML='<div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap"><b style="font-size:14.5px">'+esc(p.title)+'</b><span class="t-chip" style="cursor:default">'+esc(p.tag)+'</span><span style="flex:1"></span><button type="button" class="t-btn c">Копировать</button>'+(p.own?'<button type="button" class="t-btn x">Удалить</button>':'')+'</div><pre class="t-pre" style="margin-top:8px">'+esc(p.text)+'</pre>';
    d.querySelector('.c').onclick=function(){copyText(p.text,this,'Копировать');};
    if(p.own)d.querySelector('.x').onclick=function(){if(confirm('Удалить промпт?')){mine.splice(p.i,1);lsSet(PK,mine);prender();}};
    box.appendChild(d);
  });
  $('pcnt').textContent='Найдено: '+n;
}
$('pq').addEventListener('input',prender);
$('pAdd').onclick=function(){var t=$('pnT').value.trim(),x=$('pnX').value.trim();if(!t||!x){alert('Заполните название и текст');return;}mine.push({title:t,text:x});lsSet(PK,mine);$('pnT').value='';$('pnX').value='';prender();};
$('pExp').onclick=function(){dlText('prompts-biuro.json',JSON.stringify(mine,null,1),'application/json');};
prender();
})();
"""

BAL_CSS = r"""
.b-seg{display:inline-flex;flex-wrap:wrap;border:1px solid #c9c2b2;border-radius:9px;overflow:hidden;margin:4px 0 12px}
.b-seg button{flex:1 1 auto;height:34px;padding:0 14px;border:0;background:#fff;color:var(--ink);font:700 13px/1 var(--sans);cursor:pointer}
.b-seg button+button{border-left:1px solid #c9c2b2}
.b-seg button.on{background:var(--ink);color:var(--paper)}
.b-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(225px,1fr));gap:10px 12px;margin:2px 0 4px}
.b-grid label{display:block;font-size:12.5px;line-height:1.3;color:var(--muted);margin:0 0 4px}
.b-warn{padding:10px 14px;border-radius:10px;background:var(--blush);font-size:13.5px;line-height:1.5;margin:10px 0 0}
.b-warn div+div{margin-top:4px}.b-warn .t-btn{margin-left:8px}
#bal .t-in{min-width:78px}#bal .t-in.nm{min-width:220px;text-align:left}
#bal td.out{font-weight:700;color:var(--ink)}
#bal tfoot td{font-weight:700;border-top:1px solid #d9d3c6}
#bal .bx{width:30px;padding:0;font-size:16px}
#p1 .t-row select{max-width:100%}
#p1:not([data-rg="1"]) .b-rg{display:none}
#bGt td.l{text-align:left}#bGt .t-in{min-width:70px;max-width:110px}
#p1[data-m="fact"] .b-plan,#p1[data-m="plan"] .b-fact{display:none!important}
"""

def safe(o):
    return json.dumps(o, ensure_ascii=False).replace("</", "<\\/")

def build():
    js = JS.replace("__CHECK__", safe(CHECK)).replace("__PROMPTS__", safe(collect_prompts()))
    return C.page("mini", "Мини-инструменты", BODY.replace("__NAV__", C.nav("mini")), js, BAL_CSS)

if __name__ == "__main__":
    C.run("mini", "Мини-инструменты", "Мини-инструменты", build)
