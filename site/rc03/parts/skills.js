/* ==========================================================================
   Use a skill: download it for Claude, ChatGPT or Codex, or view it on GitHub.
   Data: LIB, written by sync-library.mjs from the AI Research Skills library.
   The download is the real single-skill package, embedded byte for byte; the
   same package serves every host. GH (ars.js) is the library's public home.

   Public copy only. Visitors see what the package is, where it goes, and,
   in plain words, whether each host is confirmed. How the library is built
   and checked stays in the Study view and the README.
   Host wording follows the library's records, never beyond them:
     Codex recognised the package (discovery record) -> "Recognised"
     anything else (local links only, or untested)   -> "Not yet confirmed"
   Skills without a package are "In development": their specification is
   written and on GitHub, and the panel points to related skills ready now.
   BRAND is injected by build-ars.mjs.
   ========================================================================== */
const PKG = id => LIB.skills[id];
const N_BUILT = Object.keys(LIB.skills).length;
const ICON_DL = '<svg viewBox="0 0 20 20" width="17" height="17" aria-hidden="true"><path d="M10 3v9m0 0-3.5-3.5M10 12l3.5-3.5M4 15.5h12" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>';
const ICON_GH = '<svg viewBox="0 0 16 16" width="18" height="18" aria-hidden="true"><path fill="currentColor" d="M8 0C3.58 0 0 3.58 0 8c0 3.54 2.29 6.53 5.47 7.59.4.07.55-.17.55-.38 0-.19-.01-.82-.01-1.49-2.01.37-2.53-.49-2.69-.94-.09-.23-.48-.94-.82-1.13-.28-.15-.68-.52-.01-.53.63-.01 1.08.58 1.23.82.72 1.21 1.87.87 2.33.66.07-.52.28-.87.51-1.07-1.78-.2-3.64-.89-3.64-3.95 0-.87.31-1.59.82-2.15-.08-.2-.36-1.02.08-2.12 0 0 .67-.21 2.2.82.64-.18 1.32-.27 2-.27.68 0 1.36.09 2 .27 1.53-1.04 2.2-.82 2.2-.82.44 1.1.16 1.92.08 2.12.51.56.82 1.27.82 2.15 0 3.07-1.87 3.75-3.65 3.95.29.25.54.73.54 1.48 0 1.07-.01 1.93-.01 2.2 0 .21.15.46.55.38A8.013 8.013 0 0016 8c0-4.42-3.58-8-8-8z"/></svg>';
const ghSkill = id => PKG(id) ? `${GH}/skills/${PKG(id).name}` : `${REPO}/blob/${SKILL_RELEASE}/research-skills/specifications/individual/${id}.md`;
/* the three host marks, for tiles and featured cards */
const brandRow = (size = 16) => `<span class="br-row">${['claude', 'chatgpt', 'codex'].map(k => `<img src="${BRAND[k]}" alt="" width="${size}" height="${size}">`).join('')}</span>`;

const HOSTS = [
  { n: 'Claude', icon: 'claude', how: [['Claude Code', 'Add the folder to <code>.claude/skills/</code> in your project.'], ['Claude apps', 'Use the host’s skill installation interface, where available; verify activation.']], ok: p => p.ok.claude_code && p.ok.claude },
  { n: 'ChatGPT', icon: 'chatgpt', how: [['', 'Install only where the workspace supports this format; verify activation and output before relying on it.']], ok: p => p.ok.chatgpt },
  { n: 'Codex', icon: 'codex', how: [['', 'Add the folder to <code>.agents/skills/</code> in your project.']], ok: p => p.ok.codex },
];

function useWith(id) {
  const p = PKG(id), gh = ghSkill(id);
  if (!p) {
    const ready = skill(id)[8].filter(r => PKG(r)).map(skill).filter(Boolean);
    return `<section class="uw-s" aria-label="Use it">
      <h3 class="dr-h3">Use it</h3>
      <div class="uw-dev">
        <p class="uw-dev-h"><i></i>In development</p>
        <p>Read the published specification while the skill is in development.</p>
        <div class="uw-dev-a"><a class="uw-gh" href="${gh}" target="_blank" rel="noopener">${ICON_GH} Specification on GitHub</a></div>
      </div>
      ${ready.length ? `<p class="uw-ready">Related downloadable prototypes</p><div class="chips">${ready.map(skChip).join('')}</div>` : ''}
    </section>`;
  }
  const tile = h => {
    const ok = h.ok(p);
    return `<article class="uw-c">
      <header><img src="${BRAND[h.icon]}" alt="" width="30" height="30"><b>${h.n}</b><span class="uw-r ${ok ? 'ok' : 'no'}">${ok ? 'Recognition recorded' : 'Not confirmed'}</span></header>
      ${h.how.map(([t, x]) => `<p class="uw-l">${t ? `<b>${t}.</b> ` : ''}${x}</p>`).join('')}
      <a class="uw-dl" href="${p.data}" download="${p.zip}">${ICON_DL} Download prototype ZIP</a>
    </article>`;
  };
  return `<section class="uw-s" aria-label="Use it">
    <h3 class="dr-h3">Use it</h3>
    <p class="uw-z"><b>${p.name}</b> · version ${p.v} · ${p.kb} KB. The skill's instructions, method notes and an example; one portable package intended for different hosts. Recognition is not proof of methodological quality or end-to-end execution.</p>
    <div class="uw">${HOSTS.map(tile).join('')}
      <article class="uw-c gh">
        <header><span class="uw-ghi">${ICON_GH}</span><b>GitHub</b></header>
        <p class="uw-l">Published source files, method notes and example. Browse the release for the complete library and shared companions.</p>
        <a class="uw-dl" href="${gh}" target="_blank" rel="noopener">${ICON_GH} GitHub source</a>
        <a class="tlink" href="${GH_DOWNLOAD}/${p.zip}" target="_blank" rel="noopener">Published ZIP ${arrow}</a>
      </article>
    </div>
  </section>`;
}
