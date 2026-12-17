/* Project the reviewed catalogue into the guide's card and reader models. */
const BRANDS = BRAND;
const DOMAINS = ATLAS_DOMAINS;
const RELEASE = {
  release: LIB.releaseUrl, version: LIB.version,
  evaluation: LIB.evaluationUrl, install: LIB.installationUrl,
};
const PACKAGE = Object.fromEntries(Object.entries(LIB.skills).map(([id, item]) => [id, {
  file: item.download.filename, version: item.v, method: item.method,
  example: item.example, deps: item.deps,
  instructionsRead: item.platforms.codex.explicit_instruction_read_in_expansion_trial,
}]));
const SK = ATLAS_SKILLS.map(([id, n, dom, , d, ins, outs, , rel]) => ({
  id, n, dom, d, ins, outs, rel, when: LIB.when[id], about: LIB.details[id].description,
  spec: LIB.details[id].specification, dl: LIB.skills[id]?.download.url,
  src: LIB.skills[id]?.source ?? LIB.details[id].source,
}));
const EXAMPLES = Object.fromEntries(ATLAS_SKILLS.map(row => [row[0], row[7]]));
const SPECIFICATIONS = Object.fromEntries(SK.map(({id}) => [id, LIB.details[id].text]));
const SPEC_URLS = Object.fromEntries(SK.map(({id}) => [id, LIB.details[id].source]));

const TOOLS = Object.fromEntries(FEATURED_TOOLS.map(id => {
  const product = TT.pById[id];
  const [w, ar, wd, ic, idk] = TLOGO[product.i];
  return [id, {...product, w, ar, wd, ic, idk}];
}));
const compareUrl = id => `/tools/compare/?a=${id}&amp;b=${id === 'condens' ? 'maze' : 'condens'}`;
const WF = WORKFLOWS.map(({id, t, d, s}) => ({
  id, t, d, s: s.map(([t, taskId, check, input, output, hand]) => ({
    t, taskId, task: TT.tById[taskId].n, check, input, output, hand,
  })),
}));
const taskLink = step => pa('task:' + step.taskId, esc(step.task), 'task-link');
const workflowTiles = id => WF_SKILLS[id].map(relatedTile).join('');
function workflowLinks(id) {
  const matches = WF.filter(w => WF_SKILLS[w.id].includes(id));
  return matches.length ? `<h3>Used in</h3>${matches.map(w => workItem(w)).join('')}` : '';
}
