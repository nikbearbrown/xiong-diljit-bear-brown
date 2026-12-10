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
        intent=json.loads((ROOT/'profile/profile.json').read_text())
        self.assertFalse({'role_targets','research_question','target_roles'} & resume.keys())
        self.assertTrue(intent['target_roles'])
        self.assertTrue(resume['experience'][0]['record_is_fictional'])
        self.assertEqual(resume['experience'][0]['organization'],'Humanitarians AI')

    def test_control_review_cannot_be_self_approved(self):
        from scripts.internship_samples import control_readiness
        f=read('mycroft-controls.json')
        f['controls'][0]['reviewer']=f['controls'][0]['preparer']
        self.assertEqual(control_readiness(f)[0]['issues'],['reviewer_not_independent'])

    def test_duplicate_candidates_require_matching_vendor(self):
        from scripts.internship_samples import aging_workbench
        f=read('mycroft-aging.json')
        f['invoices'][1]['vendor_id']='other-vendor'
        got=aging_workbench(f)
        self.assertEqual(got['duplicate_candidates'],[])
        self.assertEqual(sum(got['bucket_cents'].values()),60000)

    def test_campaign_rejects_impossible_counts_and_preserves_missing_denominator(self):
        from scripts.internship_samples import campaign_results
        f=read('madison-results.json')
        self.assertIsNone(campaign_results(f)['arms'][2]['rate'])
        f[0]['conversions']=101
        with self.assertRaises(ValueError):
            campaign_results(f)

    def test_profile_and_fictional_work_status_boundary(self):
        import json
        from scripts.internship_samples import ROOT
        cv=json.loads((ROOT/'resume/resume.json').read_text())
        profile=json.loads((ROOT/'profile/profile.json').read_text())
        status=cv['us_work_eligibility']
        self.assertEqual(status['student_visa_class'],'F-1')
        self.assertTrue(status['record_is_fictional'])
        self.assertFalse(status['unrestricted_us_work_authorization'])
        self.assertIsNone(status['current_authorization_basis'])
        self.assertFalse({'doctoral_paths','research_interests','geography'} & cv.keys())
        self.assertNotIn('us_work_eligibility',profile)
        self.assertEqual(len(cv['experience'][0]['evidence_ids']),5)
        self.assertTrue(all((ROOT/'roles'/f"{t['role_id']}.md").exists() for t in profile['target_roles']))
