"""Field guide and worked examples shared by the public edition."""
from html import escape
import json

FRONTS = [
    ('Practice', 'How we investigate', 'What will a moderator miss when an interview takes an unexpected turn?', '/perspectives/ai-moderated-interviews/', 'Compare two interview studies'),
    ('Products', 'What we investigate', 'When an assistant changes a calendar, the experience includes everyone who receives the invitation.', '/perspectives/delegated-actions/', 'Follow a delegated action'),
    ('Organizations', 'What evidence changes', 'A team shortened an application. Applicants still spent as long completing it. What could the team change next?', '/perspectives/when-evidence-changes-a-decision/', 'Read the service case'),
]
CONNECTED = '/methods/connected-evidence/'


def opening(entries, review, brand_strip):
    branches=''.join(f'<li><div class="front-name"><i aria-hidden="true"></i>{area}</div><div><h3><a href="{url}">{title}</a></h3><p>{summary}</p><a class="more" href="{url}">{link}</a></div></li>' for area,title,summary,url,link in FRONTS)
    review_links=''
    if review:
        links=''.join(f'<li><a href="{a.url}">{escape(a.title)}</a></li>' for a in entries if a.status=='draft')
        if links:
            review_links='<section class="wrap references"><h2>Drafts for review</h2><ul>'+links+'</ul></section>'
    return f'''<div class="field-home"><section class="wrap home-hero"><div><p class="kicker">A field guide to UX and product research</p>
    <h1>Research is changing<br>on <em>three fronts.</em></h1>
    <p class="deck">AI is changing how we study people, what happens when products act on their behalf, and how evidence shapes the decisions organizations make.</p>
    <div class="home-actions"><a class="button" href="#agenda">Explore the three fronts</a><a class="more" href="/tools/">Browse research tools</a></div></div>
    <figure class="fronts-map"><picture><source media="(max-width: 650px)" srcset="/assets/figures/three-fronts-mobile.svg"><img src="/assets/figures/three-fronts.svg" width="575" height="545" alt="Methods, products and organizations converge on UX research from three directions. Each raises a different question."></picture></figure></section>
    <section class="wrap front-section" id="agenda"><header><p class="kicker">The investigations</p><h2>Three ways into<br> the work.</h2></header><ol class="front-list">{branches}</ol></section>
    <section class="example-band"><div class="wrap example-layout"><div><p class="kicker">Worked example · Synthetic evidence</p><h2>What is holding up onboarding?</h2>
    <p>An interview points to a confusing status message. A support case, an operations sample, and a regional policy suggest another place to look.</p>
    <a class="light-link" href="{CONNECTED}">Work through the evidence</a></div>
    <figure class="evidence-plate"><div class="evidence-cells" role="img" aria-label="11 of 27 delayed cases in this fictional sample stopped at document verification">{'<i class="hot"></i>'*11}{'<i></i>'*16}</div>
    <figcaption><strong>11 <span>of</span> 27</strong>delayed cases stopped at verification in the fictional sample.</figcaption></figure></div></section>
    <section class="wrap home-tools"><p class="kicker">Tools Intelligence Hub</p><div class="tools-intro"><h2>Research tools atlas.</h2><p>Follow a task across 245 products, compare documented capabilities, and inspect the sources behind a claim.</p></div>
    <div class="sample-strip">{brand_strip}</div><a class="more" href="/tools/">Explore the catalogue</a></section>{review_links}</div>'''


def about():
    return '''<div class="wrap text-page"><header class="atlas-head"><p class="kicker">About the project</p><h1>AI Research Strategy<span>.</span></h1>
    <p class="deck">An independent field guide to how AI changes what research can do and how organizations use it.</p></header>
    <div class="essay-body"><h2>What changes for an organization?</h2><p>Suppose a business is considering a new market. A research team can test competing explanations for demand in parallel and connect customer behavior with market and operating data. That evidence may change where the business invests.</p>
    <p>How much weight should that evidence carry? Start with the research records. They should show whom the evidence represents, when it was gathered and how far the conclusions travel.</p>
    <h2>Who makes it</h2><p>Emil Alex is a researcher with a background in industrial design, design strategy and enterprise product research. The examples here use public accounts or explicitly fictional material.</p>
    <h2>How to use it</h2><p>Try a method on a question from your own work. Open the cited sources and check whether their setting resembles yours. A product capability in the atlas is an invitation to examine the documentation and test the fit.</p>
    <p><a href="/methods/connected-evidence/">Explore a worked example</a> · <a href="/sources/">Read the source notes</a></p></div></div>'''


