import unittest
from pathlib import Path
from scripts.check_live import CV_PATH, PROFILE_PATH, boardsource, digest, exact_url, load, observe, evaluate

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

    def test_real_search_profile_rejected_before_read(self):
        with self.assertRaises(ValueError):
            evaluate(load(CV_PATH), [self.row], lambda _: self.fail('network attempted'),
                     intent={'fictional': False})

    def test_moved_cv_has_one_source_of_truth(self):
        self.assertEqual(load('resume/resume.json'), {'status': 'moved', 'canonical_path': CV_PATH})
        self.assertTrue(load(CV_PATH)['fictional'])
        self.assertTrue(load(PROFILE_PATH)['fictional'])

    def test_every_saved_job_links_to_the_exact_official_posting(self):
        rows = load('jobs/official-watchlist.json')['postings']
        pages = {p.stem for p in (ROOT / 'jobs').glob('*.md') if p.name != 'README.md'}
        self.assertEqual({row['id'] for row in rows}, pages)
        for row in rows:
            with self.subTest(posting=row['id']):
                url = row['reviewed_posting_url']
                self.assertTrue(exact_url(row, url))
                self.assertIn(f'[Employer listing]({url})', (ROOT / 'jobs' / (row['id'] + '.md')).read_text())

    def test_mismatched_ats_link_never_presents_as_verified(self):
        observed = dict(id=self.row['source_id'], title=self.row['title'],
                        absolute_url='https://job-boards.greenhouse.io/gleanwork/jobs/999')
        self.assertEqual(observe(self.row, [observed]), ('source_unavailable', None, None))

    def test_report_preserves_link_but_distinguishes_absent_from_unavailable(self):
        rows = load('jobs/official-watchlist.json')['postings']
        readable = boardsource(self.row['provider'], self.row['board'])
        calls = []
        def fake_reader(url):
            calls.append(url)
            if url != readable:
                raise OSError('public source temporarily unavailable')
            return []
        report = evaluate(load(CV_PATH), rows, fake_reader, intent=load(PROFILE_PATH))
        self.assertEqual(len(calls), 4)
        self.assertEqual(report['readable_boards'], 1)
        self.assertEqual(report['status_counts']['not_listed_unverified'], 3)
        self.assertEqual(report['status_counts']['source_unavailable'], 3)
        self.assertEqual(report['status_counts']['listed_at_check'], 0)
        self.assertEqual(report['results'][0]['target_priority'], 'adjacent')
        self.assertTrue(report['results'][0]['portfolio_signals'])
        self.assertIsNone(report['results'][0]['official_posting_url'])
        self.assertTrue(all(row['application_status'] == 'not_applied' for row in report['results']))
        self.assertIn(f"]({self.row['reviewed_posting_url']}) (previously reviewed link)", digest(report))

    def test_entry_pages_and_relations_resolve(self):
        e = load('dictionary/entries.json')['entries']
        ids = {p['id'] for p in e}
        self.assertEqual(len(ids),len(e))
        for p in e:
            self.assertTrue((ROOT/p['path']).is_file(),p['path'])
            self.assertTrue(all(r['target'] in ids for r in p['relations']))
            if p['kind'] in {'posting','organization','program','course'}:
                self.assertFalse(p['fictional'])
