function openIndex() {
  indexOpener=document.activeElement;
  const el = $('#index');
  const col = (href, k, F, line, ids) => `<div class="ix-c c-${F.c}">
      <a class="ix-a" href="${href}">${glyph(k, true)}<span><b>${esc(F.n)}</b><em>${esc(line)}</em></span></a>
      ${ids.map(id => `<div class="ix-t"><a href="${topicHref(id)}">${q(TOPICS[id].q)}</a><ul>${TOPICS[id].sub.map(s => `<li><a href="${topicHref(id)}">${q(s)}</a></li>`).join('')}</ul></div>`).join('')}
    </div>`;
  $('.ix-b', el).innerHTML = `
    <p class="eyebrow">All questions</p>
    <h2>Everything this guide works through</h2>
    <div class="ix-lib"><span>The library</span>${libraryLink('76 skills','xl')}${repoButton()}${xa('/tools/', '245 tools')}${xa('/perspectives/', 'Perspectives')}${xa('/rdm/', 'Research data management')}${xa('/about/', 'About')}</div>
    <div class="ix-cols">${col('/ready/', 'ready', READY, 'What makes evidence reliable and reusable?', ['readiness'])}${FORCE_ORDER.map(k => col('/' + k + '/', k, FORCES[k], FORCES[k].gain, FORCES[k].topics)).join('')}</div>`;
  el.hidden = false; requestAnimationFrame(() => requestAnimationFrame(() => {if(!el.hidden) el.classList.add('open')}));
  document.documentElement.classList.add('locked');
  $('.ix', el).scrollTop=0;
  $('.ix', el).focus({ preventScroll: true });
}
function closeIndex() {
  const el = $('#index'); if (el.hidden) return;
  el.classList.remove('open'); el.hidden = true;
  if(indexOpener && indexOpener.isConnected) indexOpener.focus({preventScroll:true});
  if (!$('#drawer').classList.contains('open')) document.documentElement.classList.remove('locked');
}

/* ============================================================
   FOOTER
   ============================================================ */
function footer() {
  return `<div class="ft-in">
    <div class="ft-b"><a class="brand" href="/"><span class="logo" aria-hidden="true"><i class="ly">AI</i><i class="lb">RE</i><i class="lr">STRA</i></span><span class="brand-t">AI Research<br>Strategy</span></a>
    <p>An independent field guide to research in the age of AI, by Emil Alex. Updated Q4 2026.</p>${repoButton()}</div>
    ${FORCE_ORDER.map(k => `<div class="ft-c"><a class="ft-h c-${FORCES[k].c}" href="/${k}/"><span class="dot"></span>${esc(FORCES[k].n)}</a>${FORCES[k].topics.map(id => `<a href="${topicHref(id)}">${esc(TOPICS[id].q)}</a>`).join('')}</div>`).join('')}
    <div class="ft-c"><a class="ft-h" href="/ready/"><span class="dot dot-k"></span>Data ready</a><a href="/ready/">${esc(TOPICS.readiness.q)}</a><span class="ft-h ft-h2">Library</span>${libraryLink('Skills library','xl')}${xa('/tools/', 'Tools atlas')}${xa('/perspectives/', 'Perspectives')}${xa('/rdm/', 'Research data management')}${xa('/about/', 'About')}${xa('/sources/', 'Sources and scope')}</div>
  </div>`;
}
