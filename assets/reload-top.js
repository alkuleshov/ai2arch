/* При перезагрузке страница открывается сверху. Кнопка «Назад» по-прежнему возвращает на прежнее место.
   Код программы конструктора в адресе (#c=…, #p=…) сохраняется. */
(function () {
  var n = performance.getEntriesByType && performance.getEntriesByType('navigation')[0];
  if (!n || n.type !== 'reload' || !('scrollRestoration' in history)) return;
  history.scrollRestoration = 'manual';
  if (location.hash && !/^#[cp]=/.test(location.hash)) history.replaceState(history.state, '', location.pathname + location.search);
  var moved = false;
  ['wheel', 'touchstart', 'keydown', 'pointerdown'].forEach(function (e) { addEventListener(e, function () { moved = true; }, { once: true, passive: true }); });
  var top = function () { if (!moved) window.scrollTo({ top: 0, left: 0, behavior: 'instant' }); };
  document.addEventListener('DOMContentLoaded', top);
  addEventListener('load', function () { top(); setTimeout(top, 60); });
  addEventListener('pagehide', function () { history.scrollRestoration = 'auto'; });
})();
