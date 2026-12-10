#!/usr/bin/env python3
"""Пояснительная записка не «по рыбе» → corp/zapiska.html (под паролем бюро ISP_PASS).
Шаблоны по типам объектов, заполнение из архива калькулятора ТЭП (тот же браузер) или вручную.
Где данных нет, остаётся пометка [ЗАПОЛНИТЬ: ...]: ничего не выдумываем. Нормативные ссылки в шаблонах не зашиты: перечень берётся из ТЗ."""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tools_common as C

# ключ: (подпись, тип). num — число из калькулятора (ТЭП, при отсутствии ТЗ), calc — считается, text — вводится вручную.
LABELS = {
    "object": ("Название объекта", "text"), "customer": ("Заказчик", "text"), "city": ("Город", "text"), "stage": ("Стадия", "text"),
    "tzref": ("Реквизиты ТЗ (номер, дата)", "text"), "norms": ("Перечень нормативных документов из ТЗ", "text"),
    "plot": ("Площадь участка, м²", "num"), "foot": ("Площадь застройки, м²", "num"), "total": ("Общая площадь здания, м²", "num"), "gfa": ("Суммарная поэтажная площадь надземных этажей, м²", "num"),
    "flats": ("Приведённая площадь квартир, м²", "num"), "office": ("Встроенные помещения, м²", "num"), "mop": ("МОП, м²", "num"),
    "floors": ("Этажность", "num"), "height": ("Высота здания, м", "num"), "sect": ("Секций", "num"), "cnt": ("Квартир всего", "num"),
    "c_s": ("Студии", "num"), "c_1": ("Однокомнатные", "num"), "c_2": ("Двухкомнатные и евро", "num"), "c_3": ("Трёхкомнатные и более", "num"),
    "park": ("Машино-места", "num"), "fireh": ("Пожарно-техническая высота, м", "num"),
    "dens": ("Плотность застройки (коэффициент)", "calc"), "densHa": ("Плотность застройки, тыс. м²/га", "calc"), "fp": ("Процент застройки, %", "calc"), "kEff": ("Коэффициент эффективности", "calc"),
    "avg": ("Средняя площадь квартиры, м²", "calc"), "mopS": ("Доля МОП, %", "calc"),
    "constr": ("Конструктивная система и материалы", "text"), "facade": ("Фасады и отделка", "text"), "fire": ("Степень огнестойкости, класс конструктивной и функциональной пожарной опасности", "text"),
    "mgn": ("Решения по доступности для маломобильных групп", "text"), "func": ("Функциональное назначение и состав помещений", "text"),
    "cap": ("Вместимость или пропускная способность", "text"), "engi": ("Инженерное обеспечение (кратко)", "text"),
}

COMMON_HEAD = """ПОЯСНИТЕЛЬНАЯ ЗАПИСКА
Объект: {{object}}
Заказчик: {{customer}}. Местоположение: {{city}}. Стадия: {{stage}}.

1. Основание для проектирования
Документация разработана на основании задания на проектирование: {{tzref}}.
Перечень нормативных документов, принятых при проектировании (по ТЗ, редакции проверить по официальным источникам): {{norms}}.
"""

T_MKD = COMMON_HEAD + """
2. Земельный участок
Площадь участка — {{plot}} м². Площадь застройки — {{foot}} м². Процент застройки — {{fp}} %. Плотность застройки — {{dens}} ({{densHa}} тыс. м²/га).

3. Объёмно-планировочные решения
Этажность — {{floors}} эт. Высота здания — {{height}} м. Пожарно-техническая высота — {{fireh}} м. Количество секций — {{sect}}.
Общая площадь здания — {{total}} м².
Квартир всего — {{cnt}}, из них студий — {{c_s}}, однокомнатных — {{c_1}}, двухкомнатных и евро — {{c_2}}, трёхкомнатных и более — {{c_3}}.
Приведённая площадь квартир — {{flats}} м². Средняя площадь квартиры — {{avg}} м².
Места общего пользования — {{mop}} м² ({{mopS}} % от общей площади).
Машино-места — {{park}}.

4. Показатели эффективности
Коэффициент эффективности — {{kEff}}.

5. Конструктивные решения
{{constr}}

6. Фасады и отделка
{{facade}}

7. Противопожарные решения
{{fire}}

8. Доступность для маломобильных групп
{{mgn}}

9. Инженерное обеспечение
{{engi}}
"""

