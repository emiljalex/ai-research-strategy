/* Skill availability, installation guidance and release links. */
const N_BUILT = Object.keys(LIB.skills).length;
const ICON_DL = '<svg viewBox="0 0 20 20" width="17" height="17" aria-hidden="true"><path d="M10 3v9m0 0-3.5-3.5M10 12l3.5-3.5M4 15.5h12" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>';
const ICON_GH = '<svg viewBox="0 0 16 16" width="18" height="18" aria-hidden="true"><path fill="currentColor" d="M8 0C3.58 0 0 3.58 0 8c0 3.54 2.29 6.53 5.47 7.59.4.07.55-.17.55-.38 0-.19-.01-.82-.01-1.49-2.01.37-2.53-.49-2.69-.94-.09-.23-.48-.94-.82-1.13-.28-.15-.68-.52-.01-.53.63-.01 1.08.58 1.23.82.72 1.21 1.87.87 2.33.66.07-.52.28-.87.51-1.07-1.78-.2-3.64-.89-3.64-3.95 0-.87.31-1.59.82-2.15-.08-.2-.36-1.02.08-2.12 0 0 .67-.21 2.2.82.64-.18 1.32-.27 2-.27.68 0 1.36.09 2 .27 1.53-1.04 2.2-.82 2.2-.82.44 1.1.16 1.92.08 2.12.51.56.82 1.27.82 2.15 0 3.07-1.87 3.75-3.65 3.95.29.25.54.73.54 1.48 0 1.07-.01 1.93-.01 2.2 0 .21.15.46.55.38A8.013 8.013 0 0016 8c0-4.42-3.58-8-8-8z"/></svg>';

const brandRow = (size = 16) => `<span class="br-row">${['claude', 'chatgpt', 'codex'].map(k => `<img src="${BRAND[k]}" alt="" width="${size}" height="${size}">`).join('')}</span>`;

const HOSTS = [
  {
    n: 'Claude', icon: 'claude',
    how: p => [
      ['Claude Code', `Add the folder to <code>.claude/skills/</code> in your project.${p.platforms.claude_code.host_installation === 'local_links_verified' ? ' Local project links were verified.' : ''}`],
      ['Claude apps', 'Use the workspace’s skill installation interface where available.'],
    ],
  },
  {
    n: 'ChatGPT', icon: 'chatgpt',
    how: () => [['', 'Install where your workspace supports this format.']],
  },
  {
    n: 'Codex', icon: 'codex',
    how: () => [['', 'Add the folder to <code>.agents/skills/</code> in your project.']],
  },
];

function useWith(id) {
  const p = PACKAGED(id), { specification } = LIB.details[id];
  if (!p) {
    const related = skill(id)[8].filter(PACKAGED).map(skill);
    return `<section class="uw-s" aria-label="Specification">
      <h3 class="dr-h3">Specification</h3>
      <div class="uw-dev">
        <p>Read the procedure, output requirements and quality checks.</p>
        <div class="uw-dev-a"><a class="uw-gh" href="${specification}" download>${ICON_DL} Download specification</a></div>
      </div>
      ${related.length ? `<p class="uw-ready">Related downloadable prototypes</p><div class="chips">${related.map(skChip).join('')}</div>` : ''}
    </section>`;
  }
  const tile = h => {
    const recognized = h.icon === 'codex' && p.platforms.codex.discovery === 'observed';
    return `<article class="uw-c">
      <header><img src="${BRAND[h.icon]}" alt="" width="30" height="30"><b>${h.n}</b><span class="uw-r ${recognized ? 'ok' : 'no'}">${recognized ? 'Skill recognized' : 'Execution unverified'}</span></header>
      ${h.how(p).map(([t, x]) => `<p class="uw-l">${t ? `<b>${t}.</b> ` : ''}${x}</p>`).join('')}
      ${recognized ? '<p class="uw-l">Codex found the skill in the full collection. Execution is unverified.</p>' : ''}
      <a class="uw-dl" href="${p.download.url}">${ICON_DL} Download prototype ZIP</a>
    </article>`;
  };
  return `<section class="uw-s" aria-label="Downloadable prototype">
    <h3 class="dr-h3">Downloadable prototype</h3>
    <p class="uw-z"><b>Version ${p.v}.</b> The ZIP contains instructions, method notes and an example. Get the full collection for shared command-line helpers. Check that the skill runs in your environment before relying on its output.</p>
    <div class="uw">${HOSTS.map(tile).join('')}
      <article class="uw-c gh">
        <header><span class="uw-ghi">${ICON_GH}</span><b>Resources</b></header>
        <a class="uw-dl" href="${p.source}" target="_blank" rel="noopener">${ICON_GH} GitHub source</a>
        <a class="tlink" href="${LIB.releaseUrl}">Full collection ${arrow}</a>
        <a class="tlink" href="${specification}" download>Download specification ${arrow}</a>
        <a class="tlink" href="${p.example}">Example input ${arrow}</a>
        <a class="tlink" href="${LIB.evaluationUrl}">Evaluation and limitations ${arrow}</a>
      </article>
    </div>
  </section>`;
}
