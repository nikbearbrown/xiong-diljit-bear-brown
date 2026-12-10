"""Deterministic work sample checks; no production imports or AI calls."""
import argparse,json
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
def run():
    a=read('mycroft-reconciliation.json');b=read('madison-claims.json')
    return {'synthetic':True,'mycroft':reconciliation(a['subledger'],a['ledger']),
        'madison':claim_review(b['claims'],b['evidence'])}
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--check',action='store_true');a=p.parse_args()
    got=run()
    if a.check and got!=read('expected.json'):raise SystemExit('Fixture output differs from expected')
    print(json.dumps(got,indent=2))

