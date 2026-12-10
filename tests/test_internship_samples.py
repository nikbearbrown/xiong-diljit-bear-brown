import copy,unittest
from scripts.internship_samples import claim_review,read,reconciliation,run

class InternshipSamples(unittest.TestCase):
    def test_checked_examples(self):
        self.assertEqual(run(),read('expected.json'))
    def test_ledger_controls_stop(self):
        f=read('mycroft-reconciliation.json')
        f['ledger']['control_cents']+=1
        self.assertEqual(reconciliation(f['subledger'],f['ledger'])['reason'],'control_total')
    def test_duplicate_even_if_total_matches(self):
        f=read('mycroft-reconciliation.json')
        f['subledger']['items']+=f['subledger']['items'][:1];f['subledger']['control_cents']+=30000
        self.assertEqual(reconciliation(f['subledger'],f['ledger'])['reason'],'duplicate_id')
    def test_period_mismatch(self):
        f=read('mycroft-reconciliation.json');f['ledger']['period']='2026-11'
        self.assertEqual(reconciliation(f['subledger'],f['ledger'])['reason'],'period_mismatch')
    def test_no_automatic_signoff(self):
        r=run(); self.assertFalse(any(c['owner_signoff'] for c in r['madison']))
        self.assertTrue(all(i['resolution']=='human_review_pending' for i in r['mycroft']['exceptions']))
    def test_scope_not_just_arithmetic(self):
        f=read('madison-claims.json')
        result=claim_review(f['claims'],f['evidence'])
        self.assertEqual(result[1]['state'],'narrow_to_evidence')
        self.assertEqual(result[2]['state'],'remove_unsupported')


    def test_cv_is_history_and_goals_are_separate(self):
        import json
        from scripts.internship_samples import ROOT
        resume=json.loads((ROOT/'resume/resume.json').read_text())
        intent=json.loads((ROOT/'search/profile.yml').read_text())
        self.assertFalse({'role_targets','research_question','target_roles'} & resume.keys())
        self.assertTrue(intent['target_roles'])
        self.assertTrue(resume['experience'][0]['record_is_fictional'])
        self.assertEqual(resume['experience'][0]['organization'],'Humanitarians AI')