T_MKD_OFFICE = COMMON_HEAD + """
2. Земельный участок
Площадь участка — {{plot}} м². Площадь застройки — {{foot}} м². Процент застройки — {{fp}} %. Плотность застройки — {{dens}} ({{densHa}} тыс. м²/га).

3. Функциональное назначение
Жилой дом со встроенными нежилыми помещениями. {{func}}

4. Объёмно-планировочные решения
Этажность — {{floors}} эт. Высота здания — {{height}} м. Пожарно-техническая высота — {{fireh}} м. Количество секций — {{sect}}.
Общая площадь здания — {{total}} м². Встроенные помещения — {{office}} м².
Квартир всего — {{cnt}}, из них студий — {{c_s}}, однокомнатных — {{c_1}}, двухкомнатных и евро — {{c_2}}, трёхкомнатных и более — {{c_3}}.
Приведённая площадь квартир — {{flats}} м². Средняя площадь квартиры — {{avg}} м².
Места общего пользования — {{mop}} м² ({{mopS}} % от общей площади). Машино-места — {{park}}.
Жилая и нежилая части разделены: входные группы, лифты и пути эвакуации раздельные. Подтвердить по плану: [ЗАПОЛНИТЬ при необходимости].

5. Показатели эффективности
Коэффициент эффективности (по формуле ТЗ) — {{kEff}}.

6. Конструктивные решения
{{constr}}

7. Фасады и отделка
{{facade}}

8. Противопожарные решения
{{fire}}

9. Доступность для маломобильных групп
{{mgn}}

10. Инженерное обеспечение
{{engi}}
"""

T_PUBLIC = COMMON_HEAD + """
2. Земельный участок
Площадь участка — {{plot}} м². Площадь застройки — {{foot}} м². Процент застройки — {{fp}} %. Плотность застройки — {{dens}} ({{densHa}} тыс. м²/га).

3. Функциональное назначение и состав помещений
{{func}}
Вместимость или пропускная способность: {{cap}}.

4. Объёмно-планировочные решения
Этажность — {{floors}} эт. Высота здания — {{height}} м. Пожарно-техническая высота — {{fireh}} м.
Общая площадь здания — {{total}} м². Машино-места — {{park}}.

5. Конструктивные решения
{{constr}}

6. Фасады и отделка
{{facade}}

7. Противопожарные решения
{{fire}}

8. Доступность для маломобильных групп
{{mgn}}

9. Инженерное обеспечение
{{engi}}
"""

TEMPLATES = [
    ("mkd", "Жилой многоквартирный дом", T_MKD),
    ("mkd_office", "Жилой дом со встроенными нежилыми помещениями", T_MKD_OFFICE),
    ("public", "Общественное здание", T_PUBLIC),
]