def source_notes():
    return '''<div class="wrap text-page"><header class="atlas-head"><p class="kicker">Sources and scope</p><h1>How to read the evidence<span>.</span></h1>
    <p class="deck">Each investigation identifies what was observed, what the author inferred, and what a reader can try.</p></header><div class="essay-body">
    <h2>Research in practice</h2><p>The guide examines how the pace and scope of research affect the decisions organizations make. Each example has its own limits. The interview investigation draws on a <a href="https://arxiv.org/abs/2609.29143">preregistered market-research preprint</a> and a <a href="https://measuringu.com/do-ai-and-human-moderators-uncover-the-same-facts/">small randomized moderator comparison</a>. Their sampling, cost constraints, and outcomes differ.</p>
    <p>The delegated-action example uses <a href="https://pair.withgoogle.com/guidebook-v2/chapter/feedback-controls/">Google PAIR’s guidance on feedback and control</a>. The account of the Carer’s Allowance application comes from <a href="https://userresearch.blog.gov.uk/2014/09/17/6-case-studies-using-research-and-data-to-improve-a-live-service/">Government Digital Service, case 3</a>.</p>
    <h2>Experiments and diagrams</h2><p>The connected-evidence exercise, scheduling scenario and two Lab experiments use fictional records. The diagrams show relationships and the browser exercises apply defined decision rules. Evaluating impact requires observations from real use.</p>
    <p>Process provenance has established foundations in <a href="https://www.w3.org/TR/prov-overview/">W3C PROV</a>. Retaining methodological choices across research systems is a design proposal explored here. Nielsen Norman Group’s <a href="https://www.nngroup.com/articles/raw-data-vs-synthesized-data/">two-task experiment</a> concerns research inputs for design generation. Use that experiment to understand those design tasks. The workbook illustrates a different method for retaining evidence and decisions.</p>
    <h2 id="tools">Tools catalogue</h2><p>The 25 November 2026 snapshot covers 245 products, 91 research tasks in 12 activity groups, and 30 comparative views. The source index contains 1,082 records with public URLs.</p>
    <p>Most capability claims are vendor-reported. Profiles distinguish a page read directly from an indexed extract. A task marked full or partial refers to its documented scope. Unknown means the catalogue lacks a usable answer. The snapshot draws on documentation. Evaluate effectiveness with your own tasks and materials.</p>
    <p>Some offerings were acquired, renamed or discontinued before the snapshot. Pricing and access conditions can change. Check the date and source before using a comparison for procurement.</p>
    <h2>Artwork and identity</h2><p>The atlas displays marks for 223 products and uses text names for the other 22. Profiles identify where a mark represents a product, product family, parent, predecessor or successor and record its source and retrieval date. Brand rights remain with their owners.</p>
    <h2>Inspect the work</h2><p><a href="https://github.com/emiljalex/ai-research-strategy">Website source</a> · <a href="https://github.com/emiljalex/ai-research-strategy/tree/main/content/atlas">Catalogue source records</a> · <a href="/tools/compare/">Comparison tables</a></p>
    </div></div>'''


def workbook(root):
    data=json.loads((root/'content'/'examples'/'onboarding.json').read_text())
    rows=[]
    for record in data['records']:
        rows.append(f'''<li><label><input type="checkbox" name="record" value="{record['id']}" checked><span class="record-head"><small>{escape(record['kind'])} · {escape(record['source'])}</small><strong>{escape(record['title'])}</strong></span></label><p>{escape(record['observation'])}</p><p class="record-bound">{escape(record['limit'])}</p></li>''')
    return f'''<div class="wrap text-page"><header class="atlas-head"><a class="back-link" href="/methods/">Methods</a><p class="kicker">Worked example · Synthetic records</p><h1>What is holding up onboarding<span>?</span></h1>
    <p class="deck">A team is considering a status dashboard. Four records help it distinguish a request for clearer information from a possible delay in the verification process.</p></header>
    <section class="workbook-intro"><div><h2>Start with what each source can tell you.</h2></div><div><p>Someone asking for more visibility is telling you something real about their experience. To find out where time goes, bring in a different type of record. Keep the sample, region, and stage attached as the explanation develops.</p><p>The four records are fictional. They connect through shared process stages or regions, so they cannot trace an individual’s experience across sources.</p></div></section>
    <section id="exercise" class="workbook"><div><p class="kicker">Evidence available</p><h2>Inspect the records</h2><p class="exercise-help">Uncheck a source to see which statements still have support.</p>
    <ul id="evidence-records">{''.join(rows)}</ul></div><div><div class="interpretation"><p class="kicker">Interpretation</p><h2>What can the team say?</h2>
    <div id="evidence-answer" aria-live="polite"><p>The interview supports a need for clearer status information. A rejection and a regional check identify a verification step to investigate.</p><p>In this fictional sample, 11 of 27 delayed cases stopped at verification. Whether the rule caused any individual delay is still open.</p></div>
    <noscript><p>The initial interpretation uses all four records. Changing the source selection requires JavaScript.</p></noscript></div></div></section>
    <div class="essay-body"><h2>What to do with the disagreement</h2><p>Give the service owner two follow-ups. Test a clearer status message with people waiting for verification. Separately, trace a sample of delayed and on-time requests through the regional check. The first can explain comprehension. The second can test the bottleneck hypothesis.</p>
    <h2>What to retain for later decisions</h2><p>The source version, the basis for each link, the sample denominator, the analyst’s interpretation, and the decision that used it. If the policy record changes, reopen the policy-dependent explanation. The interview remains evidence of a person’s experience.</p>
    <p><a href="/data/onboarding.json">Inspect the four synthetic records (JSON)</a> · <a href="/perspectives/process-provenance/">Read the process provenance investigation</a></p></div></div>'''
