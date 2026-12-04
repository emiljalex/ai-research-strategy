"""Page composition. All routes used here are site-relative directory URLs."""
from html import escape as e
from content import SECTIONS, markdown
from editorial import about, opening

SITE = "AI Research Strategy"
NAV = [("/perspectives/", "Perspectives"), ("/methods/", "Methods"), ("/tools/", "Tools"), ("/lab/", "Lab"), ("/about/", "About")]


def wordmark():
    return '<span class="mark" aria-hidden="true"><i></i><i></i><i></i><i></i></span><span>AI Research Strategy</span>'


def eyebrow(text, color=""):
    return f'<div class="eyebrow {color}"><span aria-hidden="true"></span>{e(text)}</div>'


def header(path):
    links = []
    for url, name in NAV:
        current = ' aria-current="page"' if url == path else ' aria-current="location"' if path.startswith(url) else ''
        links.append(f'<a href="{url}"{current}>{name}</a>')
    items = "".join(links)
    return f'''<a class="skip" href="#main">Skip to content</a>
<header class="mast"><div class="wrap mast-inner">
<a class="wordmark" href="/" aria-label="{SITE}, home">{wordmark()}</a>
<nav aria-label="Main navigation" class="desktop-nav">{items}</nav>
<details class="mobile-menu"><summary>Menu <i aria-hidden="true"></i></summary><nav aria-label="Mobile navigation">{items}</nav></details>
</div></header>'''


def footer(review):
    edition = "Private review" if review else "An independent field guide by Emil Alex"
    links = " ".join(f'<a href="{url}">{name}</a>' for url, name in NAV)
    return f'''<footer><div class="wrap footer-inner"><div><a class="wordmark" href="/">{wordmark()}</a><p>{edition}</p></div>
<nav aria-label="Footer">{links} <a href="/field-notes/">Field notes</a> <a href="/sources/">Sources</a> <a href="https://github.com/emiljalex/ai-research-strategy">GitHub</a></nav></div></footer>'''


def meta(article):
    draft = '<span class="draft">Founder review draft</span><span class="meta-dot">·</span>' if article.status == "draft" else ""
    return f'<div class="meta">{draft}<span>{e(article.kind)}</span><span class="meta-dot">·</span><span>{article.minutes} min read</span></div>'


def home(entries, review, brand_strip):
    return opening(entries, review, brand_strip)


COLLECTION_NOTES = {
    "perspectives": ("A question to read with", "Which organizational choices are still open when evidence arrives, and who can reopen one after a correction?", "/lab/", "Follow a decision in the Lab"),
    "methods": ("Use a method", "Choose one recommendation from a piece of work you know. Bring the source, the interpretation, and the person who will act on it.", "/field-notes/when-one-label-moves/", "See a worked example"),
    "field-notes": ("How to read a bench note", "Look for the fixture, the change, the observed result, and the point where the example stops supporting a conclusion.", "/lab/", "Reproduce the experiment")
}


def collection(section, entries):
    title, description = SECTIONS[section]
    rows = []
    for a in entries:
        if a.section == section:
            rows.append(f'''<article class="list-entry"><div class="section-label">{e(a.kind)}</div><h2><a href="{a.url}">{e(a.title)}</a></h2>
<p>{e(a.description)}</p>{meta(a)}</article>''')
    if section == "methods":
        rows.insert(0, '<article class="list-entry"><div class="section-label">Interactive method</div><h2><a href="/methods/connected-evidence/">What is holding up onboarding?</a></h2><p>Withdraw a source and see which claims the remaining evidence can support.</p></article>')
    side_title, side, url, link = COLLECTION_NOTES[section]
    return f'''<div class="wrap"><header class="section-intro">{eyebrow("Journal")}<h1>{title}</h1><p class="standfirst">{description}</p></header>
<div class="collection-grid"><div>{"".join(rows)}</div><aside class="margin-card"><h2>{side_title}</h2><p>{side}</p><a class="text-link" href="{url}">{link}</a></aside></div></div>'''


def section_navigation(title, items):
    return f'''<aside class="contents"><nav class="wide-contents" aria-label="{title}"><p class="section-label">{title}</p><ul>{items}</ul></nav>
<details class="compact-contents"><summary>{title}</summary><nav aria-label="{title}"><ul>{items}</ul></nav></details></aside>'''


