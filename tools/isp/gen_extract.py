#!/usr/bin/env python3
"""Данные из PDF и изображений → corp/extract.html (под паролем бюро ISP_PASS).
Страница не читает PDF сама: документы обрабатывает локальный скрипт extract_local.py на компьютере бюро (OCR Tesseract),
а здесь загружается его JSON, показываются найденные числа с фрагментами для проверки и результат уходит в архив калькулятора ТЭП."""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tools_common as C
from fields_isp import FIELDS

BODY = r"""
<div class="t-bar"><b>Данные из PDF</b><button type="button" id="bSend" class="pri">В калькулятор</button><button type="button" id="bJson">Скачать JSON</button>__NAV__</div>
<main class="t-wrap band">
<h1 class="display">Данные из <span class="g">PDF и сканов</span></h1>
<p class="t-hint">Для БТИ, ТЭП, ПЗЗ и других документов, которые нельзя отправлять за пределы России. Документ обрабатывает скрипт на компьютере бюро, без интернета. Здесь вы загружаете его результат, проверяете найденные числа по фрагментам и отправляете в калькулятор.</p>

<section class="t-sec"><h2>Как получить данные</h2>
<ol class="t-out">
<li>Один раз установите программы: Python, затем в командной строке <b>pip install pypdf pypdfium2 pillow python-docx</b>, затем Tesseract OCR (установщик с языком «Russian»). Файл скрипта <b>extract_local.py</b> лежит в папке tools/isp репозитория; его устанавливает Александр.</li>
<li>Для ТЭП: <b>python extract_local.py тэп.pdf --role tep --name "Объект" --out объект.json</b></li>
<li>Для ТЗ в тот же файл: <b>python extract_local.py тз.pdf --role tz --merge объект.json --out объект.json</b></li>
<li>Загрузите <b>объект.json</b> ниже. Проверьте каждое число по документу. Нажмите «В калькулятор».</li>
</ol>
<div class="t-note">Скан распознаётся с ошибками: цифры 0, 6, 8 и запятые легко путаются. Плохой скан даёт плохие числа, поэтому проверка человеком обязательна. Работает без видеокарты; следующая ступень (открытая модель Qwen3-VL, видеокарта от 12 ГБ) нужна для сложных таблиц и чертежей и подключается отдельно.</div></section>

<section class="t-sec"><h2>Результат <span style="color:var(--gray)">скрипта</span></h2>
<div class="t-row"><button type="button" class="t-btn" id="bLoad">Загрузить JSON</button><input type="file" id="fLoad" accept=".json,application/json" style="display:none"><span class="t-hint" id="srcNote" style="margin:0"></span></div>
<div class="t-name" style="margin-top:12px"><div class="f"><label class="t-hint" for="oName" style="margin:0 0 4px">Название объекта</label><input class="t-in l" id="oName"></div><div class="f"><label class="t-hint" for="oStage" style="margin:0 0 4px">Стадия / заметка</label><input class="t-in l" id="oStage"></div></div>
<div class="t-hd" style="margin-top:14px;grid-template-columns:minmax(0,1.2fr) minmax(0,1.5fr) minmax(0,1.5fr)"><span>Показатель</span><span style="text-align:left">По ТЗ</span><span style="text-align:left">По ТЭП</span></div>
<div id="map"></div>
<div class="t-two" style="margin-top:14px"><div class="f"><label for="kNorm">Норма коэффициента эффективности</label><input class="t-in" id="kNorm" inputmode="decimal"></div>
<div class="f"><label for="kMode">Формулировка</label><select class="t-in" id="kMode"><option value="max">не более</option><option value="min">не менее</option></select></div>
<div class="f"><label for="resNorm">Обеспеченность, м²/чел</label><input class="t-in" id="resNorm" inputmode="decimal"></div></div></section>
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
function load(o){
  var d=o.data||o;FOUND=o.found||{};
  FIELDS.forEach(function(f){['tz_','tp_'].forEach(function(p){var id=p+f[0];$(id).value=d[id]||'';chips(id,FOUND[id]);});});
  ['kNorm','kMode','resNorm','oStage'].forEach(function(i){if(d[i]!=null)$(i).value=d[i];});
  $('oName').value=o.name||d.oName||'';
  var s=(o.sources||(o.source?[o.source]:[])).map(function(x){return x.file+' ('+(x.role==='tz'?'ТЗ':'ТЭП')+(x.ocr_pages?', OCR страниц: '+x.ocr_pages:'')+')';}).join('; ');
  $('srcNote').textContent=s?'Источник: '+s:'';
}
function data(){var o={};FIELDS.forEach(function(f){['tz_','tp_'].forEach(function(p){var v=$(p+f[0]).value.trim();if(v)o[p+f[0]]=v;});});
  ['kNorm','kMode','resNorm','oStage'].forEach(function(i){var v=$(i).value;if(v)o[i]=v;});o.tol='5';return o;}
$('bLoad').onclick=function(){$('fLoad').click();};
$('fLoad').onchange=function(){var f=this.files[0];if(!f)return;var r=new FileReader();r.onload=function(){try{load(JSON.parse(r.result));}catch(e){alert('Не удалось прочитать файл: нужен JSON от extract_local.py');}};r.readAsText(f,'utf-8');this.value='';};
$('bSend').onclick=function(){var d=data();if(Object.keys(d).length<3){alert('Нет данных: загрузите JSON');return;}
  var it={name:$('oName').value||'Из PDF без названия',date:new Date().toLocaleString('ru-RU')+' · из PDF',data:d};
  var a=lsGet(KEY,[]);a.unshift(it);var ok=lsSet(KEY,a);var b=this;b.textContent=ok?'Отправлено: откройте «Архив» в калькуляторе':'Скачайте JSON';setTimeout(function(){b.textContent='В калькулятор';},2600);
  if(!ok)dlText('extract.json',JSON.stringify({name:it.name,data:d},null,1),'application/json');};
$('bJson').onclick=function(){dlText(($('oName').value||'extract').replace(/[^\wА-Яа-яЁё.-]+/g,'_')+'.json',JSON.stringify({name:$('oName').value||'Из PDF',data:data()},null,1),'application/json');};
})();
"""

def build():
    js = JS.replace("__FIELDS__", json.dumps([[k, n, u] for k, n, u, _ in FIELDS], ensure_ascii=False))
    return C.page("extract", "Данные из PDF", BODY.replace("__NAV__", C.nav("extract")), js)

if __name__ == "__main__":
    C.run("extract", "Данные из PDF", "Данные из PDF", build)
