#!/usr/bin/env python3
"""Сверка ТЗ и ТЭП как сервис → corp/sverka.html (под паролем бюро ISP_PASS).
Загрузка документов (txt, docx или вставка текста из PDF), разметка «что из документа в какое поле калькулятора»,
перенос результата в архив калькулятора ТЭП (тот же браузер). Всё работает в браузере, на сервер ничего не уходит."""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tools_common as C
from fields_isp import FIELDS, K_NORM, RES_NORM, DENS_NORM, FP_NORM

BODY = r"""
<div class="t-bar"><button type="button" id="bSend" class="pri">В калькулятор</button><button type="button" id="bJson">Скачать JSON</button><button type="button" id="bClear">Очистить</button>__NAV__</div>
<main class="t-wrap band">
<h1 class="display">Сверка <span class="g">ТЗ и ТЭП</span></h1>
<p class="t-hint">Загрузите документы или вставьте их текст. Страница найдёт в тексте числа рядом с названиями показателей и предложит их кнопками; вы выбираете нужное и проверяете по документу. Затем нажмите «В калькулятор»: данные попадут в архив калькулятора ТЭП на этом компьютере. Документы остаются в браузере, на сервер ничего не уходит. Данные заказчика в ИИ не загружаем, но в эту страницу можно: она не отправляет их никуда.</p>
<div class="t-note">Форматы: .txt, .md, .csv и .docx. Для PDF откройте файл, выделите весь текст (Ctrl+A), скопируйте и вставьте в поле. Для сканов, фото и сложных PDF есть страница «Данные из PDF» с готовым запросом для ИИ-чата.</div>

<section class="t-sec"><h2>Документы</h2>
<div class="t-two c2">
<div class="f"><label for="txTZ">ТЗ (задание на проектирование)</label><textarea class="t-ta" id="txTZ" placeholder="Вставьте текст ТЗ или загрузите файл"></textarea>
<div class="t-row"><button type="button" class="t-btn" id="bfTZ">Загрузить файл</button><input type="file" id="fTZ" accept=".txt,.md,.csv,.docx" style="display:none"><span class="t-hint" id="nTZ" style="margin:0"></span></div></div>
<div class="f"><label for="txTP">ТЭП</label><textarea class="t-ta" id="txTP" placeholder="Вставьте текст ТЭП или загрузите файл"></textarea>
<div class="t-row"><button type="button" class="t-btn" id="bfTP">Загрузить файл</button><input type="file" id="fTP" accept=".txt,.md,.csv,.docx" style="display:none"><span class="t-hint" id="nTP" style="margin:0"></span></div></div>
</div>
<div class="t-row"><span class="t-hint" style="margin:0">Выделите число в тексте и запишите его в поле:</span>
<select class="t-in l" id="selF" style="width:auto;min-width:260px"></select>
<button type="button" class="t-btn" id="bSelTZ">из ТЗ → поле ТЗ</button><button type="button" class="t-btn" id="bSelTP">из ТЭП → поле ТЭП</button></div></section>

<section class="t-sec"><h2>Разметка <span style="color:var(--gray)">показателей</span></h2>
<p class="t-hint">Кнопки под полем — числа, найденные рядом с названием показателя (наведите курсор: виден фрагмент документа). Нажмите нужную или впишите число сами. Пустое поле — показателя в документе нет или не найден.</p>
<div class="t-hd" style="grid-template-columns:minmax(0,1.2fr) minmax(0,1.5fr) minmax(0,1.5fr)"><span>Показатель</span><span style="text-align:left">По ТЗ</span><span style="text-align:left">По ТЭП</span></div>
<div id="map"></div></section>

<section class="t-sec"><h2>Нормы <span style="color:var(--gray)">из ТЗ, ПЗЗ или ГПЗУ</span></h2>
<div class="t-two"><div class="f"><label for="kNorm">Норма коэффициента эффективности</label><input class="t-in" id="kNorm" inputmode="decimal"></div>
<div class="f"><label for="kMode">Формулировка</label><select class="t-in" id="kMode"><option value="max">не более</option><option value="min">не менее</option></select></div>
<div class="f"><label for="resNorm">Обеспеченность, м²/чел</label><input class="t-in" id="resNorm" inputmode="decimal"></div>
<div class="f"><label for="dNorm">Плотность застройки, не более</label><input class="t-in" id="dNorm" inputmode="decimal"></div>
<div class="f"><label for="dUnit">Единица плотности</label><select class="t-in" id="dUnit"><option value="k">коэффициент (м²/м²)</option><option value="ha">тыс. м²/га</option></select></div>
<div class="f"><label for="fpNorm">Процент застройки, не более, %</label><input class="t-in" id="fpNorm" inputmode="decimal"></div></div>
<div class="t-name" style="margin-top:12px"><div class="f"><label class="t-hint" for="oName" style="margin:0 0 4px">Название объекта</label><input class="t-in l" id="oName"></div>
<div class="f"><label class="t-hint" for="oStage" style="margin:0 0 4px">Стадия / заметка</label><input class="t-in l" id="oStage"></div></div></section>

<section class="t-sec"><h2>Требования ТЗ <span style="color:var(--gray)">кандидаты</span></h2>
<p class="t-hint">Строки ТЗ с формулировками «не более», «не менее», «должен», «необходимо». Это заготовка для списка требований: проверьте и дополните вручную или запросом в ИИ.</p>
<ol class="t-out" id="reqs"></ol></section>
</main>
"""