def article_page(a, entries=()):
    body, headings = markdown(a.body)
    contents = "".join(f'<li><a href="#{anchor}">{e(label)}</a></li>' for anchor, label in headings)
    if a.slug == "ai-moderated-interviews":
        body += '<figure class="work-figure"><img src="/assets/figures/analysis-paths.svg" alt="A single analysis path compared with parallel AI-assisted passes that converge on interpretation and review."><figcaption>Illustrative workflow. More interpretations can reach the same review point. No timing or performance comparison is implied.</figcaption></figure>'
    if a.slug == "delegated-actions":
        body += '''<figure class="action-sequence"><figcaption>Where can someone intervene?</figcaption><ol>
        <li><strong>Interpret</strong><span>The assistant picks a meeting and a date. The requester can correct either.</span></li>
        <li><strong>Change</strong><span>A calendar entry moves. A reviewer can inspect the exact change.</span></li>
        <li><strong>Notify</strong><span>Other people receive an update. Recovery now includes contacting them.</span></li>
        </ol></figure>'''
    name = SECTIONS[a.section][0]
    series = ""
    if a.series:
        related = [item for item in entries if item.series == a.series and item.url != a.url]
        links = "".join(f'<li><a href="{item.url}">{e(item.title)}</a></li>' for item in related)
        series = f'<aside class="series"><p class="section-label">Series · {e(a.series)}</p><ul>{links}</ul></aside>' if links else ""
    return f'''<article class="wrap"><header class="article-head"><a class="back-link" href="/{a.section}/">{name}</a>
<h1>{e(a.title)}</h1><p class="standfirst">{e(a.description)}</p>{meta(a)}</header>
<div class="reader-grid">{section_navigation("In this piece", contents)}
<div class="prose">{body}{series}<div class="endnote"><a class="text-link" href="/{a.section}/">Return to {name}</a></div></div></div></article>'''


def lab():
    return f'''<div class="wrap"><header class="section-intro lab-intro"><div>{eyebrow("Lab · Interactive study")}<h1>The Intervention Lab</h1>
<p class="standfirst">Change one interpretation. Follow what happens to the decision.</p></div><p class="lab-context">Three fictional accounts, one interpretive choice. This study isolates the right to correct a label after handoff. A fixed rule runs in your browser.</p></header>
<div class="companion"><div><span class="section-label">Companion experiment</span><h2><a href="/lab/rollout-rehearsal/">The rollout rehearsal</a></h2></div><p>Change the proposed pilot and trace evidence, routing and the product owner’s authority to sign.</p></div>
<section id="workbench" class="bench" aria-labelledby="bench-title"><div class="bench-header"><h2 id="bench-title">The pickup notice</h2><span class="fixture-tag">Synthetic example</span></div>
<noscript><p class="no-js">The interactive controls need JavaScript. <a href="/field-notes/when-one-label-moves/">Read the full before-and-after comparison.</a></p></noscript>
<div class="workbench-controls" hidden><div class="bench-columns">
<div class="bench-source"><h3>Inspect a source</h3><form id="revision">
<label for="account">Source account</label><select id="account"><option value="0">Account A</option><option value="1" selected>Account B</option><option value="2">Account C</option></select>
<blockquote id="account-quote"></blockquote><p class="current">Current interpretation <strong id="current-label"></strong></p>
<label for="interpretation">Change interpretation</label><select id="interpretation"><option value="entrance">Finding the entrance</option><option value="hours">Opening hours</option><option value="expiry">Hold expiration</option></select>
<button type="submit" class="button" id="apply" disabled>Apply revision</button></form></div>
<div class="bench-result"><h3>Trace the consequence</h3><p class="section-label">Accounts by interpretation</p>
<div class="count-row" id="count-entrance"><span>Finding the entrance</span><output aria-label="Finding the entrance count">2</output><div class="meter" aria-hidden="true"></div></div>
<div class="count-row" id="count-hours"><span>Opening hours</span><output aria-label="Opening hours count">0</output><div class="meter" aria-hidden="true"></div></div>
<div class="count-row" id="count-expiry"><span>Hold expiration</span><output aria-label="Hold expiration count">1</output><div class="meter" aria-hidden="true"></div></div>
<div class="decision"><span class="section-label">Proposed next step</span><p id="lab-action"></p><small id="lab-reason"></small></div></div></div>
<div class="history"><div><h3>Revision history</h3><p id="empty-log">The original labels are in place.</p><ol id="history-list"></ol></div><div class="history-actions"><button id="undo" disabled>Undo last change</button><button id="reset" disabled>Reset example</button></div></div>
<p id="lab-status" class="sr-only" role="status" aria-live="polite"></p></div></section>
<div class="lab-after"><h2>What the rule assumes</h2><div><p>Each account receives one label. A unique leading label triggers a suggested action. A tie prompts another inquiry. You can revise the labels and undo a revision. The rule and the source accounts stay fixed.</p><div class="actions"><a class="text-link" href="/field-notes/when-one-label-moves/">Read the bench note</a><a class="text-link" href="/assets/lab-model.js" download="intervention-model.js">Download the decision rule</a></div></div></div></div>'''