BODY = r"""
<div class="t-bar"><button type="button" id="bCopy" class="pri">Скопировать</button><button type="button" id="bTxt">Скачать .txt</button><button type="button" id="bClear">Очистить поля</button>__NAV__</div>
<main class="t-wrap band">
<h1 class="display">Пояснительная <span class="g">записка</span></h1>
<p class="t-hint">Выберите шаблон по типу объекта и данные расчёта из калькулятора ТЭП (архив этого браузера) или впишите значения. Страница подставляет их в структуру записки. Где данных нет, остаётся пометка [ЗАПОЛНИТЬ: …]: ничего не додумываем. Перечень нормативов и реквизиты ТЗ вносите из документов, в шаблоне их по памяти нет.</p>
<section class="t-sec"><h2>Шаблон <span style="color:var(--gray)">и источник данных</span></h2>
<div class="t-two c2">
<div class="f"><label for="tpl">Тип объекта</label><select class="t-in" id="tpl"></select></div>
<div class="f"><label for="arc">Данные из архива калькулятора ТЭП</label><select class="t-in" id="arc"></select></div></div>
<p class="t-hint" style="margin-top:10px" id="arcNote"></p></section>
<section class="t-sec"><h2>Данные</h2><p class="t-hint">Числа берутся из ТЭП, а если там нет, из ТЗ. Расчётные значения (процент застройки, плотность, коэффициент эффективности, средняя площадь, доля МОП) считаются сами, их можно перебить вручную. Плотность считается только по суммарной поэтажной площади надземных этажей: по общей площади здания она в записку не подставляется.</p><div id="flds"></div></section>
<section class="t-sec"><h2>Текст записки</h2>
<div class="t-note" id="miss"></div>
<textarea class="t-ta" id="out" style="min-height:520px"></textarea>
<p class="t-hint" style="margin-top:8px">При изменении данных текст собирается заново: правьте его в последнюю очередь. Итог сверяет архитектор с моделью и ТЗ.</p></section>
</main>
"""

