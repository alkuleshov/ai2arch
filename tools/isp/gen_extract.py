#!/usr/bin/env python3
"""Данные из PDF и изображений → corp/extract.html (под паролем бюро ISP_PASS).
Страница не читает PDF сама: числа приходят из ИИ-чата (запросы для копирования) или из локального скрипта extract_local.py (необязательно),
а здесь вставляется ответ, показываются найденные числа с фрагментами для проверки и результат уходит в архив калькулятора ТЭП."""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tools_common as C
from fields_isp import FIELDS

BODY = r"""
<div class="t-bar"><button type="button" id="bSend" class="pri">В калькулятор</button><button type="button" id="bJson">Скачать JSON</button>__NAV__</div>
<main class="t-wrap band">
<h1 class="display">Данные из <span class="g">PDF и сканов</span></h1>
<p class="t-hint">Берёте ТЭП из БТИ или проекта и задание на проектирование, получаете из них числа для калькулятора. Проще всего через ИИ-чат: копируете готовый запрос, прикладываете документ, вставляете ответ сюда. Каждое число сверяется с документом перед отправкой в калькулятор.</p>

<section class="t-sec"><h2>Как получить данные через ИИ-чат</h2>
<ol class="t-out">
<li>Откройте ChatGPT, Claude или другой чат, который вам разрешено использовать для рабочих документов.</li>
<li>Нажмите «Копировать запрос» ниже (для ТЭП или для ТЗ и ГПЗУ), вставьте его в чат и приложите PDF, фото или скан документа.</li>
<li>Скопируйте ответ чата целиком и вставьте его в поле «Ответ чата» в разделе ниже. Нажмите «Разобрать ответ».</li>
<li>Проверьте каждое число: под полем показан фрагмент документа, откуда оно взято. Нажмите «В калькулятор».</li>
</ol>
<div class="t-note">Чат тоже ошибается в цифрах на плохих сканах, поэтому сверка с документом обязательна. Документы, которые нельзя отправлять за пределы бюро или России, в облачный чат не загружайте: для них есть локальный вариант, он описан в конце страницы.</div>
<div class="t-two" style="margin-top:10px"><div><button type="button" class="t-btn" id="cpTep">Копировать запрос для ТЭП</button><p class="t-hint" style="margin:6px 0 0">Техническо-экономические показатели: БТИ, проект, технический план.</p></div>
<div><button type="button" class="t-btn" id="cpTz">Копировать запрос для ТЗ или ГПЗУ</button><p class="t-hint" style="margin:6px 0 0">Задание на проектирование, ГПЗУ или выписка из ПЗЗ: нормы, предельная плотность и процент застройки.</p></div></div>
<details style="margin-top:12px"><summary style="cursor:pointer;font-weight:700">Показать текст запроса для ТЭП</summary><pre id="pTep" style="white-space:pre-wrap;font:12px/1.5 var(--sans);background:#fff;border:1px solid #c9c2b2;border-radius:10px;padding:12px;margin-top:8px"></pre></details>
<details style="margin-top:8px"><summary style="cursor:pointer;font-weight:700">Показать текст запроса для ТЗ или ГПЗУ</summary><pre id="pTz" style="white-space:pre-wrap;font:12px/1.5 var(--sans);background:#fff;border:1px solid #c9c2b2;border-radius:10px;padding:12px;margin-top:8px"></pre></details>
</section>

<section class="t-sec"><h2>Результат <span style="color:var(--gray)">распознавания</span></h2>
<label class="t-hint" for="paste" style="margin:0 0 4px;display:block">Ответ чата (ТЭП и ТЗ можно вставлять по очереди: данные дополняют друг друга)</label>
<textarea class="t-in l" id="paste" rows="5" placeholder="Вставьте сюда ответ чата" style="width:100%;font:12px/1.4 var(--sans)"></textarea>
<div class="t-row" style="margin-top:8px"><button type="button" class="t-btn" id="bParse">Разобрать ответ</button><span class="t-hint" id="parseNote" style="margin:0"></span></div>
<div class="t-row" style="margin-top:8px"><button type="button" class="t-btn" id="bLoad">Или загрузить файл JSON</button><input type="file" id="fLoad" accept=".json,application/json" style="display:none"><span class="t-hint" id="srcNote" style="margin:0"></span></div>
<div class="t-name" style="margin-top:12px"><div class="f"><label class="t-hint" for="oName" style="margin:0 0 4px">Название объекта</label><input class="t-in l" id="oName"></div><div class="f"><label class="t-hint" for="oStage" style="margin:0 0 4px">Стадия / заметка</label><input class="t-in l" id="oStage"></div></div>
<div class="t-hd" style="margin-top:14px;grid-template-columns:minmax(0,1.2fr) minmax(0,1.5fr) minmax(0,1.5fr)"><span>Показатель</span><span style="text-align:left">По ТЗ</span><span style="text-align:left">По ТЭП</span></div>
<div id="map"></div>
<div class="t-two" style="margin-top:14px"><div class="f"><label for="kNorm">Норма коэффициента эффективности</label><input class="t-in" id="kNorm" inputmode="decimal"></div>
<div class="f"><label for="kMode">Формулировка</label><select class="t-in" id="kMode"><option value="max">не более</option><option value="min">не менее</option></select></div>
<div class="f"><label for="resNorm">Обеспеченность, м²/чел</label><input class="t-in" id="resNorm" inputmode="decimal"></div>
<div class="f"><label for="dNorm">Плотность застройки, не более</label><input class="t-in" id="dNorm" inputmode="decimal"></div>
<div class="f"><label for="dUnit">Единица плотности</label><select class="t-in" id="dUnit"><option value="k">коэффициент (м²/м²)</option><option value="ha">тыс. м²/га</option></select></div>
<div class="f"><label for="fpNorm">Процент застройки, не более, %</label><input class="t-in" id="fpNorm" inputmode="decimal"></div></div></section>

<section class="t-sec"><details><summary style="cursor:pointer;font-weight:700;font-size:18px">Необязательно: распознавание на своём компьютере</summary>
<p class="t-hint" style="margin-top:10px">Нужно только для документов, которые нельзя отправлять в облачные чаты. Настраивается один раз на одном компьютере бюро, остальным сотрудникам делать это не нужно: достаточно получить готовый JSON и загрузить его выше.</p>
<ol class="t-out">
<li>Установите Python, затем в командной строке <b>pip install pypdf pypdfium2 pillow python-docx</b>, затем Tesseract OCR (установщик с языком «Russian»). Файл скрипта <b>extract_local.py</b> лежит в папке tools/isp репозитория; его устанавливает Александр.</li>
<li>Для ТЭП: <b>python extract_local.py тэп.pdf --role tep --name "Объект" --out объект.json</b></li>
<li>Для ТЗ в тот же файл: <b>python extract_local.py тз.pdf --role tz --merge объект.json --out объект.json</b></li>
<li>Загрузите <b>объект.json</b> кнопкой выше и проверьте числа.</li>
</ol>
<div class="t-note">Скан распознаётся с ошибками: цифры 0, 6, 8 и запятые легко путаются. Работает без видеокарты; для сложных таблиц и чертежей позже подключается открытая модель Qwen3-VL (видеокарта от 12 ГБ).</div></details></section>
</main>
"""

