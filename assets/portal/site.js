(() => {
  'use strict';
  if (location.protocol === 'http:' && ['enjazati.sa','www.enjazati.sa'].includes(location.hostname)) {
    location.replace('https://enjazati.sa' + location.pathname + location.search + location.hash);
    return;
  }
  const menu = document.getElementById('menu');
  const nav = document.getElementById('nav');
  const language = document.getElementById('lang');
  function toggle(open) {
    nav.classList.toggle('open', open);
    menu.setAttribute('aria-expanded', String(open));
  }
  document.documentElement.classList.add('js');
  menu?.addEventListener('click', () => toggle(menu.getAttribute('aria-expanded') !== 'true'));
  document.addEventListener('keydown', event => {
    if (event.key === 'Escape' && nav.classList.contains('open')) { toggle(false); menu.focus(); }
  });
  document.addEventListener('pointerdown', event => { if (!event.target.closest('header')) toggle(false); });
  nav?.addEventListener('click', event => { if (event.target.closest('a')) toggle(false); });
  matchMedia('(min-width: 1081px)').addEventListener('change', () => toggle(false));
  language?.addEventListener('click', () => { language.href = language.pathname + location.search + location.hash; });
})();