JS = C.COMMON_JS + r"""
(function(){
var LB=__LABELS__,TP=__TEMPLATES__,KEY='isp_tep_archive_v1';
var tpl=$('tpl'),arc=$('arc'),flds=$('flds'),out=$('out');
TP.forEach(function(t){var o=document.createElement('option');o.value=t[0];o.textContent=t[1];tpl.appendChild(o);});
var VAL={},MAN={};
function keys(text){var r=[],m,re=/\{\{(\w+)\}\}/g;while((m=re.exec(text))!==null){if(r.indexOf(m[1])<0)r.push(m[1]);}return r;}
function cur(){return TP.filter(function(t){return t[0]===tpl.value;})[0];}
function nice(v){var n=num(v);if(!isFinite(n))return String(v);var dg=(String(v).split(/[.,]/)[1]||'').length;return fmt(n,dg);}
function fromArchive(){
  var a=lsGet(KEY,[]),i=parseInt(arc.value,10);VAL={};
  if(isNaN(i)||!a[i])return;var d=a[i].data||{};
  Object.keys(LB).forEach(function(k){if(LB[k][1]!=='num')return;var v=d['tp_'+k];if(v==null||v==='')v=d['tz_'+k];if(v!=null&&v!=='')VAL[k]=nice(v);});
  var g=function(k){return num(VAL[k]);},off=isFinite(g('office'))?g('office'):0;
  var den=g('total'),flats=g('flats');
  function put(k,v,dg){if(isFinite(v))VAL[k]=fmt(v,dg);}
  put('fp',g('foot')/g('plot')*100,1);put('dens',g('gfa')/g('plot'),2);put('densHa',g('gfa')/g('plot')*10,1);put('avg',flats/g('cnt'),1);put('mopS',g('mop')/g('total')*100,1);
  if(isFinite(flats)&&isFinite(den))put('kEff',(flats+off)/(d.kDen==='rooms'&&isFinite(num(d.tp_rooms))?num(d.tp_rooms):den),3);
  if(d.oName&&!MAN.object)VAL.object=d.oName;if(d.oStage&&!MAN.stage)VAL.stage=d.oStage;
  $('arcNote').textContent='Подставлено из расчёта «'+(a[i].name||'без названия')+'» ('+a[i].date+'). Проверьте по документам.';
}
function archList(){
  var a=lsGet(KEY,[]);arc.innerHTML='<option value="">Без данных, заполню вручную</option>';
  a.forEach(function(it,i){var o=document.createElement('option');o.value=i;o.textContent=(it.name||'Без названия')+' — '+it.date;arc.appendChild(o);});
  if(!a.length)$('arcNote').textContent='Архив калькулятора пуст или открыт другой браузер: заполните поля вручную или сохраните расчёт в калькуляторе ТЭП.';
}
function buildFields(){
  flds.innerHTML='';var t=cur();
  keys(t[2]).forEach(function(k){var lb=LB[k]||[k,'text'];
    var r=document.createElement('div');r.className='t-r w2';
    var long=(lb[1]==='text'&&['constr','facade','fire','mgn','func','cap','engi','norms','tzref'].indexOf(k)>=0);
    r.innerHTML='<label for="f_'+k+'">'+lb[0]+'</label>'+(long?'<textarea class="t-ta" id="f_'+k+'" style="min-height:64px"></textarea>':'<input class="t-in l" id="f_'+k+'" autocomplete="off">');
    flds.appendChild(r);
    $('f_'+k).addEventListener('input',function(){MAN[k]=true;VAL[k]=this.value;render(true);});
  });
  fill();
}
function fill(){keys(cur()[2]).forEach(function(k){var e=$('f_'+k);if(e)e.value=VAL[k]!=null?VAL[k]:'';});render(true);}
function render(skipFill){
  var t=cur(),miss=[];
  var txt=t[2].replace(/\{\{(\w+)\}\}/g,function(_,k){var v=VAL[k];if(v!=null&&String(v).trim()!=='')return String(v).trim();if(miss.indexOf(k)<0)miss.push(k);var lb=(LB[k]||[k])[0].split(',')[0];return '[ЗАПОЛНИТЬ: '+lb.charAt(0).toLowerCase()+lb.slice(1)+']';});
  out.value=txt;
  var w='',cs=['c_s','c_1','c_2','c_3'].map(function(k){return num(VAL[k]);}),sum=0,any=false;cs.forEach(function(x){if(isFinite(x)){sum+=x;any=true;}});
  var cn=num(VAL.cnt);if(any&&isFinite(cn)&&sum!==cn)w='<br><b>Проверьте:</b> сумма квартир по типам '+fmt(sum,0)+' не равна общему числу квартир '+fmt(cn,0)+'. Возможно, часть показателей дана на секцию, а часть на дом, или взята из разных документов (ТЗ и ТЭП).';
  var sp=num(VAL.sect);if(isFinite(sp)&&sp>1&&isFinite(cn)&&any&&sum>0&&Math.abs(sum/cn-sp)<0.1*sp&&sum!==cn)w+=' Отношение близко к числу секций ('+fmt(sp,0)+').';
  $('miss').innerHTML=miss.length?'Не заполнено полей: <b>'+miss.length+'</b>. '+miss.map(function(k){return (LB[k]||[k])[0];}).join('; ')+'.'+w:'<span class="t-ok">Все поля заполнены.</span> Сверьте текст с документами и моделью.'+w;
}
tpl.onchange=function(){buildFields();};
arc.onchange=function(){MAN={};fromArchive();fill();};
$('bCopy').onclick=function(){copyText(out.value,this,'Скопировать');};
$('bTxt').onclick=function(){dlText('poyasnitelnaya-zapiska.txt',out.value);};
$('bClear').onclick=function(){if(!confirm('Очистить все поля?'))return;VAL={};MAN={};arc.value='';fill();};
archList();buildFields();
if(arc.options.length>1){arc.selectedIndex=1;fromArchive();fill();}
})();
"""

def build():
    labels = {k: list(v) for k, v in LABELS.items()}
    js = JS.replace("__LABELS__", json.dumps(labels, ensure_ascii=False)).replace("__TEMPLATES__", json.dumps([list(t) for t in TEMPLATES], ensure_ascii=False))
    return C.page("zapiska", "Пояснительная записка", BODY.replace("__NAV__", C.nav("zapiska")), js)

if __name__ == "__main__":
    C.run("zapiska", "Пояснительная записка", "Пояснительная записка", build)
