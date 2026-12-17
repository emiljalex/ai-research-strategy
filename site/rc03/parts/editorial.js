const articleHref = piece => `#article/${piece.id}`;
const EDITORIAL = {
  'interview-measures': {
    sections: [
      ['Define the evidence you need', 'One study may need to uncover a wide range of needs. Another may need to reconstruct a single episode, including the exceptions and reasons behind a choice. Decide what the study must uncover before choosing how to compare moderators.'],
      ['Compare the records', 'Use the same research question and comparable recruitment conditions. Compare the specificity of examples, the follow-up probes, instances of leading language and moments when participants could not clarify an answer. Keep the complete turn history.'],
      ['Choose a moderation approach', 'Set acceptance and escalation criteria before fieldwork expands. For a study that needs detailed episodes, for example, specify when a missed opportunity to probe warrants a human-led follow-up.'],
    ],
    refs: [['wf', 'ai-interviews'], ['sk', 'R008'], ['sk', 'R010']],
    link: ['/perspectives/ai-moderated-interviews/', 'Read how two moderation studies measured discovery'],
  },
  'software-acts': {
    intro: '“Move the review to Monday” sounds like a complete instruction. In this fictional example, two meetings share the name, attendees work across time zones and the calendar will notify everyone if the meeting moves.',
    sections: [
      ['Follow the consequences', 'Before the calendar changes, ask the requester to predict which meeting will move, when it will land and who will receive a notification. Compare those expectations with the proposed action. A person can predict the date correctly and still misunderstand who will be notified.'],
      ['Consider recovery after handoff', 'After the invitation goes out, moving the calendar entry back is only one part of recovery. Attendees may already have rearranged their plans. Check which people need to be notified again and what they can still change.'],
    ],
    panelLinks: [['wf:agent-evaluation', 'Evaluate an agentic AI experience'], ['skill:R050', 'Human-Agent Delegation Research']],
    minutes: 2,
  },
  'process-provenance': {
    sections: [
      ['Follow the steps after the source', 'A citation tells you where an observation came from. A record of the analysis shows which sources were excluded, how the codebook changed, what a reviewer corrected and which later interpretations depended on those choices.'],
      ['Record consequential transformations', 'Give sources and derived records stable identifiers. For each consequential change, record the input version, operation, output, rationale, actor and review status. Keep raw records and interpretations distinct, and preserve disagreements that could affect the findings.'],
      ['Trace the effect of a correction', 'If a source is withdrawn or a code changes, identify the affected findings, scores and decisions. Recompute the dependent outputs and send them to the people who can review the implications. A dependency shows what to reconsider. Establishing a causal effect requires separate evidence.'],
    ],
    refs: [['sk', 'R059'], ['sk', 'R058'], ['sk', 'R072']],
    link: ['/perspectives/process-provenance/', 'Read the full investigation and its relationship to W3C PROV'],
  },
  'brief-changes': {
    sections: [
      ['Start with the outcome', 'Imagine a service team shortens a request form. People finish the form faster, yet they still spend time finding documents and resolving unclear eligibility. Track the total effort from discovering a requirement to satisfying it.'],
      ['Expand the unit of analysis', 'Trace the work done by applicants, support staff and back-office teams. Specify the observation window, the requests included, repeat contacts and points of failure. Record which events you observed and which explanations still need evidence.'],
      ['Reframe the brief', 'Compare changes to document guidance, policy, handoffs and the interface. Identify the owner of each dependency and choose a measure that would distinguish the effects of the options.'],
    ],
    refs: [['sk', 'R028'], ['sk', 'R030'], ['sk', 'R035']],
    link: ['/perspectives/when-evidence-changes-a-decision/', 'Read the Carer’s Allowance case'],
  },
  'thursday-decision': {
    sections: [
      ['The decision window', 'Imagine a team committing to a feature on Thursday. A finding that would have changed the team’s choice arrives on Friday. The original commitment stands, but the finding can still inform the next planning decision.'],
      ['Design the timing into research', 'Record the options, decision owner, date and minimum evidence needed. Work backward from the date. Use existing evidence where it applies and identify which uncertainties the team will have to carry into the decision.'],
      ['Preserve the ability to revisit', 'If evidence arrives after the choice, record which assumption it challenges, who can reopen the decision and when. That record gives the finding a path into the next commitment.'],
    ],
    refs: [['sk', 'R001'], ['sk', 'R064'], ['sk', 'R068']],
  },
  'decision-in-summary': {
    sections: [
      ['A summary is an interpretation', 'Consider three fictional accounts of collecting a library hold. A summary like “pickup access” groups issues with opening hours, finding the entrance and expired holds. Each points to a different service change.'],
      ['Preserve alternatives', 'Retain each account, code definition and review decision. Reclassify an ambiguous account and compare the result. If the leading pattern changes, report how sensitive the finding is to that interpretation.'],
      ['Translate carefully', 'If a single reclassification leaves two explanations equally plausible, gather evidence that can distinguish them before picking a change. The researcher makes that judgment using the accounts and the consequences of each option.'],
    ],
    refs: [['sk', 'R013'], ['sk', 'R016'], ['sk', 'R038']],
  },
  'before-budget': {
    sections: [
      ['Record the choice', 'Write down the decision, live alternatives, owner, deadline and current commitment. Name the assumption whose failure would change the choice.'],
      ['Set the evidence requirement', 'For each alternative, specify what evidence could change the decision, what is available, how far it applies and what you still need to learn. Assign an evidence owner and set a review date that gives the decision owner time to act.'],
      ['Use the sheet in the decision meeting', 'Record the reasoning, dissent, dependencies, agreed action and conditions for revisiting it. Record the outcome when it is observed.'],
    ],
    refs: [['sk', 'R001'], ['sk', 'R005'], ['sk', 'R068']],
    link: ['#rdm/example', 'Open the worked example'],
  },
  'map-handoff': {
    sections: [
      ['Describe one boundary', 'Name the upstream and downstream owners, the task and the artifact they exchange. Specify what each person or system can read, modify and approve.'],
      ['Define the handoff', 'Record the required fields, stable identifiers, version, acceptance checks and unresolved questions. Agree on who can authorize the transfer and when the recipient should return an incomplete record.'],
      ['Test a correction', 'Simulate an upstream correction. Check whether the downstream owner receives the revision, can identify outdated results and can resume from the correct version. Record where human approval is required.'],
    ],
    refs: [['sk', 'R046'], ['sk', 'R047'], ['sk', 'R059']],
  },
  'unsupported-rollout': {
    sections: [
      ['Tie the decision to the evidence', 'In two fictional rehearsals, a day-crew supervisor approved a shift swap before the deadline. Those records support a decision about the day crew under the conditions tested. A pilot involving the night crew needs evidence from its own approval process.'],
      ['Change one condition', 'Give the night crew a different approval dependency. Define the expected behavior, permitted actions, deadline and stop conditions before running the scenario.'],
      ['Use the result to route the work', 'If the packet has no night-crew record, collect one. If that record shows a late response, examine the approval step. Each finding calls for a different action before the pilot can expand.'],
    ],
    refs: [['sk', 'R043'], ['sk', 'R053'], ['sk', 'R060']],
    link: ['/lab/rollout-rehearsal/', 'Open the rollout rehearsal'],
  },
  'label-correction': {
    sections: [
      ['Set up a controlled correction', 'Choose a small synthetic dataset with two categories close in size. Keep the source records fixed and define what each category means.'],
      ['Revise one label', 'Record your reasoning before reclassifying the ambiguous account. Recalculate the counts and compare the leading categories. Those counts describe how the accounts were coded. They cannot estimate prevalence in a population.'],
      ['Inspect which decisions depend on the label', 'If a correction changes the recommended action, ask the decision owner to reconsider the choice. The linked-data exercise shows how revised judgments and evidence can travel to a downstream decision.'],
    ],
    refs: [['sk', 'R013'], ['sk', 'R059'], ['sk', 'R075']],
    link: ['#rdm/example', 'Open the worked example'],
  },
  'intervention-lab': {
    sections: [
      ['Inspect the research chain', 'In the worked example, a fictional employee service study connects research requirements, source records and assessments to a proposed decision.'],
      ['Change a judgment or evidence link', 'Select a requirement. Change its relevance or urgency rating to see the priority index update. Exclude a reviewed evidence link to see which evidence tallies change.'],
      ['Check the implications', 'Read the evidence that still challenges the proposal and the dependencies that still apply. Use the changed priority or evidence balance to decide whether the proposed action needs another review.'],
    ],
    refs: [['sk', 'R058'], ['sk', 'R059'], ['sk', 'R068']],
    link: ['#rdm/example', 'Open the worked example'],
  },
};