JS = C.COMMON_JS + r"""
(function(){
var FIELDS=__FIELDS__;
var KNORM=new RegExp(__KNORM__,'i'),RESN=new RegExp(__RESNORM__,'i'),DENSN=new RegExp(__DENSNORM__,'i'),FPN=new RegExp(__FPNORM__,'i');
var KEY='isp_tep_archive_v1';
var NUM=/(?:\d{1,3}(?:[\s ]\d{3})+|\d+)(?:[.,]\d+)?/g;
var mapEl=$('map'),selF=$('selF');
var CAND={tz:{},tp:{}};
FIELDS.forEach(function(f){
  var r=document.createElement('div');r.className='t-r w3';
  r.innerHTML='<label>'+f[1]+', '+f[2]+'</label>'+
   '<div><input class="t-in" id="tz_'+f[0]+'" inputmode="decimal" autocomplete="off" aria-label="'+f[1]+' по ТЗ"><div class="ch" id="ctz_'+f[0]+'"></div></div>'+
   '<div><input class="t-in" id="tp_'+f[0]+'" inputmode="decimal" autocomplete="off" aria-label="'+f[1]+' по ТЭП"><div class="ch" id="ctp_'+f[0]+'"></div></div>';
  mapEl.appendChild(r);
  var o=document.createElement('option');o.value=f[0];o.textContent=f[1];selF.appendChild(o);
});
function skip(text,idx,len){
  var before=text.slice(Math.max(0,idx-4),idx),after=text.slice(idx+len,idx+len+4);
  if(/(?:п\.|пп\.|№|СП|ГОСТ|N)\s*$/i.test(before))return true;
  if(/^\s*(?:г\.|года|год\b)/i.test(after))return true;
  if(/[мМ]\s*$/.test(before))return true;
  return false;
}
function findCand(text,pattern){
  var re=new RegExp(pattern,'gi'),out=[],seen={},m;
  while((m=re.exec(text))!==null&&out.length<6){
    if(m[0].length===0){re.lastIndex++;continue;}
    var ls=text.lastIndexOf('\n',m.index)+1,le=text.indexOf('\n',m.index);
    if(/коэффициент[а-яё]*\s+эффективност/i.test(text.slice(ls,le<0?text.length:le)))continue;
    var end=m.index+m[0].length,rest=text.slice(end,end+160),nl=rest.indexOf('\n'),seg=nl>=0?rest.slice(0,nl):rest,off=0;
    if(!/\d/.test(seg)&&nl>=0&&!seg.replace(/[\s:;.\-—–]/g,'')){var r2=rest.slice(nl+1),nl2=r2.indexOf('\n');seg=nl2>=0?r2.slice(0,nl2):r2;off=nl+1;}
    NUM.lastIndex=0;var n,k=0;
    while((n=NUM.exec(seg))!==null&&k<2){
      if(skip(seg,n.index,n[0].length)){continue;}
      var v=n[0].replace(/[\s ]/g,'');if(seen[v])continue;seen[v]=1;k++;
      var ctx=text.slice(Math.max(ls,m.index-40),end+off+n.index+n[0].length+20).replace(/\s+/g,' ');
      out.push({v:v,ctx:ctx});if(out.length>=6)break;
    }
  }
  return out;
}
function chips(col,key,list){
  var box=$('c'+col+'_'+key);box.innerHTML='';
  list.forEach(function(c){var b=document.createElement('button');b.type='button';b.className='t-chip';b.textContent=c.v;b.title='…'+c.ctx+'…';
    b.onclick=function(){$(col+'_'+key).value=c.v;};box.appendChild(b);});
}
function analyze(col){
  var text=$(col==='tz'?'txTZ':'txTP').value;
  FIELDS.forEach(function(f){chips(col,f[0],text?findCand(text,f[3]):[]);});
  if(col==='tz'){
    var m=KNORM.exec(text);if(m){$('kMode').value=/менее|меньше|ниже/i.test(m[1])?'min':'max';$('kNorm').value=m[2];}
    var dn=DENSN.exec(text);if(dn){$('dNorm').value=dn[1];$('dUnit').value=dn[2]?'ha':'k';}
    var fq=FPN.exec(text);if(fq){var fv=num(fq[1]);$('fpNorm').value=(fq[2]||fv>1)?fq[1]:fmt(fv*100,0);}
    var r=RESN.exec(text);if(r)$('resNorm').value=r[1];
    reqs(text);
  }
}
function reqs(text){
  var ol=$('reqs');ol.innerHTML='';
  var lines=text.split(/\n+/),n=0;
  lines.forEach(function(l,i){
    var s=l.trim();if(s.length<12||s.length>400)return;
    if(/не\s+более|не\s+менее|не\s+превы|должн|необходим|обязательн|требуется/i.test(s)){
      var li=document.createElement('li');li.textContent=s;li.className='n';ol.appendChild(li);n++;
    }
  });
  if(!n){var li=document.createElement('li');li.className='none';li.textContent='Пока ничего не найдено. Вставьте текст ТЗ.';ol.appendChild(li);}
}
var tm={};
['TZ','TP'].forEach(function(k){
  var col=k.toLowerCase();
  $('tx'+k).addEventListener('input',function(){clearTimeout(tm[k]);tm[k]=setTimeout(function(){analyze(col);},300);});
  $('bf'+k).onclick=function(){$('f'+k).click();};
  $('f'+k).onchange=function(){var f=this.files[0];if(!f)return;var inp=this;
    readFile(f).then(function(t){$('tx'+k).value=t;$('n'+k).textContent=f.name;analyze(col);}).catch(function(e){alert('Не удалось прочитать файл: '+e.message+'. Скопируйте текст из документа и вставьте в поле.');});
    inp.value='';};
});
function readFile(f){
  if(/\.docx$/i.test(f.name))return f.arrayBuffer().then(docx);
  return new Promise(function(ok,bad){var r=new FileReader();r.onload=function(){ok(r.result);};r.onerror=bad;r.readAsText(f,'utf-8');});
}
function docx(buf){
  var dv=new DataView(buf),u8=new Uint8Array(buf),i,eocd=-1;
  for(i=u8.length-22;i>=0;i--){if(dv.getUint32(i,true)===0x06054b50){eocd=i;break;}}
  if(eocd<0)throw new Error('это не docx');
  var cnt=dv.getUint16(eocd+10,true),p=dv.getUint32(eocd+16,true),dec=new TextDecoder('utf-8'),ent=null,k;
  for(k=0;k<cnt;k++){
    var nl=dv.getUint16(p+28,true),xl=dv.getUint16(p+30,true),cl=dv.getUint16(p+32,true);
    var name=dec.decode(u8.subarray(p+46,p+46+nl));
    if(name==='word/document.xml'){ent={m:dv.getUint16(p+10,true),cs:dv.getUint32(p+20,true),off:dv.getUint32(p+42,true)};break;}
    p+=46+nl+xl+cl;
  }
  if(!ent)throw new Error('нет word/document.xml');
  var ln=dv.getUint16(ent.off+26,true),lx=dv.getUint16(ent.off+28,true),st=ent.off+30+ln+lx,data=u8.subarray(st,st+ent.cs);
  function strip(x){return x.replace(/<\/w:p>/g,'\n').replace(/<w:tab\/>/g,'\t').replace(/<\/w:tc>/g,'\t').replace(/<[^>]+>/g,'').replace(/&lt;/g,'<').replace(/&gt;/g,'>').replace(/&quot;/g,'"').replace(/&apos;/g,"'").replace(/&amp;/g,'&');}
  if(ent.m===0)return Promise.resolve(strip(dec.decode(data)));
  if(typeof DecompressionStream==='undefined')throw new Error('браузер не умеет распаковывать docx');
  var ds=new DecompressionStream('deflate-raw'),w=ds.writable.getWriter();w.write(data);w.close();
  return new Response(ds.readable).arrayBuffer().then(function(ab){return strip(dec.decode(ab));});
}
function selText(id){var t=$(id);return t.value.slice(t.selectionStart,t.selectionEnd);}
function pickNum(s){NUM.lastIndex=0;var m=NUM.exec(s);return m?m[0].replace(/[\s ]/g,''):'';}
$('bSelTZ').onclick=function(){var v=pickNum(selText('txTZ'));if(v)$('tz_'+selF.value).value=v;else alert('Выделите число в тексте ТЗ');};
$('bSelTP').onclick=function(){var v=pickNum(selText('txTP'));if(v)$('tp_'+selF.value).value=v;else alert('Выделите число в тексте ТЭП');};
function data(){var o={};FIELDS.forEach(function(f){['tz_','tp_'].forEach(function(p){var v=$(p+f[0]).value.trim();if(v)o[p+f[0]]=v;});});
  ['kNorm','kMode','resNorm','dNorm','dUnit','fpNorm','oName','oStage'].forEach(function(i){var v=$(i).value;if(v)o[i]=v;});if(!o.tol)o.tol='5';return o;}
$('bSend').onclick=function(){
  var d=data();if(Object.keys(d).length<3){alert('Заполните хотя бы несколько показателей');return;}
  var it={name:($('oName').value||'Сверка без названия'),date:new Date().toLocaleString('ru-RU')+' · из сверки',data:d};
  var a=lsGet(KEY,[]);a.unshift(it);var ok=lsSet(KEY,a);var b=this;
  b.textContent=ok?'Отправлено: откройте «Архив» в калькуляторе':'Скачайте JSON';setTimeout(function(){b.textContent='В калькулятор';},2600);
  if(!ok)dlText('sverka.json',JSON.stringify({name:it.name,data:d},null,1),'application/json');
};
$('bJson').onclick=function(){dlText(($('oName').value||'sverka').replace(/[^\wА-Яа-яЁё.-]+/g,'_')+'.json',JSON.stringify({name:$('oName').value||'Сверка',data:data()},null,1),'application/json');};
$('bClear').onclick=function(){if(!confirm('Очистить тексты и поля?'))return;document.querySelectorAll('#map input,#txTZ,#txTP,#kNorm,#resNorm,#dNorm,#fpNorm,#oName,#oStage').forEach(function(e){e.value='';});$('kMode').value='max';$('dUnit').value='k';$('nTZ').textContent='';$('nTP').textContent='';analyze('tz');analyze('tp');};
analyze('tz');analyze('tp');
window.__sverka={analyze:analyze,data:data};
})();
"""

def build():
    js = (JS.replace("__FIELDS__", json.dumps([[k, n, u, p] for k, n, u, p in FIELDS], ensure_ascii=False))
            .replace("__KNORM__", json.dumps(K_NORM, ensure_ascii=False))
            .replace("__RESNORM__", json.dumps(RES_NORM, ensure_ascii=False))
            .replace("__DENSNORM__", json.dumps(DENS_NORM, ensure_ascii=False))
            .replace("__FPNORM__", json.dumps(FP_NORM, ensure_ascii=False)))
    return C.page("sverka", "Сверка ТЗ и ТЭП", BODY.replace("__NAV__", C.nav("sverka")), js,
                  css=".ch{margin-top:4px;min-height:4px}")

if __name__ == "__main__":
    C.run("sverka", "Сверка ТЗ и ТЭП", "Сверка ТЗ и ТЭП", build)
