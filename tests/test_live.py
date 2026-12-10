import unittest
from pathlib import Path
from scripts.check_live import load, observe, evaluate

ROOT = Path(__file__).resolve().parents[1]

class LiveSeparationTests(unittest.TestCase):
    def setUp(self):
        self.row = load('jobs/official-watchlist.json')['postings'][0]

    def test_unavailable_not_closed(self):
        self.assertEqual(observe(self.row, None)[0], 'source_unavailable')

    def test_absent_not_closed(self):
        self.assertEqual(observe(self.row, [])[0], 'not_listed_unverified')

    def test_actual_id_and_title_required(self):
        observed = dict(id=self.row['source_id'], title=self.row['title'],
                        absolute_url='https://job-boards.greenhouse.io/gleanwork/jobs/'+self.row['source_id'])
        self.assertEqual(observe(self.row, [observed])[0], 'listed_at_check')
        observed['title'] = 'Changed'
        self.assertEqual(observe(self.row, [observed])[0], 'changed_review_required')

    def test_real_resume_rejected(self):
        with self.assertRaises(ValueError):
            evaluate({'fictional':False}, [self.row], lambda _: self.fail('network attempted'))

    def test_entry_pages_and_relations_resolve(self):
        e = load('dictionary/entries.json')['entries']
        ids = {p['id'] for p in e}
        self.assertEqual(len(ids),len(e))
        for p in e:
            self.assertTrue((ROOT/p['path']).is_file(),p['path'])
            self.assertTrue(all(r['target'] in ids for r in p['relations']))
            if p['kind'] in {'posting','organization','program','course'}:
                self.assertFalse(p['fictional'])