VIEWS.article = routeId => {
  const id = routeId || 'software-acts';
  const piece = PIECES.find(p => p.id === id);
  if (!piece) return VIEWS.perspectives();

  const entry = EDITORIAL[id];
  const refs = entry.panelLinks ? entry.panelLinks.map(([target, label]) => pa(target, label)) : entry.refs.map(refRow);
  const sectionTitles = entry.sections.map(([heading]) => `<p>${esc(heading)}</p>`).join('');
  const sections = entry.sections.map(([heading, copy]) => `<h2>${esc(heading)}</h2><p>${esc(copy)}</p>`).join('');
  return `<div class="site art-page">

    <article class="ar">
      <header class="ar-h">
        <p class="kick"><a href="#perspectives">Perspectives</a> · ${lensTag(LENSES[piece.l])} · ${esc(piece.k)}${entry.minutes ? ` · ${entry.minutes} min read` : ''}</p>
        <h1>${esc(piece.t)}</h1>
        <p class="lede">${esc(piece.d)}</p>
      </header>
      ${piece.fig ? `<div class="ar-fig" data-hover-host>${piece.fig()}</div>` : ''}
      <div class="ar-body">
        <aside class="toc"><p class="kick">In this piece</p>${sectionTitles}
          <p class="kick toc-k">Put it to work</p>${refs.join('')}
          ${entry.panelLinks ? '' : '<a href="#rdm/example">Explore linked research data</a>'}
        </aside>
        <div class="prose">
          ${entry.intro ? `<p>${esc(entry.intro)}</p>` : ''}${sections}
          ${entry.link?.[0] !== READING[id].url ? `<p><a class="tlink" href="${READING[id].url}">${esc(READING[id].t)} ${arrow}</a></p>` : ''}
          ${entry.link ? `<p><a href="${entry.link[0]}" class="tlink">${esc(entry.link[1])} ${arrow}</a></p>` : ''}
          ${entry.panelLinks ? '' : `<div class="ar-page-nav"><a class="tlink" href="#perspectives">All perspectives ${arrow}</a></div>`}
        </div>
      </div>
    </article>

  </div>`;
};

