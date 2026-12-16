"""Check the publication projection and original artwork against its identity records."""
import csv
from hashlib import sha256
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import atlas


class CatalogueTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.products, cls.taxonomy, cls.sources, cls.views = atlas.load_atlas(ROOT)

    def test_snapshot_counts_and_dates(self):
        self.assertEqual(len({p['tool_id'] for p in self.products}), 245)
        self.assertEqual(len(self.sources), 1082)
        self.assertEqual(len(self.views), 30)
        self.assertEqual(sum(c['node_type'] == 'task' for c in self.taxonomy['capabilities'].values()), 91)
        for source in self.sources.values():
            self.assertTrue(source['url'].startswith(('https://', 'http://')))
            self.assertTrue(source['access_date'])

    def test_claim_citations_and_unknowns(self):
        self.assertEqual(sum(len(p['capabilities']) for p in self.products), 1423)
        for p in self.products:
            self.assertTrue(p['description_sources'])
            for row in p['capabilities']:
                self.assertIn(row['capability_id'], self.taxonomy['capabilities'])
                self.assertTrue(row['sources'])
                self.assertTrue(set(row['sources']).issubset(self.sources))

    def test_original_artwork_and_scope(self):
        files = set()
        for p in self.products:
            if mark := p.get('mark'):
                path = ROOT / 'assets' / 'brands' / mark['file']
                self.assertEqual(path.stem, p['tool_id'])
                self.assertEqual(sha256(path.read_bytes()).hexdigest(), mark['sha256'])
                self.assertIn(mark['branding_scope'], {'product','parent_brand','successor_brand','product_family','historical_product'})
                files.add(path.name)
        self.assertEqual(len(files), 223)
        self.assertEqual(files, {p.name for p in (ROOT / 'assets' / 'brands').iterdir() if p.is_file()})

    def test_matrix_columns_and_public_reference_scope(self):
        for key, schema in self.views.items():
            path = ROOT / 'content' / 'atlas' / 'views' / (key + '.csv')
            with path.open(newline='') as stream:
                reader = csv.DictReader(stream)
                self.assertEqual(reader.fieldnames, schema['columns'])
                self.assertEqual(len(reader.fieldnames), len(schema['labels']))
                if key == 'm26_reference_audit':
                    self.assertEqual({r['reference_id'] for r in reader}, {'article-eleken-ai-ux-research'})

    def test_public_tools_agree_on_scope_ai_use_and_adoption_guidance(self):
        source = (ROOT / 'site' / 'rc03' / 'data' / 'tools.js').read_text(encoding='utf-8')
        interactive = json.loads(source.removeprefix('const TD = ').rstrip().removesuffix(';'))
        by_id = {tool['tool_id']: tool for tool in self.products}
        with (ROOT / 'content' / 'atlas' / 'views' / 'm24_status.csv').open(newline='') as stream:
            guidance = {row['tool_id']: row['adoption_guidance'] for row in csv.DictReader(stream)}
        self.assertEqual(set(guidance), set(by_id))
        self.assertEqual({record[0] for record in interactive['p']}, set(by_id))
        self.assertEqual({task[0] for task in interactive['tasks']},
                         {key for key, node in self.taxonomy['capabilities'].items() if node['node_type'] == 'task'})
        coverage = ('full', 'partial', 'unsupported', 'unknown')
        for index, record in enumerate(interactive['p']):
            tool = by_id[record[0]]
            with self.subTest(tool=record[0]):
                self.assertNotIn('verification_gaps', tool)
                self.assertEqual(interactive['advice'][index], tool.get('adoption_guidance', []))
                self.assertEqual(guidance[record[0]], ' | '.join(interactive['advice'][index]))
                self.assertEqual(
                    {interactive['tasks'][row[0]][0]: (coverage[row[1]], row[4], interactive['words'][row[5]])
                     for row in interactive['a'][index]},
                    {row['capability_id']: (row['coverage'], row.get('ai_powered'), row['claim_status'])
                     for row in tool['capabilities']},
                )


if __name__ == '__main__':
    unittest.main()
