"""Find title-based leads on already approved feeds; never modify the watchlist."""
import re
from urllib.parse import urlsplit, urlunsplit

ROLE_RULES = {
    'ai-evaluations-engineer': (r'\b(?:evals?|evaluations?|benchmarking)\b',),
    'model-quality-and-performance-engineer': (r'\b(?:model quality|model performance|inference optimization|post.training)\b',),
    'human-ai-interface-engineer': (r'\b(?:human.ai|ai.native|ai interface|human.computer interaction)\b',),
    'ai-observability-frontend-engineer': (r'\b(?:observability|tracing)\b', r'\b(?:frontend|front.end|ui|ux|full.stack)\b'),
    'ai-evaluation-data-analyst': (r'\b(?:data analyst|evaluation analyst|annotation|labeling)\b',),
    'responsible-ai-specialist': (r'\b(?:responsible ai|ai safety|ai governance|model safety|interpretability)\b',),
    'financial-analyst': (r'\b(?:financial analyst|finance analytics|fp&a)\b',),
    'marketing-analytics-specialist': (r'\b(?:marketing analyst|marketing analytics|campaign analytics)\b',),
}
PRIORITIES = {'primary': 0, 'adjacent': 1, 'explore': 2}


def text(value, limit=220):
    return ' '.join(value.split())[:limit] if isinstance(value, str) else ''


def identity(provider, url, posting):
    if provider == 'greenhouse':
        value = str(posting.get('id', ''))
        return value if re.fullmatch(r'[0-9]+', value) else ''
    if not isinstance(url, str):
        return ''
    value = urlsplit(url).path.rstrip('/').split('/')[-1]
    return value if re.fullmatch(r'[a-zA-Z0-9-]{1,100}', value) else ''


def discover(rows, boards, intent, now, boardsource, exact_url, limit=20):
    approved = {}
    known = set()
    config = {'role_ids': [r['role_id'] for r in intent.get('target_roles', []) if r['role_id'] in ROLE_RULES],
              'locations': intent.get('geography', {}).get('locations', []),
              'primary_country': intent.get('geography', {}).get('primary_country'),
              'open_to_remote': intent.get('geography', {}).get('open_to_remote'),
              'other_us_locations': intent.get('geography', {}).get('other_us_locations')}
    for row in rows:
        key = (row['provider'], row['board'])
        approved.setdefault(key, row['organization'])
        known.add((*key, row['source_id']))
    active = [r for r in intent.get('target_roles', []) if r['role_id'] in ROLE_RULES]
    cities = [re.escape(loc.split(',')[0].strip()) for loc in config['locations'] if loc.split(',')[0].strip()]
    picked, board_reports = [], []
    for (provider, board), organization in sorted(approved.items()):
        source = boardsource(provider, board)
        current = boards[source]
        report = {'organization': organization, 'feed_url': source, 'status': 'readable' if current is not None else 'source_unavailable',
                  'listings_returned': len(current) if current is not None else None,
                  'candidate_count': 0 if current is not None else None}
        board_reports.append(report)
        if current is None:
            continue
        found = {}
        seen = set()
        for posting in current:
            original = posting.get('absolute_url') or posting.get('jobUrl')
            try:
                job_id = identity(provider, original, posting)
                parsed = urlsplit(original) if isinstance(original, str) else None
            except ValueError:
                continue
            key = (provider, board, job_id)
            if not job_id or key in known or posting.get('isListed') is False:
                continue
            # Exactly the employer's ATS job, with no redirects, query tracking or arbitrary markup.
            canonical = urlunsplit((parsed.scheme, parsed.netloc, parsed.path, '', '')) if parsed else ''
            if not exact_url({'provider': provider, 'board': board, 'source_id': job_id}, canonical):
                continue
            if job_id in seen:
                found.pop(job_id, None)
                continue
            seen.add(job_id)
            title = text(posting.get('title'))
            loc = posting.get('location')
            loc = text(loc.get('name') if isinstance(loc, dict) else loc)
            hits = [{'role_id': r['role_id'], 'priority': r['priority']} for r in active
                    if all(re.search(pat, title, re.I) for pat in ROLE_RULES[r['role_id']])]
            if not hits:
                continue
            is_local = any(re.search(r'\b' + city + r'\b', loc, re.I) for city in cities)
            is_remote = posting.get('isRemote') is True or bool(re.search(r'\bremote\b', loc, re.I))
            geo = ('preferred_city_mentioned' if is_local else 'remote_mentioned_scope_unverified'
                   if is_remote and config['open_to_remote'] else 'location_needs_review' if loc else 'location_unknown')
            found[job_id] = {'provider': provider, 'board': board, 'source_id': job_id,
                             'organization': organization, 'title': title, 'location': loc or None,
                             'geography_observation': geo, 'matched_roles': hits, 'feed_url': source,
                             'official_posting_url': canonical, 'review_status': 'unreviewed_title_match',
                             'eligibility': None, 'requirements': None}
        report['candidate_count'] = len(found)
        picked.extend(found.values())
    rank_geo = {'preferred_city_mentioned': 0, 'remote_mentioned_scope_unverified': 1}
    picked.sort(key=lambda c: (min(PRIORITIES.get(r['priority'], 9) for r in c['matched_roles']),
                               rank_geo.get(c['geography_observation'], 2), c['organization'], c['title'], c['source_id']))
    return {'observed_at_utc': now, 'fictional_applicant': True, 'basis': 'title_only',
            'search_scope': config, 'boards': board_reports, 'candidate_count': len(picked),
            'limit': limit, 'candidates': picked[:limit]}


def discovery_digest(report):
    def safe(value):
        return re.sub(r'([\\\\`*_[\]<>|!])', r'\\\1', str(value or 'unknown')).replace('@', '@&#8203;')
    lines = ['# Daily discovery · fictional Xiong', '',
             f"Observed {report['observed_at_utc']}. Found {report['candidate_count']} unreviewed title matches "
             f"on {sum(b['status'] == 'readable' for b in report['boards'])} readable approved boards; "
             f"showing {len(report['candidates'])}.", '',
             'These are dated feed observations, not requirements or eligibility assessments. '
             'Locations need confirmation; remote does not establish remote eligibility.',
             'Unavailable feeds do not establish zero openings. Candidates are not added to the reviewed watchlist.', '',
             '| Board | State | Feed rows | Candidate matches |',
             '| --- | --- | ---: | ---: |']
    for row in report['boards']:
        n = row['listings_returned'] if row['listings_returned'] is not None else 'unknown'
        c = row['candidate_count'] if row['candidate_count'] is not None else 'unknown'
        lines.append(f"| [{safe(row['organization'])}]({row['feed_url']}) | {row['status']} | {n} | {c} |")
    lines += ['', '| Employer | Exact listing | Advertised location | Title-based role signals |', '| --- | --- | --- | --- |']
    for row in report['candidates']:
        roles = ', '.join(safe(r['role_id']) for r in row['matched_roles'])
        lines.append(f"| {safe(row['organization'])} | [Listing]({row['official_posting_url']}) — {safe(row['title'])} "
                     f"| {safe(row['location'])} | {roles} |")
    return '\n'.join(lines) + '\n'
