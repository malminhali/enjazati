(() => {
  const form = document.getElementById('home-search');
  form?.addEventListener('submit', event => {
    const query = document.getElementById('home-q').value.trim();
    if (!query) return;
    event.preventDefault();
    // Fragment queries stay out of hosting access logs.
    location.assign(form.action + '#q=' + encodeURIComponent(query));
  });
})();
