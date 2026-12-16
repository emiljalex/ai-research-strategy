(() => {
  const form = document.getElementById('comparison');
  if (!form) return;
  const result = document.getElementById('comparison-result');
  const status = document.getElementById('comparison-status');
  const root = new URL(form.dataset.data || '/data/comparisons/', location.href);
  const cache = new Map();
  let version = 0;

  function el(tag, text) {
    const node = document.createElement(tag);
    if (text != null) node.textContent = text;
    return node;
  }
  async function jsonFile(name) {
    const response = await fetch(new URL(name + '.json', root));
    if (!response.ok) throw new Error('Table unavailable');
    return response.json();
  }
  function valueText(value) {
    if (!value || value === 'unknown') return 'Unknown';
    if (value === 'false') return 'No';
    if (value === 'true') return 'Yes';
    return value.replaceAll('editorial_assessment', 'Atlas assessment').replaceAll('_', ' ');
  }
  function productLink(select) {
    const link = el('a', select.selectedOptions[0].textContent);
    link.href = new URL('../' + select.value + '/', location.href).href;
    return link;
  }
  function renderTable(schema, byProduct) {
    const table = el('table'); table.className = 'matrix';
    const caption = el('caption', schema.title);
    table.append(caption);
    const head = table.createTHead().insertRow();
    for (const val of ['Dimension', form.elements.a, form.elements.b]) {
      const cell = el('th'); cell.scope = 'col';
      if (typeof val === 'string') cell.textContent = val;
      else cell.append(productLink(val));
      head.append(cell);
    }
    const body = table.createTBody();
    const columns = schema.columns.map((key, index) => ({key, index, title:schema.labels[index]}))
      .filter(({key}) => !['tool_id','name'].includes(key));
    const records = [form.elements.a.value, form.elements.b.value].map(id => byProduct[id] || []);
    const multi = records.some(group => group.length > 1);
    if (multi) {
      const row=body.insertRow(), title=el('th', 'Details');
      title.scope='row'; row.append(title);
      for (const group of records) {
        const cell=row.insertCell();
        if (!group.length) cell.textContent='No documented information';
        for (const values of group) {
          const dl=el('dl');
          for (const col of columns) {
            if (values[col.index]) dl.append(el('dt',col.title),el('dd',valueText(values[col.index])));
          }
          cell.append(dl);
        }
      }
    } else {
      for (const col of columns) {
        const row=body.insertRow();
        const th=el('th',col.title); th.scope='row'; row.append(th);
        for (const group of records) {
          const value=group[0]?.[col.index];
          const cell=row.insertCell();
          cell.textContent=group.length ? valueText(value) : 'No documented information';
          if (!value || value==='unknown') cell.classList.add('unknown');
        }
      }
    }
    const download = el('a','Download this comparison table (CSV)');
    download.href = new URL(form.elements.view.value + '.csv',root).href;
    const scroller = el('div'); scroller.className='matrix-scroll'; scroller.append(table);
    result.replaceChildren(el('p',schema.note),scroller,download);
  }
  async function update(write) {
    const sequence = ++version;
    if (write) {
      const url=new URL(location.href);
      url.search=new URLSearchParams(new FormData(form)).toString();
      history.replaceState(null,'',url);
    }
    const key=form.elements.view.value;
    if (form.elements.a.value === form.elements.b.value) {
      result.replaceChildren(); status.textContent='Choose two different products to compare.'; return;
    }
    status.textContent='Loading comparison…';
    try {
      const schema=await definitions;
      if (!cache.has(key)) cache.set(key, jsonFile(key).catch(error=>{cache.delete(key);throw error;}));
      const data=await cache.get(key);
      if (sequence !== version) return;
      renderTable(schema[key],data); status.textContent='';
    } catch {
      if (sequence !== version) return;
      result.replaceChildren(); status.textContent='This view could not load. Open its CSV in the download section below.';
    }
  }
  function restore() {
    const params=new URLSearchParams(location.search);
    const legacyName = {a:'left', b:'right'};
    form.reset();
    for (const control of form.querySelectorAll('select')) {
      const alias=legacyName[control.name];
      const requested=params.get(control.name) ?? (alias ? params.get(alias) : null);
      if ([...control.options].some(option=>option.value===requested)) control.value=requested;
    }
    update(false);
  }
  const definitions=jsonFile('index');
  form.hidden=false;
  form.addEventListener('change',()=>update(true));
  form.addEventListener('submit',event=>{event.preventDefault();update(true);});
  window.addEventListener('popstate',restore);
  restore();
})();
