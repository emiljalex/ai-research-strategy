"""Render the published catalogue using reviewed snapshot records."""
import csv
from html import escape
import json
from xml.etree import ElementTree
import shutil

COMPARE = '/tools/compare/'
FEATURED = ('dscout', 'maze', 'dovetail', 'outset', 'condens', 'great-question')
SOURCE = 'https://github.com/emiljalex/ai-research-strategy/tree/main/content/atlas'
LABELS = {'in_depth': 'In-depth documentation', 'profiled': 'Profiled', 'discovered': 'Discovery record',
          'unknown': 'Unknown', 'product_family': 'Shared product-family mark', 'parent_brand': 'Parent brand',
          'successor_brand': 'Successor brand', 'historical_product': 'Historical product mark',
          'product': 'Product mark', 'page_open': 'Page reviewed', 'search_result': 'Indexed extract',
          'vendor_reported': 'Vendor-reported', 'editorial_assessment': 'Editorial assessment',
          'general_purpose': 'General purpose', 'active': 'Active', 'ai_native': 'AI-native'}


def label(value):
    return LABELS.get(value, (value or 'unknown').replace('_', ' ').capitalize())


def e(value):
    return escape(str(value), quote=True)


def load_atlas(root):
    base = root / 'content' / 'atlas'
    read = lambda path: json.loads(path.read_text(encoding='utf-8'))
    products = sorted((read(p) for p in (base / 'products').glob('*.json')), key=lambda p: p['name'].casefold())
    return products, read(base / 'taxonomy.json'), read(base / 'sources.json'), read(base / 'views.json')


def mark(tool, eager=False):
    a = tool.get('mark')
    if not a:
        return ''
    scope = label(a['branding_scope'])
    bg = ' brand-dark' if a.get('dark_background') else ''
    loading = 'eager' if eager else 'lazy'
    return f'<span class="brand-tile{bg}"><img src="/assets/brands/{e(a["file"])}" alt="{e(tool["name"])} · {e(scope)}" loading="{loading}" decoding="async"></span>'


def samples(products):
    tools = {p['tool_id']:p for p in products}
    return ''.join(f'<a class="sample" href="/tools/{tid}/">{mark(tools[tid], True)}<span>{e(tools[tid]["name"])}</span></a>' for tid in FEATURED)


def select_control(name, title, choices, initial='', prompt=None):
    options = f'<option value="">{e(prompt)}</option>' if prompt else ''
    for value, text in choices:
        sel = ' selected' if value == initial else ''
        options += f'<option value="{e(value)}"{sel}>{e(text)}</option>'
    return f'<label class="select-label">{e(title)}<select name="{e(name)}">{options}</select></label>'


def index(products, taxonomy):
    caps, cats = taxonomy['capabilities'], taxonomy['categories']
    groups = sorted((r['sort_order'], k, r['name']) for k,r in caps.items() if r['node_type']=='domain')
    tasks = sorted(((k,r['name']) for k,r in caps.items() if r['node_type']=='task'),key=lambda x:x[1])
    row_list = []
    for tool in products:
        tid = tool['tool_id']
        available = [c['capability_id'] for c in tool['capabilities'] if c['coverage'] in ('full','partial')]
        activities = list(dict.fromkeys(caps[c]['parent_capability_id'] for c in available))
        primary = cats.get(tool.get('primary_category'), 'Classification open')
        facets = {'task':' '.join(available), 'activity':' '.join(activities), 'category':' '.join(tool['categories']),
                  'status':tool['product_status'],'depth':tool['research_level'],'scope':tool['scope']}
        attrs = ' '.join(f'data-{k}="{e(v)}"' for k,v in facets.items())
        text = ' '.join([tool['name'],tool['description'],primary]+[caps[c]['name'] for c in available])
        scope = tool.get('mark',{}).get('branding_scope')
        note = f'<span class="scope-note">{e(label(scope))}</span>' if scope and scope!='product' else ''
        row_list.append(f'''<li {attrs} data-search="{e(text)}"><a class="product-line" href="/tools/{e(tid)}/">
        <div class="row-brand">{mark(tool)}{note}</div><div class="row-copy"><h2>{e(tool["name"])}</h2><p>{e(tool["description"])}</p></div>
        <div class="row-kind">{e(primary)}<small>{e(label(tool["product_status"]))}</small></div></a></li>''')
    activity = select_control('activity','Research activity',[(k,n) for _,k,n in groups],prompt='All activities')
    filters = [select_control('task','Specific task',tasks,prompt='All tasks'),
               select_control('category','Product category',sorted(cats.items(),key=lambda x:x[1]),prompt='All categories')]
    for key, pretty in [('status','Product status'),('depth','Profile depth'),('scope','Research relevance')]:
        raw = {'status':'product_status','depth':'research_level','scope':'scope'}[key]
        opts = sorted({p[raw] for p in products})
        filters.append(select_control(key,pretty,[(k,label(k)) for k in opts],prompt='All'))
    return f'''<div class="wrap atlas-page"><header class="atlas-head"><p class="kicker">Tools Intelligence Hub</p>
    <h1>Research tools atlas<span>.</span></h1><p class="deck">Explore {len(products)} products by the work you need to do. Open a profile to see what the sources support, where a feature fits, and what still needs testing.</p>
    <div class="atlas-meta"><a href="{COMPARE}">Compare two products</a><a href="/sources/#tools">How to read the catalogue</a></div></header>
    <section aria-label="Selected product profiles" class="sample-strip">{samples(products)}</section>
    <form id="catalog-filters" class="atlas-filters" hidden><div class="filter-main"><label class="search-label">Search the catalogue<input name="q" type="search" placeholder="Product, task, or keyword" autocomplete="off"></label>{activity}</div>
    <details id="more-filters"><summary>More filters</summary><div class="filter-extra">{''.join(filters)}</div></details></form>
    <noscript><p>Browse the alphabetical list below. Search and filters use JavaScript.</p></noscript>
    <div class="result-bar"><p id="result-count" aria-live="polite">{len(products)} products</p><button type="button" id="clear-filters" hidden>Clear filters</button></div>
    <p id="no-tools" hidden>No products match these filters. Try a broader activity or clear your search.</p><ul class="product-list" id="product-list">{''.join(row_list)}</ul></div>'''