VIEWS.perspectives = () => `<div class="site">

  <section class="pg-h">
    <p class="kick">The guide</p>
    <h1>Perspectives.</h1>
    <p class="lede">Investigations, methods and worksheets on <a href="/craft/">Craft</a>, <a href="/systems/">Systems</a> and <a href="/influence/">Influence</a>.</p><p class="collection-links"><a href="/methods/">Methods</a><a href="/field-notes/">Field notes</a><a href="/methods/connected-evidence/">Onboarding exercise</a><a href="/lab/">Intervention Lab</a></p>
  </section>
  <section class="blk p-grid essay-index">${PIECES.map((p, i) => `<a class="p-c" href="${articleHref(p)}" data-hover-host>
    ${p.fig ? p.fig() : `<span class="note-cover" aria-hidden="true">${String(i + 1).padStart(2, '0')}</span>`}
    <p class="meta"><i class="sw ${LENSES[p.l].c}"></i>${LENSES[p.l].n} · ${esc(p.k)}</p>
    <h3>${esc(p.t)}</h3><p>${esc(p.d)}</p>
  </a>`).join('')}</section>

</div>`;

/* Connect the synthetic workbook’s requirements, evidence, assessments and decisions. */
const DEMO=RDM_EXAMPLE;
const DR=Object.fromEntries(Object.entries(DEMO).map(([k,v])=>[k,v.slice(1).map(row=>Object.fromEntries(v[0].map((h,i)=>[h,row[i]])))]));
const reqId='Requirement ID', evId='Evidence ID', srcId='Source ID';
const getR=(t,key,val)=>DR[t].find(r=>r[key]===val);
const demoState={id:'R01',ratings:{},excluded:new Set()};
const rating=(r)=>demoState.ratings[r]||[getR('Assessments',reqId,r)['Relevance (1–3)'],getR('Assessments',reqId,r)['Urgency (1–3)']];
function linked(r){return DR.Links.filter(l=>l[reqId]===r).map(l=>{const e=getR('Evidence',evId,l[evId]),s=getR('Sources',srcId,e[srcId]);return {l,e,s,key:r+'~'+l[evId],eligible:l.Review==='Reviewed'&&e.Review==='Reviewed'&&s.Review==='Reviewed'&&s.Access==='Synthetic public'};});}
function tally(r){const n={Supports:0,Challenges:0,Contextualizes:0};linked(r).forEach(x=>{if(x.eligible&&!demoState.excluded.has(x.key))n[x.l.Relation]++});return n;}
function demoHTML(){const r=getR('Requirements',reqId,demoState.id),id=r[reqId],a=rating(id),t=tally(id),ctx=getR('Context','Context ID',r['Context ID']),dep=getR('Context','Context ID',r.Dependency),dec=getR('Decisions','Decision ID',r['Decision ID']);
 return `<div class="demo-grid"><section class="demo-panel"><p class="kick">01 / Requirements & assessment</p><h3>Four questions, one decision context</h3><div class="demo-scroll"><table class="demo-table"><thead><tr><th>Requirement</th><th class="nr">Rel.</th><th class="nr">Urg.</th><th class="nr">Priority</th><th class="nr">+ / − / context</th></tr></thead><tbody>${DR.Requirements.map(q=>{const qid=q[reqId],v=rating(qid),n=tally(qid);return `<tr class="${qid===id?'active':''}"><td><button data-rq="${qid}" aria-pressed="${qid===id}">${qid}</button><br>${esc(q['Research question / requirement'])}</td><td class="nr">${v[0]}</td><td class="nr">${v[1]}</td><td class="nr"><b>${v[0]+v[1]}</b>/6</td><td class="nr">${n.Supports} / ${n.Challenges} / ${n.Contextualizes}</td></tr>`;}).join('')}</tbody></table></div><p class="release-note" style="margin-top:12px">Add relevance and urgency for the priority score. Each rating contributes 1–3 points. Select a requirement to inspect the connected records.</p><div class="demo-controls">${['Relevance','Urgency'].map((n,i)=>`<label>${n}<select data-rating="${i}">${[1,2,3].map(v=>`<option value="${v}" ${v===a[i]?'selected':''}>${v} · ${i===0?['Indirect','Adjacent','Direct'][v-1]:['Not near-term','Later cycle','Next cycle'][v-1]}</option>`).join('')}</select></label>`).join('')}</div><p class="release-note">The ratings express the reviewer’s judgment about decision priority. The evidence tallies are shown separately.</p></section><section class="demo-panel"><p class="kick">02 / Context & dependency</p><h3>${esc(r['Research question / requirement'])}</h3><div class="demo-record"><b>${ctx['Context ID']} · ${esc(ctx.Type)} · ${esc(ctx.Owner)}</b>${esc(ctx.Statement)}</div><div class="demo-record"><b>${dep['Context ID']} · ${esc(dep.Type)} · ${esc(dep.Status)}</b>${esc(dep.Statement)}</div><div class="demo-record"><b>Recorded assessment rationale</b>${esc(getR('Assessments',reqId,id).Rationale)}</div><div class="demo-counts">${Object.entries(t).map(([n,v])=>`<div><b>${v}</b><span>${n}</span></div>`).join('')}</div><p class="release-note">Each tally counts reviewed links. Multiple links may come from the same person or source.</p></section></div>
 <section class="demo-evidence"><p class="kick">03 / Source-linked evidence</p><h3>Inspect the records behind ${id}</h3><div class="demo-scroll"><table class="demo-table"><thead><tr><th>Include</th><th>Evidence & source</th><th>Relation</th><th>Review</th></tr></thead><tbody>${linked(id).map(({l,e,s,key,eligible})=>`<tr><td><input type="checkbox" data-exclude="${key}" aria-label="Include ${e[evId]}" ${eligible&&!demoState.excluded.has(key)?'checked':''} ${!eligible?'disabled':''}></td><td><details><summary>${e[evId]} · ${esc(e['Observation (not inference)'])}</summary><p><b>${s[srcId]} · ${esc(s.Origin)} · ${esc(s.Method)}</b><br>${esc(s.Description)}; ${esc(e.Location)}.<br>Scope: ${esc(s['Scope / denominator'])}.<br>Limit: ${esc(e.Limitation)}<br>Link rationale: ${esc(l.Rationale)}</p></details></td><td>${esc(l.Relation)}</td><td>${eligible?(demoState.excluded.has(key)?'Excluded for exploration':'Reviewed'):'Awaiting review · excluded'}</td></tr>`).join('')}</tbody></table></div><p class="release-note" style="margin-top:10px">Exclude a reviewed link to see how the tally changes. The exercise counts reviewed links only. Changes apply in this session. Download the workbook to get the starting records.</p></section>
 <section class="demo-callout"><p class="kick">04 / Decision & follow-up · ${dec['Decision ID']} · ${esc(dec.Status)}</p><h3>${esc(dec['Proposed action'])}</h3><p><b>Owner:</b> ${esc(dec['Decision owner'])}. <b>Condition:</b> ${esc(dec['Dependency / condition'])}</p><p style="margin-top:8px"><b>Outcome / follow-up:</b> ${esc(dec['Outcome / follow-up'])}</p><p style="margin-top:10px">Revisit the proposed action if the priority or evidence changes. The decision owner records any approval or outcome separately.</p></section>`;
}
function demoPage(){return `<div class="site rdm"><section class="pg-h rdm-bh">${rdmBc('Worked example')}<h1>From records to decisions.</h1><p class="lede">Trace evidence, priorities and decision dependencies in a fictional employee service project.</p><p class="rdm-syn-l"><span class="rdm-syn">Synthetic example</span> ${DR.Context.length} context records · ${DR.Requirements.length} requirements · ${DR.Sources.length} sources · ${DR.Evidence.length} observations · ${DR.Links.length} links · ${DR.Decisions.length} proposed decisions.</p></section><section class="rdm-demo"><div class="rdm-demo-top"><div><p class="kick">Linked workbook · interactive</p><h2>Read across the datasets.</h2></div><p class="lede">Each row belongs to a dataset. Stable IDs connect the question to its context, reviewed evidence, assessments and proposed decision.</p></div><div data-demo aria-live="polite">${demoHTML()}</div><div class="demo-action"><button data-demo-reset type="button">Reset example</button><a class="uw-dl" href="${RDM_FILLED_WORKBOOK}" download="Research_Data_Management_Worked_Example.xlsx">${ICON_DL} Download the worked workbook</a><a class="tlink" href="#rdm/kit">Blank starter kit ${arrow}</a></div></section>${rdmNext('example')}</div>`;}
const rdmView0=VIEWS.rdm;VIEWS.rdm=arg=>arg==='example'?demoPage():rdmView0(arg);
const rdmWire0=WIRE.rdm;WIRE.rdm=root=>{rdmWire0(root);const el=root.querySelector('[data-demo]');if(!el)return;const draw=(selector)=>{el.innerHTML=demoHTML();if(selector)el.querySelector(selector)?.focus({preventScroll:true});};el.addEventListener('click',e=>{const b=e.target.closest('[data-rq]');if(b){demoState.id=b.dataset.rq;draw(`[data-rq="${demoState.id}"]`);}});el.addEventListener('change',e=>{if(e.target.matches('[data-rating]')){const i=+e.target.dataset.rating,arr=rating(demoState.id).slice();arr[i]=+e.target.value;demoState.ratings[demoState.id]=arr;draw(`[data-rating="${i}"]`);}else if(e.target.matches('[data-exclude]')){const key=e.target.dataset.exclude;if(e.target.checked)demoState.excluded.delete(key);else demoState.excluded.add(key);draw(`[data-exclude="${key}"]`);}});root.querySelector('[data-demo-reset]').addEventListener('click',()=>{demoState.id='R01';demoState.ratings={};demoState.excluded.clear();draw();});};
RDM_PAGES.unshift(['example','Worked example']);
const rdmV1=VIEWS.rdm;VIEWS.rdm=arg=>{const html=rdmV1(arg);if(arg)return html;return html.replace('<section class="sec" aria-labelledby="rdm-qh">',`<section class="sec" aria-labelledby="worked-h"><div class="sec-h"><div><p class="kick">Worked example · synthetic</p><h2 id="worked-h">What the linked datasets let you do.</h2></div><p class="lede">Prioritize four research questions, trace their evidence, see contradictions and inspect the decision dependencies.</p></div><div class="decision-example">${[['Context','7 records','Objectives, scope, constraints and owners.'],['Requirements','4 questions','Named decisions and prerequisites.'],['Evidence','8 observations','Observations that support, challenge or contextualize a requirement.'],['Influence','4 proposals','Proposed actions, owners and follow-up.']].map(([n,b,p])=>`<div><p class="kick">${n}</p><b>${b}</b><p>${p}</p></div>`).join('')}</div><a class="tlink" style="margin-top:18px" href="#rdm/example">Explore the linked datasets ${arrow}</a></section><section class="sec" aria-labelledby="rdm-qh">`);};
/* Influence: a practical mechanism, not another abstract pillar. */
const influence0=VIEWS.influence;VIEWS.influence=()=>influence0().replace('<section class="sec" aria-labelledby="lp-ar">',`<section class="sec" aria-labelledby="influence-example"><div class="sec-h"><div><p class="kick">Decision intelligence</p><h2 id="influence-example">Research contribution, made traceable.</h2></div><p class="lede">Track what a team needs to decide, what evidence changes its understanding and what happens afterwards. Attribution requires more than a link.</p></div><div class="decision-example">${[['01 · Before research','Decision contract','Owner, alternatives, timing and what could change the choice.'],['02 · During research','Evidence coverage','Reviewed findings, contradictions, unresolved gaps and dependencies.'],['03 · At the decision','Contribution record','Options considered, evidence used, rationale and other influences.'],['04 · After action','Outcome review','What was implemented, measured results, limitations and revisit triggers.']].map(([k,h,p])=>`<div><p class="kick">${k}</p><b>${h}</b><p>${p}</p></div>`).join('')}</div><a class="tlink" style="margin-top:18px" href="#rdm/example">Trace a fictional decision through the workbook ${arrow}</a></section><section class="sec" aria-labelledby="lp-ar">`);
const index0=buildIndex;buildIndex=()=>[...index0(),{type:'Page',label:'Linked research data: worked example',sub:'Systems · interactive synthetic workbook',go:'#rdm/example',hay:'ratings scoring tallies dependencies research decisions evidence records workbook'}];
