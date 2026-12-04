const records = document.querySelector('#evidence-records');
const answer = document.querySelector('#evidence-answer');
function interpret() {
  const ids = new Set(Array.from(records.querySelectorAll('input:checked'), el => el.value));
  const statements = [];
  if (!ids.size) statements.push('No records are selected. Neither the dashboard brief nor a verification bottleneck can be assessed from this selection.');
  if (ids.has('interview')) statements.push('Interview 04 supports a need for clearer status information. The interview alone cannot locate the delay.');
  if (ids.has('case')) statements.push('Case 17 records a rejected document. It identifies a concrete failure to investigate.');
  if (ids.has('sample')) statements.push('Extract 03 places 11 of 27 delayed cases at verification. This is a count within delayed cases only.');
  if (ids.has('policy')) statements.push('Rule 02 establishes a secondary check for contractors in Region B.');
  if (ids.has('case') && ids.has('policy')) statements.push('The support case and policy share a region and stage. Check the case’s contractor status and event history before attributing its rejection to the rule.');
  if (ids.has('interview') && ids.has('sample')) statements.push('Two questions remain open: would clearer status improve comprehension, and what change would shorten the wait? Each needs its own test.');
  if (ids.size && !ids.has('sample')) statements.push('Without the operations extract, the frequency of verification holds in the delayed sample is unknown.');
  answer.replaceChildren(...statements.map(text => { const p = document.createElement('p'); p.textContent = text; return p; }));
}
if (records && answer) { records.addEventListener('change', interpret); interpret(); }
