/* Всплывающие окна: образец удостоверения и запись на курс. Без JavaScript форма остаётся на странице, образец открывается картинкой. */
(function () {
  if (!window.HTMLDialogElement) return;
  function make(cls, label) {
    var d = document.createElement('dialog'), x = document.createElement('button');
    d.className = cls; d.setAttribute('aria-label', label);
    x.type = 'button'; x.className = 'dlg-x'; x.textContent = '×'; x.setAttribute('aria-label', 'Закрыть');
    x.addEventListener('click', function () { d.close(); });
    d.addEventListener('click', function (e) { if (e.target === d) d.close(); });
    d.addEventListener('close', function () { document.documentElement.style.overflow = ''; });
    d.appendChild(x); document.body.appendChild(d); return d;
  }
  function open(d) { d.showModal(); d.scrollTop = 0; document.documentElement.style.overflow = 'hidden'; }

  document.querySelectorAll('.zoom').forEach(function (a) {
    var d;
    a.addEventListener('click', function (e) {
      e.preventDefault();
      if (!d) { d = make('zoom-d', 'Образец удостоверения'); var i = new Image(); i.src = a.href; i.alt = a.querySelector('img').alt; d.appendChild(i); }
      open(d);
    });
  });

  var box = document.querySelector('div.enroll#enroll');
  if (box) {
    var e = make('enroll-d', 'Запись на курс'); e.appendChild(box);
    document.addEventListener('click', function (ev) {
      var a = ev.target.closest('a[href="#enroll"]'); if (!a) return;
      ev.preventDefault(); if (!e.open) open(e);
    });
    var h = function () { if (location.hash === '#enroll' && !e.open) open(e); };
    addEventListener('hashchange', h); h();
  }
})();
