/* Вход в методическое пособие: содержимое после обложки зашифровано (AES-GCM) и открывается паролем потока */
(function(){
  var d=document, el=d.getElementById('gateData'); if(!el) return;
  var D=JSON.parse(el.textContent), locked=true, KEY='guide_k_'+D.id;
  var form=d.getElementById('iGate'), inp=d.getElementById('iPw'), msg=d.getElementById('iGateMsg'), btn=form&&form.querySelector('button');
  var DOWN='К обучению <span class="i-arr">↓</span>';
  var want=location.hash.length>1?decodeURIComponent(location.hash.slice(1)):'';
  d.body.classList.add('is-locked');
  d.querySelectorAll('script').forEach(function(s){ s.setAttribute('data-ran','1'); });
  function b2u(s){ var b=atob(s), u=new Uint8Array(b.length); for(var i=0;i<b.length;i++) u[i]=b.charCodeAt(i); return u; }
  function u2b(u){ var s=''; for(var i=0;i<u.length;i++) s+=String.fromCharCode(u[i]); return btoa(s); }
  var S=window.crypto&&crypto.subtle;
  function content(K){ return S.importKey('raw',K,'AES-GCM',false,['decrypt']).then(function(k){ return S.decrypt({name:'AES-GCM',iv:b2u(D.iv)},k,b2u(D.c)); }).then(function(b){ return new TextDecoder().decode(b); }); }
  function fromPass(p){
    p=String(p).trim().toLowerCase();
    return S.importKey('raw',new TextEncoder().encode(p),'PBKDF2',false,['deriveKey']).then(function(m){
      return S.deriveKey({name:'PBKDF2',salt:b2u(D.s),iterations:D.it,hash:'SHA-256'},m,{name:'AES-GCM',length:256},false,['decrypt']);
    }).then(function(wk){
      var i=0; return (function next(){
        if(i>=D.w.length) return Promise.reject();
        var w=D.w[i++];
        return S.decrypt({name:'AES-GCM',iv:b2u(w[0])},wk,b2u(w[1])).catch(next);
      })();
    }).then(function(K){ return new Uint8Array(K); });
  }
  function runScripts(root){
    Array.prototype.slice.call(root.querySelectorAll('script')).forEach(function(s){
      if(s.getAttribute('data-ran')) return;
      var n=d.createElement('script'); n.text=s.textContent; s.setAttribute('data-ran','1'); n.setAttribute('data-ran','1'); s.parentNode.replaceChild(n,s);
    });
  }
  function toDown(nudge){ if(!form) return; form.outerHTML='<a class="i-down'+(nudge?' i-nudge':'')+'" href="#toc">'+DOWN+'</a>'; form=null; }
  function go(){ if(want){ var t=want; want=''; setTimeout(function(){ window.jumpTo(t); },350); } }
  /* искры из центра пилюли */
  function burst(pill,n,delay){
    var C=['#2B4FD8','#1A82FF','#EDC3D2','#BED0EE','#13234B'], G=['✦','✧','✦','•'];
    var fr=form.getBoundingClientRect(), pr=pill.getBoundingClientRect();
    var cx=pr.left-fr.left+pr.width/2, cy=pr.top-fr.top+pr.height/2;
    for(var i=0;i<n;i++){
      var a=Math.random()*Math.PI*2, r=70+Math.random()*140, s=d.createElement('span');
      s.className='i-spark'; s.textContent=G[i%G.length];
      s.style.cssText='--x:'+(cx+(Math.random()-.5)*pr.width*.8)+'px;--y:'+cy+'px;--dx:'+Math.round(Math.cos(a)*r)+'px;--dy:'+Math.round(Math.sin(a)*r*.7-25)+'px;--s:'+(10+Math.random()*14)+'px;--c:'+C[i%C.length]+';--d:'+(delay+Math.random()*.25)+'s';
      form.appendChild(s);
    }
  }
  function wakeMenu(){
    var ls=d.querySelectorAll('.sd-nav a[data-s]');
    Array.prototype.forEach.call(ls,function(a,i){ a.style.transitionDelay=(i*45)+'ms'; });
    d.body.classList.remove('is-locked');
    setTimeout(function(){ Array.prototype.forEach.call(ls,function(a){ a.style.transitionDelay=''; }); },ls.length*45+700);
  }
  function magic(){
    var pill=form.querySelector('.i-gate-pill');
    inp.disabled=true; btn.disabled=true; msg.textContent='';
    var say=d.createElement('span'); say.className='i-gate-say'; say.innerHTML=DOWN; pill.appendChild(say);
    if(window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches){ wakeMenu(); toDown(false); go(); return; }
    form.classList.add('opening');
    burst(pill,22,0); burst(pill,16,.45); burst(pill,10,.95);
    var g=d.querySelector('.i-cover .i-h1 .g'); if(g){ g.classList.add('i-shine'); setTimeout(function(){ g.classList.remove('i-shine'); },2400); }
    setTimeout(wakeMenu,350);
    setTimeout(function(){ form.classList.add('settle'); },1900);
    setTimeout(function(){ toDown(true); go(); },2800);
  }
  function unlock(html,K,fresh){
    try{ localStorage.setItem(KEY,u2b(K)); }catch(e){}
    d.querySelector('.i-cover').insertAdjacentHTML('afterend',html);
    runScripts(d.getElementById('iApp'));
    var after=d.getElementById('afterUnlock');
    if(after){ var n=d.createElement('script'); n.text=after.textContent; n.setAttribute('data-ran','1'); d.body.appendChild(n); }
    locked=false;
    if(window.initScrollSpy) window.initScrollSpy();
    if(fresh&&form){ magic(); return; }
    d.body.classList.remove('is-locked'); toDown(false);
    if(want) setTimeout(function(){ window.jumpTo(want); want=''; },60);
  }
  /* до ввода пароля навигация ничего не открывает, но запоминает, куда хотели */
  function nudge(){ if(!inp) return; window.scrollTo({top:0,behavior:'smooth'}); inp.focus({preventScroll:true}); form.classList.remove('shake'); void form.offsetWidth; form.classList.add('shake'); }
  var j0=window.jumpTo; window.jumpTo=function(id){ if(locked){ want=id; nudge(); return; } return j0(id); };
  if(!S){ if(msg) msg.textContent='Откройте страницу в современном браузере'; return; }
  var saved=null; try{ saved=localStorage.getItem(KEY); }catch(e){}
  if(saved){ var K0=b2u(saved); content(K0).then(function(h){ unlock(h,K0,false); },function(){ try{localStorage.removeItem(KEY);}catch(e){} }); }
  if(form) form.addEventListener('submit',function(e){
    e.preventDefault(); var v=inp.value; if(!v.trim()){ nudge(); return; }
    btn.disabled=true; msg.textContent='';
    fromPass(v).then(function(K){ return content(K).then(function(h){ unlock(h,K,true); }); }).catch(function(){
      btn.disabled=false; msg.textContent='Неверный пароль'; inp.select(); nudge();
    });
  });
})();
