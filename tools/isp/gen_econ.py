#!/usr/bin/env python3
"""Экономическое обоснование для заказчика → corp/econ.html (под паролем бюро ISP_PASS).
Три сценария (оптимистичный, реалистичный, пессимистичный), до трёх вариантов объекта, готовый пояснительный текст.
Все данные остаются в браузере. Цифры в примере условные, не рыночные."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tools_common as C

BODY = r"""
<div class="t-bar"><b>Экономика</b><button type="button" id="bSave" class="pri">Сохранить</button><button type="button" id="bEx">Пример</button><button type="button" id="bNew">Новый</button><button type="button" id="bJson">Скачать JSON</button><button type="button" id="bImp">Загрузить JSON</button><input type="file" id="fImp" accept=".json,application/json" style="display:none"><button type="button" id="bPrint">Печать</button>__NAV__</div>
<main class="t-wrap band">
<h1 class="display">Экономическое <span class="g">обоснование</span></h1>
<p class="t-hint"><b>Сейчас открыт условный пример, это не рыночные данные.</b> Введите до трёх вариантов объекта и параметры проекта. Страница считает выручку, затраты, прибыль, дисконтированный результат (NPV), пик финансирования и срок окупаемости в трёх сценариях и собирает готовый текст для заказчика. Данные остаются в вашем браузере, на сервер ничего не уходит.</p>
<div class="t-leg"><span><i style="background:#FFF7C9"></i>поле для ввода</span><span><i style="background:#fff"></i>считается само</span><span><i style="background:var(--blush)"></i>убыток или не окупается</span></div>

<section class="t-sec"><h2>Объект <span style="color:var(--gray)">и варианты</span></h2>
<div class="t-name"><div class="f"><label class="t-hint" for="oName" style="margin:0 0 4px">Название объекта</label><input class="t-in l" id="oName" placeholder="Например, жилой дом, Луганск"></div>
<div class="f"><label class="t-hint" for="oSrc" style="margin:0 0 4px">Источник цен и себестоимости</label><input class="t-in l" id="oSrc" placeholder="Анализ рынка бюро, смета, КП подрядчика"></div></div>
<p class="t-hint" style="margin-top:12px">Пустой вариант не считается. Продаваемая площадь — то, что приносит выручку (квартиры, офисы). Общая площадь — по ней считается стоимость строительства.</p>
<div class="t-sc"><table class="t-tbl" id="vTbl"><thead><tr><th>Показатель</th><th>Вариант А</th><th>Вариант Б</th><th>Вариант В</th></tr></thead><tbody></tbody></table></div></section>

<section class="t-sec"><h2>Параметры <span style="color:var(--gray)">проекта</span></h2>
<div class="t-two">
<div class="f"><label for="land">Земля, ТУ и подготовка, ₽</label><input class="t-in" id="land" inputmode="decimal"></div>
<div class="f"><label for="des">Проектирование и прочее, % к стоимости строительства</label><input class="t-in" id="des" inputmode="decimal"></div>
<div class="f"><label for="com">Коммерческие расходы, % от выручки</label><input class="t-in" id="com" inputmode="decimal"></div>
<div class="f"><label for="tax">Налог на прибыль, % (по системе заказчика)</label><input class="t-in" id="tax" inputmode="decimal"></div>
<div class="f"><label for="tb">Срок строительства, мес</label><input class="t-in" id="tb" inputmode="decimal"></div>
<div class="f"><label for="ss">Старт продаж, мес от начала</label><input class="t-in" id="ss" inputmode="decimal"></div>
<div class="f"><label for="sl">Срок продаж, мес</label><input class="t-in" id="sl" inputmode="decimal"></div>
<div class="f"><label for="rate">Ставка дисконтирования, % годовых</label><input class="t-in" id="rate" inputmode="decimal"></div>
</div></section>

<section class="t-sec"><h2>Сценарии</h2>
<p class="t-hint">Каждый сценарий сдвигает цену и себестоимость относительно базовых значений варианта и меняет начало продаж. Стартовые значения для примера: замените своими.</p>
<div class="t-sc"><table class="t-tbl"><thead><tr><th>Параметр</th><th>Оптимистичный</th><th>Реалистичный</th><th>Пессимистичный</th></tr></thead><tbody>
<tr><td>Цена продажи, Δ %</td><td><input class="t-in" id="sp_o" inputmode="decimal"></td><td><input class="t-in" id="sp_r" inputmode="decimal"></td><td><input class="t-in" id="sp_p" inputmode="decimal"></td></tr>
<tr><td>Себестоимость, Δ %</td><td><input class="t-in" id="sc_o" inputmode="decimal"></td><td><input class="t-in" id="sc_r" inputmode="decimal"></td><td><input class="t-in" id="sc_p" inputmode="decimal"></td></tr>
<tr><td>Сдвиг начала продаж, мес</td><td><input class="t-in" id="sd_o" inputmode="decimal"></td><td><input class="t-in" id="sd_r" inputmode="decimal"></td><td><input class="t-in" id="sd_p" inputmode="decimal"></td></tr>
</tbody></table></div></section>

