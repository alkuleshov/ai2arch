#!/usr/bin/env python3
"""Мини-инструменты бюро → corp/mini.html (под паролем бюро ISP_PASS).
Вкладки: баланс типов квартир, реестр замечаний экспертизы, чек-лист проверки АР, банк промптов бюро.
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

<div class="t-pane on" id="p1"><section class="t-sec"><h2>Баланс <span style="color:var(--gray)">типов квартир</span></h2>
<p class="t-hint">По каждому типу введите число квартир и среднюю площадь одной квартиры (например, студии 29 м²). Общая площадь типа считается сама. «Цель» — доля типа в ТЗ в процентах по числу квартир, поле можно оставить пустым.</p>
<div class="t-sc"><table class="t-tbl" id="bal"><thead><tr><th>Тип</th><th>Квартир, шт</th><th>Средняя площадь одной квартиры, м²</th><th>Цель, % по числу</th><th>Доля по числу</th><th>Доля по площади</th><th>Общая площадь типа, м²</th><th>Δ к цели</th></tr></thead><tbody></tbody><tfoot></tfoot></table></div>
<p class="t-hint" id="balNote" style="margin-top:10px"></p>
<div class="t-row"><button type="button" class="t-btn" id="balArc">Взять число квартир из архива калькулятора</button><button type="button" class="t-btn" id="balClr">Очистить</button></div></section></div>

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
var TYPES=['Студии','Однокомнатные','Двухкомнатные и евро','Трёхкомнатные и более'],BK='isp_balance_v2';
var bb=document.querySelector('#bal tbody');
TYPES.forEach(function(t,i){var tr=document.createElement('tr');tr.innerHTML='<td>'+t+'</td><td><input class="t-in" id="bn'+i+'" inputmode="decimal"></td><td><input class="t-in" id="ba'+i+'" inputmode="decimal"></td><td><input class="t-in" id="bt'+i+'" inputmode="decimal"></td><td id="bs'+i+'"></td><td id="bp'+i+'"></td><td id="bv'+i+'"></td><td id="bd'+i+'"></td>';bb.appendChild(tr);});
var BI=[];TYPES.forEach(function(t,i){BI.push('bn'+i,'ba'+i,'bt'+i);});
function bal(){
  var N=0,A=0,i,n=[],a=[];
  for(i=0;i<4;i++){n[i]=num($('bn'+i).value);a[i]=num($('ba'+i).value);if(isFinite(n[i]))N+=n[i];if(isFinite(n[i])&&isFinite(a[i]))A+=n[i]*a[i];}
  var notes=[];
  for(i=0;i<4;i++){
    var sh=N>0&&isFinite(n[i])?n[i]/N*100:NaN,av=(isFinite(n[i])&&n[i]>0&&isFinite(a[i]))?n[i]*a[i]:NaN,pa=A>0&&isFinite(av)?av/A*100:NaN,tg=num($('bt'+i).value);
    $('bs'+i).textContent=fmt(sh,1);$('bp'+i).textContent=fmt(pa,1);$('bv'+i).textContent=fmt(av,1);
    var d=(isFinite(sh)&&isFinite(tg))?sh-tg:NaN,c=$('bd'+i);c.textContent=isFinite(d)?((d>0?'+':'')+fmt(d,1)+' п.п.'):'';c.className=isFinite(d)&&Math.abs(d)>2?'bad':'';
    if(isFinite(d)&&Math.abs(d)>2)notes.push(TYPES[i].toLowerCase()+': '+(d>0?'больше':'меньше')+' цели на '+fmt(Math.abs(d),1)+' п.п.');
  }
  $('balNote').textContent=N>0?('Всего квартир '+fmt(N,0)+(A>0?', общая площадь '+fmt(A,1)+' м², средняя площадь квартиры '+fmt(A/N,1)+' м².':'.')+(notes.length?' Отклонения от цели (больше 2 п.п.): '+notes.join('; ')+'.':'')):'Введите число квартир по типам.';
  var tg=0,any=false;for(i=0;i<4;i++){var t=num($('bt'+i).value);if(isFinite(t)){tg+=t;any=true;}}
  if(any&&Math.abs(tg-100)>0.5)$('balNote').textContent+=' Сумма целей '+fmt(tg,1)+' %, а не 100.';
  lsSet(BK,BI.map(function(id){return $(id).value;}));
}
BI.forEach(function(id){$(id).addEventListener('input',bal);});
var bs=lsGet(BK,null);if(bs)BI.forEach(function(id,i){$(id).value=bs[i]||'';});bal();
$('balClr').onclick=function(){BI.forEach(function(id){$(id).value='';});bal();};
$('balArc').onclick=function(){var a=lsGet('isp_tep_archive_v1',[]);if(!a.length){alert('Архив калькулятора пуст в этом браузере');return;}
  var d=a[0].data||{},k=['c_s','c_1','c_2','c_3'];k.forEach(function(x,i){var v=d['tp_'+x]||d['tz_'+x];if(v)$('bn'+i).value=v;});bal();$('balNote').textContent+=' Подставлено из расчёта «'+(a[0].name||'без названия')+'». Проверьте, на что даны числа: на секцию или на дом.';};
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

def safe(o):
    return json.dumps(o, ensure_ascii=False).replace("</", "<\\/")

def build():
    js = JS.replace("__CHECK__", safe(CHECK)).replace("__PROMPTS__", safe(collect_prompts()))
    return C.page("mini", "Мини-инструменты", BODY.replace("__NAV__", C.nav("mini")), js)

if __name__ == "__main__":
    C.run("mini", "Мини-инструменты", "Мини-инструменты", build)
