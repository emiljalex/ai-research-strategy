"""Project a reviewed catalogue into publishable records. Input stays outside the site."""
import argparse
import csv
from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path
import re
import shutil
from urllib.parse import urlsplit
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1]
PUBLIC = ROOT / 'content' / 'atlas'
# At small sizes these reviewed alternatives remain legible in the directory.
DISPLAY_VARIANTS = {
    'grain': 'grain--favicon-4fa5d4d5e7f3',
    'typeform': 'typeform--logo-8977b8f3d1e5',
    'langsmith': 'langsmith--favicon-0c60295f8003',
}
DARK_BACKGROUNDS = set('''aha-discovery alphasense answerthis askable aurelius coframe
descript dig-one dualo ethos fastuna fillout flowise insight7 kameleoon klue langfuse
panoplai quirkos remesh scholarcy tellet tldr-this unbounce userology usertesting weave'''.split())


def write_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def select(row, fields):
    return {field: row[field] for field in fields.split() if row.get(field) is not None}


def public_url(value):
    if not value:
        return None
    parts = urlsplit(value)
    if parts.scheme not in ('https', 'http') or not parts.hostname or parts.username or parts.password:
        return None
    if re.search(r'(?:^|&)(?:token|sig|signature|api_key|key|x-amz-[^=]+)=', parts.query, re.I):
        return None
    if parts.hostname in ('localhost', 'docs.google.com', 'drive.google.com'):
        return None
    if parts.hostname == 'chatgpt.com' and parts.path.startswith(('/c/', '/g/', '/library')):
        return None
    return value


def safe_original(path, digest):
    data = path.read_bytes()
    if sha256(data).hexdigest() != digest:
        raise ValueError(f'Catalogue digest mismatch in {path.name}')
    if path.suffix == '.svg':
        tree = ElementTree.fromstring(data)
        for node in tree.iter():
            tag = node.tag.split('}')[-1].lower()
            illustrator_metadata = (tag == 'foreignobject' and len(node) == 1
                                    and node[0].tag == '{http://ns.adobe.com/AdobeIllustrator/10.0/}pgfRef'
                                    and len(node[0]) == 0)
            if tag in ('script', 'iframe') or (tag == 'foreignobject' and not illustrator_metadata) or any(k.lower().startswith('on') for k in node.attrib):
                raise ValueError(f'Active SVG content in {path.name}')
            for key, val in node.attrib.items():
                if key.split('}')[-1] == 'href' and not val.startswith(('#', 'data:image/')):
                    raise ValueError(f'External SVG reference in {path.name}')
    return data


def import_catalogue(source):
    def rows(name):
        return json.loads((source / 'json' / f'{name}.json').read_text())
    def indexed(name, key=''):
        return {r[key or name[:-1] + '_id']: r for r in rows(name)}

    catalog = {r['tool_id']: select(r, 'tool_id name description scope ai_class product_status research_level license ownership_notes verification_gaps last_verified_date')
               for r in rows('tools')}
    for r in rows('tools'):
        catalog[r['tool_id']]['website'] = public_url(r['website'])
    categories = indexed('categories', 'category_id')
    caps = indexed('capabilities', 'capability_id')
    sources = {}
    for r in rows('sources'):
        if public_url(r['url']):
            sources[r['source_id']] = select(r, 'title publisher url source_type access_date retrieval_method')
    refs = defaultdict(set)
    field_refs = defaultdict(set)
    for evidence in rows('evidence'):
        sid = evidence['source_id']
        if sid in sources:
            key = (evidence['record_table'], evidence['record_id'])
            refs[key].add(sid)
            field_refs[key + (evidence['field_name'],)].add(sid)
    for tid, tool in catalog.items():
        tool['identity_sources'] = sorted(refs['tools', tid])
        for key in ['description', 'product_status', 'license']:
            tool[key + '_sources'] = sorted(field_refs['tools', tid, key])
        for key in ['categories', 'capabilities', 'features', 'integrations', 'limits', 'requirements']:
            tool[key] = []
    for r in rows('tool_categories'):
        target = catalog[r['tool_id']]
        target['categories'].append(r['category_id'])
        if r['is_primary']:
            target['primary_category'] = r['category_id']
    integrations = indexed('integrations')
    for table, key, pk, fields in [
        ('tool_capabilities', 'capabilities', 'tool_capability_id', 'capability_id coverage delivery ai_powered human_involvement scope_notes claim_status verification_date'),
        ('features', 'features', 'feature_id', 'feature_id parent_feature_id name description name_origin availability plan_scope delivery claim_status'),
        ('tool_integrations', 'integrations', 'tool_integration_id', 'delivery direction scope_notes claim_status'),
        ('limitations', 'limits', 'limitation_id', 'description claim_status'),
        ('prerequisites', 'requirements', 'prerequisite_id', 'requirement claim_status'),
    ]:
        for r in rows(table):
            entry = select(r, fields)
            entry['sources'] = sorted(refs[table, r[pk]])
            if table == 'tool_integrations':
                entry['name'] = integrations[r['integration_id']]['name']
            catalog[r['tool_id']][key].append(entry)
    for r in rows('assets'):
        variant = DISPLAY_VARIANTS.get(r['tool_id'])
        selected = r['asset_id'] == variant if variant else r['is_preferred']
        if not selected:
            continue
        assert r['verification_status'] == 'visually_reviewed'
        tid = r['tool_id']
        original = source / r['relative_path']
        data = safe_original(original, r['sha256'])
        name = tid + original.suffix.lower()
        (ROOT / 'assets' / 'brands').mkdir(parents=True, exist_ok=True)
        (ROOT / 'assets' / 'brands' / name).write_bytes(data)
        mark = select(r, 'asset_id asset_type branding_scope identity_notes provenance rights_status rights_url retrieved_date sha256 width height')
        mark.update(file=name, source_page_url=public_url(r['source_page_url']), source_url=public_url(r['source_url']))
        if tid in DARK_BACKGROUNDS:
            mark['dark_background'] = True
        catalog[tid]['mark'] = mark

    for tool in catalog.values():
        write_json(PUBLIC / 'products' / (tool['tool_id'] + '.json'), tool)
    write_json(PUBLIC / 'sources.json', sources)
    write_json(PUBLIC / 'taxonomy.json', {
        'categories': {k: v['name'] for k, v in categories.items()},
        'capabilities': {k: select(v, 'name parent_capability_id node_type sort_order description') for k, v in caps.items()},
    })
    definitions = json.loads((source / 'views/matrix_definitions.json').read_text())
    for key, definition in definitions.items():
        table = source / 'views' / (key + '.csv')
        dest = PUBLIC / 'views' / table.name
        dest.parent.mkdir(exist_ok=True)
        if key == 'm26_reference_audit':
            # Public article only. Image references supplied privately stay in the research archive.
            with table.open(newline='') as src, dest.open('w', newline='') as out:
                reader = csv.DictReader(src)
                writer = csv.DictWriter(out, fieldnames=reader.fieldnames)
                writer.writeheader()
                writer.writerows(row for row in reader if row['reference_id'] == 'article-eleken-ai-ux-research')
            definition['title'] = 'Published reference categories'
            definition['note'] = 'Mapping from the published Eleken article. A reference category is a discovery lead and requires separate feature evidence.'
        else:
            shutil.copyfile(table, dest)
    write_json(PUBLIC / 'views.json', definitions)
    print(f'{len(catalog)} public product profiles, {len(sources)} public source records, {len(definitions)} comparative views.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('catalogue', type=Path)
    import_catalogue(parser.parse_args().catalogue.resolve())