<section class="t-sec"><h2>Результат <span style="color:var(--gray)">по сценариям</span></h2>
<div id="res"></div></section>

<section class="t-sec"><h2>Текст <span style="color:var(--gray)">для заказчика</span></h2>
<p class="t-hint">Текст собирается из ваших цифр. Его можно править прямо здесь, затем скопировать или скачать (при изменении цифр выше текст собирается заново, правьте в последнюю очередь). Фразы в квадратных скобках заполните сами.</p>
<textarea class="t-ta" id="txt" style="min-height:360px"></textarea>
<div class="t-row no-print"><button type="button" class="t-btn pri" id="bCopy">Скопировать текст</button><button type="button" class="t-btn" id="bTxt">Скачать .txt</button><button type="button" class="t-btn" id="bReset">Собрать заново</button></div></section>
</main>
"""

JS = C.COMMON_JS + r"""
(function(){
var V=['A','B','C'],VN={A:'А',B:'Б',C:'В'};
var VF=[['vn','Название варианта','t'],['va','Продаваемая площадь, м²'],['vt','Общая площадь для затрат, м²'],['vp','Цена продажи, ₽/м²'],['vc','Себестоимость строительства, ₽/м²']];
var SC=[['o','оптимистичном'],['r','реалистичном'],['p','пессимистичном']],SCN={o:'Оптимистичный',r:'Реалистичный',p:'Пессимистичный'};
var KEY='isp_econ_v1';
var tb=document.querySelector('#vTbl tbody');
VF.forEach(function(f){var tr=document.createElement('tr');var h='<td>'+f[1]+'</td>';
  V.forEach(function(v){h+='<td><input class="t-in'+(f[2]==='t'?' l':'')+'" id="'+f[0]+'_'+v+'" '+(f[2]==='t'?'':'inputmode="decimal" ')+'autocomplete="off"></td>';});
  tr.innerHTML=h;tb.appendChild(tr);});
var IDS=['oName','oSrc','land','des','com','tax','tb','ss','sl','rate'];
SC.forEach(function(s){['sp','sc','sd'].forEach(function(k){IDS.push(k+'_'+s[0]);});});
VF.forEach(function(f){V.forEach(function(v){IDS.push(f[0]+'_'+v);});});
var EX={oName:'Условный пример: жилой дом со встроенными офисами',oSrc:'[указать источник цен и себестоимости]',land:'450000000',des:'8',com:'3',tax:'0',tb:'30',ss:'6',sl:'30',rate:'18',
 sp_o:'7',sp_r:'0',sp_p:'-10',sc_o:'-3',sc_r:'0',sc_p:'10',sd_o:'-2',sd_r:'0',sd_p:'6',
 vn_A:'Базовый',va_A:'15200',vt_A:'22470',vp_A:'185000',vc_A:'68000',
 vn_B:'С увеличенной долей студий',va_B:'15800',vt_B:'22900',vp_B:'188000',vc_B:'70000',vn_C:'',va_C:'',vt_C:'',vp_C:'',vc_C:''};
function g(i){return num($(i).value);}
function nz(x){return isFinite(x)?x:0;}
function calc(v,s){
  var A=g('va_'+v),Tt=g('vt_'+v),P=g('vp_'+v),Cc=g('vc_'+v);
  if(!isFinite(A)||!isFinite(Tt)||!isFinite(P)||!isFinite(Cc))return null;
  var N=Math.max(1,Math.round(nz(g('tb')))),L=Math.max(1,Math.round(nz(g('sl')))),S=Math.max(0,Math.round(nz(g('ss'))+nz(g('sd_'+s))));
  var dp=nz(g('sp_'+s))/100,dc=nz(g('sc_'+s))/100;
  var rev=A*P*(1+dp),build=Tt*Cc*(1+dc)*(1+nz(g('des'))/100),land=nz(g('land')),com=rev*nz(g('com'))/100;
  var T=Math.max(N,S+L)+1,cf=[],i;for(i=0;i<=T;i++)cf.push(0);
  cf[0]-=land;for(i=1;i<=N;i++)cf[i]-=build/N;
  for(i=S+1;i<=S+L;i++){cf[i]+=rev/L;cf[i]-=com/L;}
  var pre=rev-build-land-com,taxv=pre>0?pre*nz(g('tax'))/100:0;cf[S+L]-=taxv;
  var profit=pre-taxv,cost=build+land+com+taxv;
  var rm=Math.pow(1+nz(g('rate'))/100,1/12)-1,npv=0,cum=0,peak=0,pay=null,neg=false;
  for(i=0;i<=T;i++){npv+=cf[i]/Math.pow(1+rm,i);cum+=cf[i];if(cum<peak)peak=cum;if(cum<0)neg=true;if(neg&&pay===null&&cum>=0)pay=i;}
  return {rev:rev,cost:cost,profit:profit,margin:cost>0?profit/cost*100:NaN,npv:npv,peak:-peak,pay:pay};
}
function mln(x,d){return isFinite(x)?fmt(x/1e6,d==null?1:d):'—';}
var R={},LASTT='';
function render(){
  var vs=V.filter(function(v){return calc(v,'r')!==null;});R={};
  var box=$('res');box.innerHTML='';
  if(!vs.length){box.innerHTML='<p class="t-hint">Заполните хотя бы один вариант: площади, цену и себестоимость.</p>';return;}
  vs.forEach(function(v){R[v]={};SC.forEach(function(s){R[v][s[0]]=calc(v,s[0]);});});
  var M=[['rev','Выручка, млн ₽',function(r){return mln(r.rev);}],['cost','Затраты, млн ₽',function(r){return mln(r.cost);}],
         ['profit','Прибыль, млн ₽',function(r){return mln(r.profit);}],['margin','Рентабельность затрат, %',function(r){return fmt(r.margin,1);}],
         ['npv','NPV, млн ₽',function(r){return mln(r.npv);}],['peak','Пик финансирования, млн ₽',function(r){return mln(r.peak);}],
         ['pay','Окупаемость, мес от начала',function(r){return r.pay===null?'не окупается':String(r.pay);}]];
  M.forEach(function(m){
    var t=document.createElement('table');t.className='t-tbl';t.style.marginBottom='14px';
    var h='<thead><tr><th>'+m[1]+'</th><th>Оптимистичный</th><th>Реалистичный</th><th>Пессимистичный</th></tr></thead><tbody>';
    vs.forEach(function(v){
      h+='<tr><td>'+esc(name(v))+'</td>';
      SC.forEach(function(s){var r=R[v][s[0]],bad=(m[0]==='profit'||m[0]==='npv')?r[m[0]]<0:(m[0]==='pay'?r.pay===null:false);
        var best='';if((m[0]==='npv')&&vs.length>1){var mx=-Infinity;vs.forEach(function(w){if(R[w][s[0]].npv>mx)mx=R[w][s[0]].npv;});if(r.npv===mx&&!bad)best=' good';}
        h+='<td class="'+(bad?'bad':'')+best+'">'+m[2](r)+'</td>';});
      h+='</tr>';});
    t.innerHTML=h+'</tbody>';var wr=document.createElement('div');wr.className='t-sc';wr.appendChild(t);box.appendChild(wr);
  });
  buildText(vs);
}
function esc(s){return String(s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c];});}
function name(v){var n=$('vn_'+v).value.trim();return 'Вариант '+VN[v]+(n?' «'+n+'»':'');}
function sh(x){x=Math.round(x);return x>0?'начало продаж сдвинуто на '+x+' мес. позже':(x<0?'начало продаж на '+Math.abs(x)+' мес. раньше':'без сдвига начала продаж');}
function pn(x){return x>0?'+'+fmt(x,0)+' %':(x<0?'−'+fmt(Math.abs(x),0)+' %':'без изменений');}
function money(r){return r.profit>=0?'прибыль '+mln(r.profit)+' млн ₽ (рентабельность затрат '+fmt(r.margin,1)+' %)':'убыток '+mln(-r.profit)+' млн ₽';}
function buildText(vs){
  var T=[];
  var nm=$('oName').value.trim()||'объект';
  T.push('Экономическое обоснование: '+nm+'.');
  T.push('Расчёт выполнен для '+vs.length+' '+(vs.length===1?'варианта':'вариантов')+' в трёх сценариях. Оптимистичный: цена продажи '+pn(nz(g('sp_o')))+', себестоимость '+pn(nz(g('sc_o')))+', '+sh(nz(g('sd_o')))+'. Реалистичный: цена '+pn(nz(g('sp_r')))+', себестоимость '+pn(nz(g('sc_r')))+', '+sh(nz(g('sd_r')))+'. Пессимистичный: цена '+pn(nz(g('sp_p')))+', себестоимость '+pn(nz(g('sc_p')))+', '+sh(nz(g('sd_p')))+'. Срок строительства '+fmt(nz(g('tb')),0)+' мес., период продаж '+fmt(nz(g('sl')),0)+' мес., ставка дисконтирования '+fmt(nz(g('rate')),0)+' % годовых.');
  vs.forEach(function(v){
    var r=R[v].r,o=R[v].o,p=R[v].p;
    var s=name(v)+'. Продаваемая площадь '+fmt(g('va_'+v),0)+' м², общая площадь '+fmt(g('vt_'+v),0)+' м². В реалистичном сценарии выручка '+mln(r.rev)+' млн ₽, затраты '+mln(r.cost)+' млн ₽, '+money(r)+'. Пик потребности в финансировании '+mln(r.peak)+' млн ₽, ';
    s+=(r.pay===null?'в рамках расчётного периода проект не окупается':'проект окупается на '+r.pay+'-м месяце от начала')+'. NPV '+mln(r.npv)+' млн ₽. ';
    s+='В оптимистичном сценарии '+money(o)+', в пессимистичном '+(p.profit>=0?money(p)+'.':money(p)+'.');
    T.push(s);
  });
  if(vs.length>1){
    var bestR=vs[0],bestP=vs[0];vs.forEach(function(v){if(R[v].r.npv>R[bestR].r.npv)bestR=v;if(R[v].p.npv>R[bestP].p.npv)bestP=v;});
    var c='Сравнение: по NPV в реалистичном сценарии лидирует '+name(bestR)+' ('+mln(R[bestR].r.npv)+' млн ₽).';
    c+=(bestP===bestR?' Тот же вариант лучше и в пессимистичном сценарии.':' В пессимистичном сценарии лучше '+name(bestP)+' ('+mln(R[bestP].p.npv)+' млн ₽): он устойчивее к ухудшению цены и затрат.');
    var neg=vs.filter(function(v){return R[v].p.profit<0;});
    if(neg.length)c+=' В пессимистичном сценарии убыточны: '+neg.map(name).join(', ')+'.';
    T.push(c);
  }
  T.push('Расчёт ориентировочный. Цены и себестоимость приняты по: '+($('oSrc').value.trim()||'[указать источник]')+'. Налоговые и кредитные условия, а также темп продаж уточняются на следующих стадиях.');
  LASTT=T.join('\n\n');$('txt').value=LASTT;
}
function snapshot(){var o={};IDS.forEach(function(i){o[i]=$(i).value;});return o;}
function apply(o){IDS.forEach(function(i){$(i).value=(o&&o[i]!=null)?o[i]:'';});render();}
IDS.forEach(function(i){$(i).addEventListener('input',render);});
$('txt').addEventListener('input',function(){});
$('bSave').onclick=function(){var ok=lsSet(KEY,snapshot());var b=this;b.textContent=ok?'Сохранено':'Скачайте JSON';setTimeout(function(){b.textContent='Сохранить';},1600);if(!ok)dlText('econ.json',JSON.stringify(snapshot(),null,1),'application/json');};
$('bEx').onclick=function(){apply(EX);};
$('bNew').onclick=function(){if(confirm('Очистить все поля?'))apply({});};
$('bJson').onclick=function(){dlText(($('oName').value||'econ').replace(/[^\wА-Яа-яЁё.-]+/g,'_')+'.json',JSON.stringify({name:$('oName').value,data:snapshot()},null,1),'application/json');};
$('bImp').onclick=function(){$('fImp').click();};
$('fImp').onchange=function(){var f=this.files[0];if(!f)return;var r=new FileReader();r.onload=function(){try{var o=JSON.parse(r.result);apply(o.data||o);}catch(e){alert('Не удалось прочитать файл');}};r.readAsText(f);this.value='';};
$('bPrint').onclick=function(){window.print();};
$('bCopy').onclick=function(){copyText($('txt').value,this,'Скопировать текст');};
$('bTxt').onclick=function(){dlText('econ-text.txt',$('txt').value);};
$('bReset').onclick=function(){render();};
apply(lsGet(KEY,null)||EX);
})();
"""

def build():
    return C.page("econ", "Экономика", BODY.replace("__NAV__", C.nav("econ")), JS)

if __name__ == "__main__":
    C.run("econ", "Экономика", "Экономика", build)