def profile(tool, taxonomy, sources):
    tid, name = tool['tool_id'], e(tool['name'])
    cats, caps = taxonomy['categories'], taxonomy['capabilities']
    used = set(tool['identity_sources'])
    for group in ['capabilities','features','integrations','limits','requirements']:
        for row in tool[group]:
            used.update(row['sources'])
    ordered = sorted(used,key=lambda k:(sources[k]['publisher'] or '',sources[k]['title'],k))
    numbers = {key:i for i,key in enumerate(ordered,1)}
    def cites(keys):
        return ' '.join(f'<a class="ref" href="#s{numbers[k]}" aria-label="Source {numbers[k]}">[{numbers[k]}]</a>' for k in keys)
    def attr(title,value):
        return f'<div><dt>{title}</dt><dd>{value}</dd></div>'
    def fold(title,values):
        if not values:
            return ''
        return f'<details class="profile-fold"><summary>{title} <small>({len(values)})</small></summary><ul>{"".join("<li>"+v+"</li>" for v in values)}</ul></details>'
    categories = ', '.join(cats[c] for c in tool['categories']) or 'Unknown'
    status = e(label(tool['product_status']))+' '+cites(tool['product_status_sources'])
    attributes = ''.join([attr('Product status',status),attr('Profile depth',e(label(tool['research_level']))),
                          attr('Catalogue scope',e(label(tool['scope']))),attr('Snapshot date',e(tool['last_verified_date']))])
    capability_rows = []
    for c in sorted(tool['capabilities'],key=lambda c:caps[c['capability_id']]['name']):
        task=caps[c['capability_id']]
        links=cites(c['sources']) or '<span class="dim">No public citation recorded.</span>'
        capability_rows.append(f'''<tr><th scope="row"><a href="/tools/?task={e(c['capability_id'])}">{e(task['name'])}</a><small>{e(caps[task["parent_capability_id"]]["name"])}</small></th>
        <td>{e(c.get("scope_notes") or task["description"])} {links}<small>{e(label(c["coverage"]))} coverage · {e(label(c["delivery"]))} · {e(label(c["claim_status"]))}</small></td></tr>''')
    cap_table = ('<table class="facts"><thead><tr><th>Research task</th><th>Documented scope and evidence</th></tr></thead><tbody>'+''.join(capability_rows)+'</tbody></table>') if capability_rows else '<p>Task coverage is still open in this snapshot.</p>'
    defs = {f['feature_id']: f['name'] for f in tool['features']}
    features = []
    for f in tool['features']:
        parent=defs.get(f.get('parent_feature_id'))
        context = ('Part of '+e(parent)+' · ') if parent else ''
        features.append(f'<strong>{e(f["name"])}</strong> {e(f.get("description",""))} {cites(f["sources"])}<small>{context}{e(label(f["availability"]))} · {e(label(f["name_origin"]))}'+(f' · {e(f["plan_scope"])}' if f.get("plan_scope") else '')+'</small>')
    integrations = [f'<strong>{e(i["name"])}</strong> · {e(label(i["delivery"]))}. {e(i.get("scope_notes",""))} {cites(i["sources"])}' for i in tool['integrations']]
    limits = [e(i['description'])+' '+cites(i['sources']) for i in tool['limits']]
    reqs = [e(i['requirement'])+' '+cites(i['sources']) for i in tool['requirements']]
    gaps = [e(g) for g in tool.get('verification_gaps',[])]
    a=tool.get('mark')
    if a:
        source_link = a.get('source_url') or a.get('source_page_url')
        mark_note=f'{e(label(a["branding_scope"]))}. {e(a.get("identity_notes") or "")} Artwork retrieved {e(a["retrieved_date"])}. Usage rights {e(a["rights_status"])}.'
        if source_link:
            mark_note+=f' <a href="{e(source_link)}">Artwork source</a>.'
    else:
        mark_note='No reviewed artwork was available for this product in the catalogue.'
    refs=[]
    for k in ordered:
        s=sources[k]
        refs.append(f'''<li id="s{numbers[k]}"><a href="{e(s["url"])}">{e(s["title"])}</a><small>{e(s.get("publisher") or "Publisher unrecorded")} · {e(label(s["source_type"]))} · {e(label(s["retrieval_method"]))} · accessed {e(s.get("access_date","date unknown"))}</small></li>''')
    website=f'<a href="{e(tool["website"])}">Product website</a>' if tool['website'] else ''
    license_line=e(tool.get('license','Unrecorded'))+' '+cites(tool['license_sources'])
    return f'''<div class="wrap profile-page"><header class="profile-head"><a class="back-link" href="/tools/">Tools atlas</a><div class="profile-title">{mark(tool,True)}<div><p class="kicker">{e(categories)}</p><h1>{name}</h1></div></div>
    <p class="deck">{e(tool["description"])} {cites(tool['description_sources'])}</p>
    <div class="atlas-meta">{website}<a href="{COMPARE}?a={e(tid)}&amp;b={'maze' if tid=='condens' else 'condens'}">Compare this product</a></div></header>
    <dl class="fact-bar">{attributes}</dl><div class="profile-body"><section><h2>What it can support</h2>{cap_table}
    {fold('Documented features',features)}{fold('Integrations',integrations)}{fold('Prerequisites',reqs)}{fold('Limitations',limits)}{fold('Open questions',gaps)}
    </section><aside><h2>Reading this profile</h2><p>Task coverage reflects the cited documentation at the snapshot date. An unrecorded task remains unknown. Product effectiveness has not been independently tested.</p>
    <h3>Licence and identity</h3><p>Product licence: {license_line}.</p><p>{mark_note}</p><a href="/sources/#tools">Catalogue methodology</a></aside></div>
    <section class="references"><h2>Sources for {name}</h2>{'<ol>'+''.join(refs)+'</ol>' if refs else '<p>No public claim-level citations were available in the snapshot.</p>'}
    <a href="{SOURCE}/products/{e(tid)}.json">Inspect the profile record</a></section></div>'''


