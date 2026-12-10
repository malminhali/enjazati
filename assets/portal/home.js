(() => {
  'use strict';

  const form = document.getElementById('home-search');
  const query = document.getElementById('home-q');

  function setPlaceholder() {
    query.placeholder = document.documentElement.lang === 'en'
      ? 'Iqama renewal, employee transfer, shop licence…'
      : 'تجديد إقامة، نقل كفالة، رخصة محل…';
  }

  form.addEventListener('submit', (event) => {
    event.preventDefault();
    const value = query.value.trim();
    location.assign(form.action + (value ? '#q=' + encodeURIComponent(value) : ''));
  });

  setPlaceholder();
  document.addEventListener('portal-languagechange', setPlaceholder);
})();
