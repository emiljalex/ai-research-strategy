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


if __name__ == '__main__':
    unittest.main()