def comparison(products, views):
    opts=[(p['tool_id'],p['name']) for p in products]
    controls=select_control('a','First product',opts,'dovetail')+select_control('b','Second product',opts,'condens')+select_control('view','Compare by',[(k,v['title']) for k,v in views.items()],'m08_repositories')
    files=''.join(f'<li><a href="/data/comparisons/{e(k)}.csv">{e(v["title"])}</a></li>' for k,v in views.items())
    return f'''<div class="wrap compare-page"><header class="atlas-head"><a class="back-link" href="/tools/">Tools atlas</a><h1>Compare tools<span>.</span></h1>
    <p class="deck">Read two profiles against the same question. Each view preserves the scope and unknowns recorded in the catalogue.</p></header>
    <form id="comparison" hidden>{controls}</form><p id="comparison-status" role="status"></p><div id="comparison-result"></div>
    <noscript><p>Interactive comparison uses JavaScript. All comparison tables are also available below.</p></noscript>
    <details class="profile-fold"><summary>Download the 30 comparison tables</summary><ul>{files}</ul></details></div>'''


def publish_data(folder,root):
    source=root/'content'/'atlas'
    dest=folder/'data'/'comparisons'
    dest.mkdir(parents=True)
    shutil.copyfile(source/'views.json',dest/'index.json')
    for path in (source/'views').glob('*.csv'):
        shutil.copyfile(path,dest/path.name)
        with path.open(newline='',encoding='utf-8') as f:
            reader=csv.DictReader(f)
            by_product={}
            for row in reader:
                if row['tool_id']:
                    by_product.setdefault(row['tool_id'],[]).append(list(row.values()))
        (dest/(path.stem+'.json')).write_text(json.dumps(by_product,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
    for product_file in (source/'products').glob('*.json'):
        product=json.loads(product_file.read_text())
        if a:=product.get('mark'):
            filename=a['file']
            dest_mark=folder/'assets'/'brands'/filename
            dest_mark.parent.mkdir(exist_ok=True)
            data = (root / 'assets' / 'brands' / filename).read_bytes()
            # Inline vendor SVGs can omit the namespace that external image files require.
            if filename.endswith('.svg') and ElementTree.fromstring(data).tag == 'svg':
                data = data.replace(b'<svg', b'<svg xmlns="http://www.w3.org/2000/svg"', 1)
            dest_mark.write_bytes(data)