JS = C.COMMON_JS + r"""
(function(){
var FIELDS=__FIELDS__,KEY='isp_tep_archive_v1',FOUND={};
var mapEl=$('map');
FIELDS.forEach(function(f){
  var r=document.createElement('div');r.className='t-r w3';
  r.innerHTML='<label>'+f[1]+', '+f[2]+'</label><div><input class="t-in" id="tz_'+f[0]+'" inputmode="decimal" autocomplete="off"><div id="ctz_'+f[0]+'"></div></div><div><input class="t-in" id="tp_'+f[0]+'" inputmode="decimal" autocomplete="off"><div id="ctp_'+f[0]+'"></div></div>';
  mapEl.appendChild(r);
});
function chips(id,list){var box=$('c'+id);box.innerHTML='';(list||[]).forEach(function(c){var b=document.createElement('button');b.type='button';b.className='t-chip';b.textContent=c.value;b.title='…'+c.context+'…';b.onclick=function(){$(id).value=c.value;};box.appendChild(b);});}
function load(o,merge){
  var d=o.data||o;FOUND=o.found||{};
  FIELDS.forEach(function(f){['tz_','tp_'].forEach(function(p){var id=p+f[0];if(merge&&d[id]==null)return;$(id).value=d[id]!=null?String(d[id]):'';chips(id,FOUND[id]);});});
  ['kNorm','kMode','resNorm','dNorm','dUnit','fpNorm','oStage'].forEach(function(i){if(d[i]!=null)$(i).value=d[i];});
  if(!merge||o.name||d.oName)$('oName').value=o.name||d.oName||'';
  var s=(o.sources||(o.source?[o.source]:[])).map(function(x){return x.file+' ('+(x.role==='tz'?'ТЗ':'ТЭП')+(x.ocr_pages?', OCR страниц: '+x.ocr_pages:'')+')';}).join('; ');
  $('srcNote').textContent=s?'Источник: '+s:'';
}
function data(){var o={};FIELDS.forEach(function(f){['tz_','tp_'].forEach(function(p){var v=$(p+f[0]).value.trim();if(v)o[p+f[0]]=v;});});
  ['kNorm','kMode','resNorm','dNorm','dUnit','fpNorm','oStage'].forEach(function(i){var v=$(i).value;if(v)o[i]=v;});o.tol='5';return o;}
var PT=__PTEP__,PZ=__PTZ__;
$('pTep').textContent=PT;$('pTz').textContent=PZ;
$('cpTep').onclick=function(){copyText(PT,this,'Копировать запрос для ТЭП');};
$('cpTz').onclick=function(){copyText(PZ,this,'Копировать запрос для ТЗ или ГПЗУ');};
$('bParse').onclick=function(){var t=$('paste').value,i=t.indexOf('{'),j=t.lastIndexOf('}'),n=$('parseNote');
  if(i<0||j<i){n.textContent='В ответе не найден JSON: скопируйте ответ чата целиком.';return;}
  try{var o=JSON.parse(t.slice(i,j+1));load(o,true);var k=Object.keys(o.data||o).length;n.textContent='Разобрано полей: '+k+'. Проверьте каждое число по документу.';$('paste').value='';}
  catch(e){n.textContent='Не удалось разобрать: попросите чат выдать только JSON без пояснений.';}};
$('bLoad').onclick=function(){$('fLoad').click();};
$('fLoad').onchange=function(){var f=this.files[0];if(!f)return;var r=new FileReader();r.onload=function(){try{load(JSON.parse(r.result),true);}catch(e){alert('Не удалось прочитать файл: нужен JSON от extract_local.py');}};r.readAsText(f,'utf-8');this.value='';};
$('bSend').onclick=function(){var d=data();if(Object.keys(d).length<3){alert('Нет данных: загрузите JSON');return;}
  var it={name:$('oName').value||'Из PDF без названия',date:new Date().toLocaleString('ru-RU')+' · из PDF',data:d};
  var a=lsGet(KEY,[]);a.unshift(it);var ok=lsSet(KEY,a);var b=this;b.textContent=ok?'Отправлено: откройте «Архив» в калькуляторе':'Скачайте JSON';setTimeout(function(){b.textContent='В калькулятор';},2600);
  if(!ok)dlText('extract.json',JSON.stringify({name:it.name,data:d},null,1),'application/json');};
$('bJson').onclick=function(){dlText(($('oName').value||'extract').replace(/[^\wА-Яа-яЁё.-]+/g,'_')+'.json',JSON.stringify({name:$('oName').value||'Из PDF',data:data()},null,1),'application/json');};
})();
"""

