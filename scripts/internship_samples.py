"""Deterministic work sample checks; no production imports or AI calls."""
import argparse,json
from datetime import date
from itertools import combinations
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'portfolio'/'work-samples'
def read(name):return json.loads((DATA/name).read_text())
def reconciliation(sub,gl):
    if sub['period']!=gl['period']:return {'status':'blocked','reason':'period_mismatch'}
    for b in (sub,gl):
        ids=[r['id'] for r in b['items']]
        if len(set(ids))!=len(ids):return {'status':'blocked','reason':'duplicate_id'}
        if any(type(r['cents']) is not int for r in b['items']):return {'status':'blocked','reason':'invalid_amount'}
        if sum(r['cents'] for r in b['items'])!=b['control_cents']:return {'status':'blocked','reason':'control_total'}
    li={r['id']:r['cents'] for r in sub['items']}; ri={r['id']:r['cents'] for r in gl['items']}
    queue=[]
    for k in sorted(li.keys()|ri.keys()):
        if k in li and k in ri and li[k]==ri[k]:continue
        why='missing_gl' if k not in ri else 'missing_subledger' if k not in li else 'amount_mismatch'
        queue.append({'item':k,'evidence':[sub['source']+'#'+k if k in li else None,gl['source']+'#'+k if k in ri else None],
                      'state':why,'delta_cents':li.get(k,0)-ri.get(k,0),'resolution':'human_review_pending'})
    return {'status':'review_pending','period':sub['period'],'net_delta_cents':sub['control_cents']-gl['control_cents'],'exceptions':queue}
def claim_review(claims,evidence):
    src={s['id']:s for s in evidence}
    if len(src)!=len(evidence) or len({c['id'] for c in claims})!=len(claims):raise ValueError('Duplicate claim or evidence ID')
    out=[]
    for c in claims:
        e=src.get(c['source'])
        if e is None:state='remove_unsupported'
        elif 'scope' not in c or 'measure' not in c or (c['scope'],c['measure'])!=(e['scope'],e['measure']):state='narrow_to_evidence'
        elif c['value']!=e['value']:state='correct_mismatch'
        else:state='supported_on_fixture'
        out.append({'claim_id':c['id'],'state':state,'source_id':e['id'] if e else None,
                    'locator':e['locator'] if e else None,'owner_signoff':False})
    return out
def control_readiness(fixture):
    out = []
    for control in fixture['controls']:
        issues = []
        if control['evidence_period'] != fixture['period']:
            issues.append('wrong_period')
        if not control['reviewer']:
            issues.append('missing_reviewer')
        elif control['reviewer'] == control['preparer']:
            issues.append('reviewer_not_independent')
        elif control['reviewer'] not in fixture['reviewers']:
            issues.append('reviewer_not_authorized_in_fixture')
        out.append({'id': control['id'], 'source': control['source'],
                    'status': 'blocked' if issues else 'ready_for_review',
                    'issues': issues, 'effectiveness_signoff': False})
    return out

def aging_workbench(fixture):
    as_of = date.fromisoformat(fixture['as_of'])
    invoices = fixture['invoices']
    if len({i['id'] for i in invoices}) != len(invoices):
        raise ValueError('Repeated invoice ID')
    buckets = dict.fromkeys(('current', '1-30', '31-60', '61-90', '91+'), 0)
    for i in invoices:
        if type(i['cents']) is not int or i['cents'] <= 0 or not i['vendor_id']:
            raise ValueError('Invoice requires a positive integer cent balance and a vendor ID')
        if date.fromisoformat(i['issued']) > as_of:
            raise ValueError('Invoice issued after snapshot date')
        age = (as_of - date.fromisoformat(i['due'])).days
        bucket = ('current' if age <= 0 else '1-30' if age <= 30 else
                  '31-60' if age <= 60 else '61-90' if age <= 90 else '91+')
        buckets[bucket] += i['cents']
    candidates = []
    for a, b in combinations(sorted(invoices, key=lambda i:i['id']), 2):
        if (a['vendor_id'] == b['vendor_id'] and a['cents'] == b['cents']
            and abs((date.fromisoformat(a['issued'])-date.fromisoformat(b['issued'])).days) <= 7):
            candidates.append([a['id'], b['id']])
    return {'as_of': fixture['as_of'], 'bucket_cents': buckets,
            'duplicate_candidates': candidates, 'confirmed_duplicates': []}

def campaign_results(fixture):
    out = []
    for row in fixture:
        n, k = row['eligible_visits'], row['conversions']
        if type(k) is not int or k < 0 or (n is not None and (type(n) is not int or n < k)):
            raise ValueError('Invalid visit or conversion count')
        out.append({'arm': row['arm'], 'source': row['source'], 'conversions': k,
                    'eligible_visits': n, 'rate': k/n if n else None})
    return {'arms': out, 'causal_effect_estimated': False}

def run():
    a=read('mycroft-reconciliation.json');b=read('madison-claims.json')
    return {'synthetic':True,'mycroft':reconciliation(a['subledger'],a['ledger']),
        'madison':claim_review(b['claims'],b['evidence']),
        'mycroft_controls':control_readiness(read('mycroft-controls.json')),
        'mycroft_aging':aging_workbench(read('mycroft-aging.json')),
        'madison_results':campaign_results(read('madison-results.json'))}
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--check',action='store_true');a=p.parse_args()
    got=run()
    if a.check and got!=read('expected.json'):raise SystemExit('Fixture output differs from expected')
    print(json.dumps(got,indent=2))

