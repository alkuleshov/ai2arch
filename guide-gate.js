/* Вход в методическое пособие: содержимое после обложки зашифровано (AES-GCM) и открывается паролем или e-mail слушателя */
(function(){
  var d=document, el=d.getElementById('gateData'); if(!el) return;
  var D=JSON.parse(el.textContent), locked=true, KEY='guide_k_'+D.id;
  var form=d.getElementById('iGate'), inp=d.getElementById('iPw'), msg=d.getElementById('iGateMsg'), btn=form&&form.querySelector('button');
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
  function unlock(html,K,fresh){
    try{ localStorage.setItem(KEY,u2b(K)); }catch(e){}
    var cover=d.querySelector('.i-cover');
    cover.insertAdjacentHTML('afterend',html);
    runScripts(d.getElementById('iApp'));
    var after=d.getElementById('afterUnlock');
    if(after){ var n=d.createElement('script'); n.text=after.textContent; n.setAttribute('data-ran','1'); d.body.appendChild(n); }
    locked=false; d.body.classList.remove('is-locked');
    if(form) form.outerHTML='<a class="i-down" href="#toc">К обучению ↓</a>';
    if(window.initScrollSpy) window.initScrollSpy();
    var h=location.hash.length>1?decodeURIComponent(location.hash.slice(1)):(fresh?'toc':'');
    if(h) setTimeout(function(){ window.jumpTo(h); },60);
  }
  /* до ввода пароля навигация ничего не открывает */
  function nudge(){ if(!inp) return; window.scrollTo({top:0,behavior:'smooth'}); inp.focus({preventScroll:true}); form.classList.remove('shake'); void form.offsetWidth; form.classList.add('shake'); }
  var j0=window.jumpTo; window.jumpTo=function(id){ if(locked){ nudge(); return; } return j0(id); };
  if(!S){ if(msg) msg.textContent='Браузер не поддерживает проверку пароля. Откройте страницу в современном браузере.'; return; }
  var saved=null; try{ saved=localStorage.getItem(KEY); }catch(e){}
  if(saved){ var K0=b2u(saved); content(K0).then(function(h){ unlock(h,K0,false); },function(){ try{localStorage.removeItem(KEY);}catch(e){} }); }
  if(form) form.addEventListener('submit',function(e){
    e.preventDefault(); var v=inp.value; if(!v.trim()){ nudge(); return; }
    btn.disabled=true; btn.textContent='Проверяю…'; msg.textContent='';
    fromPass(v).then(function(K){ return content(K).then(function(h){ unlock(h,K,true); }); }).catch(function(){
      btn.disabled=false; btn.textContent='Войти →'; msg.textContent='Не подошло. Введите пароль или e-mail, с которым вы регистрировались на курс.'; inp.select(); nudge();
    });
  });
})();