def prompt(role):
    pre, doc = ("tp_", "ТЭП (технико-экономические показатели)") if role == "tep" else ("tz_", "ТЗ (задание на проектирование), ГПЗУ или выписка из ПЗЗ")
    NOTE = {"gfa": " (по внешним размерам здания, без подземных этажей; общую площадь здания сюда не подставляй)"}
    keys = "\n".join("- %s%s: %s, %s%s" % (pre, k, n, u, NOTE.get(k, "")) for k, n, u, _ in FIELDS)
    extra = ""
    if role == "tz":
        extra = ("\nЕсли в документе есть нормы, добавь в data ещё:\n- kNorm: норма коэффициента эффективности, число\n"
                 "- kMode: \"max\" если «не более» или «не должен превышать», \"min\" если «не менее»\n- resNorm: обеспеченность, м²/чел, число\n"
                 "- dNorm: предельная плотность застройки, число как в документе\n- dUnit: \"ha\" если плотность дана в тыс. м²/га, \"k\" если коэффициентом\n"
                 "- fpNorm: предельный процент застройки, число в процентах (коэффициент 0,4 записывай как 40)\n")
    ex = '{"name": "название объекта", "data": {"%splot": "1234,5", "%sfloors": "9"}, "found": {"%splot": [{"value": "1234,5", "context": "стр. 2: площадь участка 1234,5 м²"}]}}' % (pre, pre, pre)
    return ("Ты помогаешь проектному бюро извлечь числа из документа: %s. Документ приложен (PDF, скан или фото).\n\n"
            "Найди значения показателей по списку ключей:\n%s\n%s\n"
            "Правила:\n1. Берёшь только то, что написано в документе. Ничего не считаешь, не округляешь, не угадываешь. Если показателя нет, пропусти ключ.\n"
            "2. Числа записывай строкой в том виде, как в документе, с запятой как десятичным разделителем, без единиц измерения.\n"
            "3. Если для показателя несколько значений (например, по секциям или по этапам), берёшь итог по зданию целиком; остальные значения перечисли в found.\n"
            "4. Для каждого найденного значения в found дай страницу и короткий дословный фрагмент, откуда оно взято.\n"
            "5. Если цифры на скане плохо читаются, отметь это в context словами «нечётко» и не подставляй догадку.\n\n"
            "Ответ: только один JSON без пояснений и без форматирования, в такой структуре:\n%s") % (doc, keys, extra, ex)

def build():
    js = JS.replace("__FIELDS__", json.dumps([[k, n, u] for k, n, u, _ in FIELDS], ensure_ascii=False))
    js = js.replace("__PTEP__", json.dumps(prompt("tep"), ensure_ascii=False)).replace("__PTZ__", json.dumps(prompt("tz"), ensure_ascii=False))
    return C.page("extract", "Данные из PDF", BODY.replace("__NAV__", C.nav("extract")), js)

if __name__ == "__main__":
    C.run("extract", "Данные из PDF", "Данные из PDF", build)
