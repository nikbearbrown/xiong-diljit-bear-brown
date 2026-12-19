from unittest import TestCase

from scripts.check_live import CV_PATH, PROFILE_PATH, boardsource, evaluate, load
from scripts.discover_daily import discovery_digest


class DailyDiscoveryTests(TestCase):
    def setUp(self):
        self.rows = load('jobs/official-watchlist.json')['postings']
        self.cv = load(CV_PATH)
        self.intent = load(PROFILE_PATH)
        self.gh = boardsource('greenhouse', 'gleanwork')
        self.ashby = boardsource('ashby', 'langchain')
        self.calls = []

    def posting(self, posting_id, title='Research Engineer, Model Evaluations', location='Boston, MA',
                host='job-boards.greenhouse.io', board='gleanwork'):
        return {'id': posting_id, 'title': title, 'location': {'name': location},
                'absolute_url': f'https://{host}/{board}/jobs/{posting_id}?source=test'}

    def run_report(self, feeds, intent=None):
        def read(url):
            self.calls.append(url)
            if url in feeds:
                return feeds[url]
            raise OSError('simulated unavailable')
        return evaluate(self.cv, self.rows, read, intent=self.intent if intent is None else intent)

    def test_reuses_four_reads_and_does_not_promote_reviewed_unavailable_or_mismatched(self):
        known = self.posting(self.rows[1]['source_id'], self.rows[1]['title'])
        genuine = self.posting(111)
        wrong_host = self.posting(222, host='invalid.example')
        wrong_board = self.posting(333, board='not-glean')
        irrelevant = self.posting(444, title='Account Manager')
        unlisted = {**self.posting(555), 'isListed': False}
        duplicated = self.posting(666)
        report = self.run_report({self.gh: [known, genuine, wrong_host, wrong_board, irrelevant, unlisted,
                                           duplicated, self.posting(666, title='Account Manager')]})
        self.assertEqual(len(self.calls), 4)
        self.assertEqual(len(report['results']), len(self.rows))
        d = report['discovery']
        self.assertEqual(d['candidate_count'], 1)
        lead = d['candidates'][0]
        self.assertEqual(lead['source_id'], '111')
        self.assertEqual(lead['geography_observation'], 'preferred_city_mentioned')
        self.assertEqual(lead['official_posting_url'], 'https://job-boards.greenhouse.io/gleanwork/jobs/111')
        self.assertIsNone(lead['eligibility'])
        self.assertIsNone(lead['requirements'])
        self.assertTrue(all(b['candidate_count'] is None for b in d['boards'] if b['status'] == 'source_unavailable'))

    def test_ashby_remote_is_not_remote_eligibility_and_only_active_roles_apply(self):
        ashby = {'title': 'Frontend Engineer, Observability UI', 'location': 'Remote', 'isRemote': True,
                 'jobUrl': 'https://jobs.ashbyhq.com/langchain/unreviewed-example'}
        d = self.run_report({self.ashby: [ashby]})['discovery']
        self.assertEqual(d['candidates'][0]['geography_observation'], 'remote_mentioned_scope_unverified')
        self.assertEqual(d['candidates'][0]['matched_roles'][0]['role_id'], 'ai-observability-frontend-engineer')
        d = self.run_report({self.ashby: [ashby]}, {**self.intent, 'target_roles': []})['discovery']
        self.assertEqual(d['candidate_count'], 0)

    def test_bounds_ranked_results_and_escapes_board_text(self):
        posts = [self.posting(500 + i, title='Evals <tag> | reviewer @example', location='') for i in range(25)]
        d = self.run_report({self.gh: posts})['discovery']
        self.assertEqual(d['candidate_count'], 25)
        self.assertEqual(len(d['candidates']), 20)
        self.assertEqual(d['candidates'][0]['geography_observation'], 'location_unknown')
        digest = discovery_digest(d)
        self.assertIn('Unavailable feeds do not establish zero openings', digest)
        self.assertNotIn('@example', digest)
        self.assertIn(r'\|', digest)
