"""Read public employer feeds; compare locally against the fictional profile."""
import argparse,datetime,json,pathlib,urllib.request,urllib.parse
ROOT=pathlib.Path(__file__).resolve().parents[1]
def load(name):return json.loads((ROOT/name).read_text())
def boardsource(provider,board):
    if not board.replace('-','').isalnum(): raise ValueError("Invalid board")
    if provider=='greenhouse':return f'https://boards-api.greenhouse.io/v1/boards/{board}/jobs'
    if provider=='ashby':return f'https://api.ashbyhq.com/posting-api/job-board/{board}'
    raise ValueError('Unknown provider')
def fetch(url):
    with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'XiongPublicDemo/1.0 (read-only public job feed)'}),timeout=12) as r:
        body=json.loads(r.read())
    if not isinstance(body.get('jobs'),list):raise ValueError('Unrecognized provider response')
    return body['jobs']
def observe(row,board):
    if board is None:return 'source_unavailable',None,None
    hits=[]
    for j in board:
        u=j.get('absolute_url') or j.get('jobUrl') or ''
        key=str(j.get('id','')) if row['provider']=='greenhouse' else urllib.parse.urlparse(u).path.strip('/').split('/')[-1]
        if key==row['source_id'] and j.get('isListed') is not False:hits.append((u,j))
    if len(hits)!=1:return 'not_listed_unverified',None,None
    u,j=hits[0]
    host=urllib.parse.urlparse(u)
    if host.scheme!='https' or host.netloc not in ('job-boards.greenhouse.io','boards.greenhouse.io','jobs.ashbyhq.com'):
        return 'source_unavailable',None,None
    if j['title'].strip()!=row['title']: return 'changed_review_required',u,j.get('updated_at') or j.get('publishedAt')
    return 'listed_at_check',u,j.get('updated_at') or j.get('publishedAt')
def evaluate(profile, rows, reader=fetch, intent=None):
    if profile.get('fictional') is not True: raise ValueError('Demo accepts only fictional profiles')
    if any(k in profile for k in ('role_targets','target_roles','research_question','research_interests','doctoral_paths','geography')): raise ValueError('Career intent belongs in profile/profile.json')
    priorities={x['role_id']:x['priority'] for x in (intent or {}).get('target_roles',[])}
    evidence={}
    for e in profile['evidence']:
        for t in e['skills']:evidence.setdefault(t,[]).append(e['path'])
    now=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds')
    boards={}; results=[]
    for row in rows:
        url=boardsource(row['provider'],row['board'])
        if url not in boards:
            try:boards[url]=reader(url)
            except (OSError,ValueError):boards[url]=None
        state,job_url,revision=observe(row,boards[url])
        results.append({**row,'observed_at_utc':now,'feed_url':url,'posting_status':state,'official_posting_url':job_url,
            'provider_revision':revision,'target_priority':priorities.get(row['related_role'],'related_path'),'portfolio_signals':{t:evidence[t] for t in row['tags'] if t in evidence},
            'unshown_tags':[t for t in row['tags'] if t not in evidence], 'application_status':'not_applied'})
    return {'fictional_applicant':True,'real_employer_feeds':True,'observed_at_utc':now,'checked_postings':len(rows),'checked_boards':len(boards),'results':results}
def digest(result):
    lines=['# Fictional résumé × real employers', '', 'Checked '+result['observed_at_utc']+'. No applications were submitted.','', '| Organization | Posting | Location | Board observation | Demo triage |','| --- | --- | --- | --- | --- |']
    for x in result['results']:
        title=x['title']; link=x['official_posting_url']; title=f'[{title}]({link})' if link else title
        location=x['location'].replace('|',' / ')
        lines.append(f"| {x['organization']} | {title} | {location} | {x['posting_status']} | {x['triage']} |")
    lines+=['','**Read this correctly:** tags describe fictional portfolio examples, not verified proficiency. A missing listing is unverified, not confirmed closed. Employer requirements are a dated editorial read; the recurring check confirms board presence, not unchanged requirements. No sponsorship or eligibility claims.','', '## Evidence and gaps','']
    for x in result['results']:
        lines += [f"### {x['organization']} · {x['title']}",'',x['employer_signal'],'','- Fictional portfolio overlap: '+(', '.join(x['portfolio_signals']) or 'none shown'),'- Gaps to review: '+'; '.join(x['gaps']),f"- [Employer feed]({x['feed_url']}) · requisition {x['source_id']}.",'']
    return '\n'.join(lines)+'\n'
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--output',type=pathlib.Path,default=ROOT/'out'); args=a.parse_args()
    result=evaluate(load('resume/resume.json'),load('jobs/official-watchlist.json')['postings'],intent=load('profile/profile.json'))
    args.output.mkdir(parents=True,exist_ok=True)
    (args.output/'live-report.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')
    (args.output/'live-digest.md').write_text(digest(result))
    print(f"Checked {result['checked_postings']} requisitions on {result['checked_boards']} boards; {sum(x['posting_status']=='listed_at_check' for x in result['results'])} listed")
