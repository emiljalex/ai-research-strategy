(() => {
  const form = document.getElementById('catalog-filters');
  if (!form) return;
  const rows = [...document.querySelectorAll('#product-list > li')];
  const controls = [...form.querySelectorAll('select,input')];
  const extended = document.getElementById('more-filters');
  const clear = document.getElementById('clear-filters');
  const count = document.getElementById('result-count');
  const zero = document.getElementById('no-tools');
  function sync(write) {
    const params = new URLSearchParams();
    for (const input of controls) if (input.value.trim()) params.set(input.name, input.value.trim());
    const words = (params.get('q') || '').toLowerCase().split(/\s+/).filter(Boolean);
    const filters = [...params].filter(([k]) => k !== 'q');
    let matches = 0;
    for (const row of rows) {
      const visible = words.every(w => row.dataset.search.toLowerCase().includes(w)) &&
        filters.every(([key, value]) => row.dataset[key].split(' ').includes(value));
      row.hidden = !visible;
      if (visible) matches++;
    }
    count.textContent = matches + (matches === 1 ? ' product' : ' products') + (params.size ? ' of ' + rows.length : '');
    zero.hidden = matches > 0;
    clear.hidden = !params.size;
    if (write) {
      const url = new URL(location.href);
      url.search = params.toString();
      history.replaceState(null, '', url);
    }
  }
  function restore() {
    const params = new URLSearchParams(location.search);
    for (const input of controls) input.value = params.get(input.name) || '';
    extended.open = [...extended.querySelectorAll('select')].some(el => el.value);
    sync(false);
  }
  form.hidden = false;
  form.addEventListener('submit', e => { e.preventDefault(); sync(true); });
  form.addEventListener('input', () => sync(true));
  form.addEventListener('change', () => sync(true));
  clear.addEventListener('click', () => { form.reset(); sync(true); form.elements.q.focus(); });
  window.addEventListener('popstate', restore);
  restore();
})();
