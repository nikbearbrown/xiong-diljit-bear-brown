"""Compare fictional work evidence locally, then recheck public employer feeds."""

import argparse
from collections import Counter
import datetime
import json
import pathlib
import re
import urllib.parse
import urllib.request

if __package__:
    from .discover_daily import discover, discovery_digest
else:
    from discover_daily import discover, discovery_digest

ROOT = pathlib.Path(__file__).resolve().parents[1]
REPO = 'https://github.com/nikbearbrown/xiong-diljit-bear-brown/blob/main/'
CV_PATH = 'cv/resume.json'
PROFILE_PATH = 'profile/profile.json'
STATUS_LABELS = {
    'listed_at_check': 'Listed at check',
    'changed_review_required': 'Changed; review required',
    'not_listed_unverified': 'Not found on readable feed; status unverified',
    'source_unavailable': 'Source unavailable; status unknown',
}


def load(name):
    return json.loads((ROOT / name).read_text(encoding='utf-8'))


def boardsource(provider, board):
    if not re.fullmatch(r'[a-zA-Z0-9][a-zA-Z0-9-]*', board):
        raise ValueError('Invalid board')
    if provider == 'greenhouse':
        return f'https://boards-api.greenhouse.io/v1/boards/{board}/jobs'
    if provider == 'ashby':
        return f'https://api.ashbyhq.com/posting-api/job-board/{board}'
    raise ValueError('Unknown provider')


def fetch(url):
    request = urllib.request.Request(url, headers={
        'User-Agent': 'XiongPublicDemo/1.1 (read-only public job feed)',
    })
    with urllib.request.urlopen(request, timeout=12) as response:
        body = json.loads(response.read())
    if (not isinstance(body, dict) or not isinstance(body.get('jobs'), list)
            or not all(isinstance(item, dict) for item in body['jobs'])):
        raise ValueError('Unrecognized provider response')
    return body['jobs']


def exact_url(row, url):
    if not isinstance(url, str):
        return False
    parsed = urllib.parse.urlparse(url)
    if row['provider'] == 'greenhouse':
        hosts = {'job-boards.greenhouse.io', 'boards.greenhouse.io'}
        path = f"/{row['board']}/jobs/{row['source_id']}"
    elif row['provider'] == 'ashby':
        hosts = {'jobs.ashbyhq.com'}
        path = f"/{row['board']}/{row['source_id']}"
    else:
        return False
    return parsed.scheme == 'https' and parsed.netloc in hosts and parsed.path.rstrip('/') == path


def observe(row, board):
    if board is None:
        return 'source_unavailable', None, None
    hits = []
    for posting in board:
        url = posting.get('absolute_url') or posting.get('jobUrl') or ''
        if row['provider'] == 'greenhouse':
            ident = str(posting.get('id', ''))
        elif isinstance(url, str):
            ident = urllib.parse.urlparse(url).path.rstrip('/').split('/')[-1]
        else:
            ident = ''
        if ident == row['source_id'] and posting.get('isListed') is not False:
            hits.append((url, posting))
    if not hits:
        return 'not_listed_unverified', None, None
    if len(hits) != 1:
        return 'source_unavailable', None, None
    url, posting = hits[0]
    if not exact_url(row, url) or not isinstance(posting.get('title'), str):
        return 'source_unavailable', None, None
    revision = posting.get('updated_at') or posting.get('publishedAt')
    if posting['title'].strip() != row['title']:
        return 'changed_review_required', url, revision
    return 'listed_at_check', url, revision


def evaluate(cv, rows, reader=fetch, intent=None, requirements_reviewed_on=None):
    if cv.get('fictional') is not True or (intent is not None and intent.get('fictional') is not True):
        raise ValueError('The public demo accepts only fictional CV and profile inputs')
    if any(k in cv for k in ('role_targets', 'target_roles', 'research_question',
                             'research_interests', 'doctoral_paths', 'geography')):
        raise ValueError('Career intent belongs in profile/profile.json')
    priorities = {x['role_id']: x['priority'] for x in (intent or {}).get('target_roles', [])}
    evidence = {}
    for item in cv['evidence']:
        for skill in item['skills']:
            evidence.setdefault(skill, []).append(item['path'])
    now = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds')
    boards = {}
    results = []
    for row in rows:
        if not exact_url(row, row.get('reviewed_posting_url')):
            raise ValueError(f"Missing exact reviewed posting URL for {row['id']}")
        url = boardsource(row['provider'], row['board'])
        if url not in boards:
            try:
                boards[url] = reader(url)
            except (OSError, ValueError):
                boards[url] = None
        state, job_url, revision = observe(row, boards[url])
        results.append({
            **row,
            'observed_at_utc': now,
            'feed_url': url,
            'posting_status': state,
            'official_posting_url': job_url,
            'provider_revision': revision,
            'target_priority': priorities.get(row['related_role'], 'related_path'),
            'portfolio_signals': {tag: evidence[tag] for tag in row['tags'] if tag in evidence},
            'unshown_tags': [tag for tag in row['tags'] if tag not in evidence],
            'application_status': 'not_applied',
        })
    counts = Counter(x['posting_status'] for x in results)
    return {
        'fictional_applicant': True,
        'real_employer_feeds': True,
        'observed_at_utc': now,
        'requirements_reviewed_on': requirements_reviewed_on,
        'checked_postings': len(rows),
        'checked_boards': len(boards),
        'readable_boards': sum(board is not None for board in boards.values()),
        'status_counts': {state: counts[state] for state in STATUS_LABELS},
        'results': results,
        'discovery': discover(rows, boards, intent or {}, now, boardsource, exact_url),
    }


def digest(result):
    counts = result['status_counts']
    lines = [
        '# Fictional résumé × real employers', '',
        f"Checked {result['observed_at_utc']}. No applications were submitted.", '',
        f"**Result:** {counts['listed_at_check']} of {result['checked_postings']} known postings "
        f"listed across {result['readable_boards']} readable public feeds "
        f"({result['checked_boards']} attempted). "
        f"Changed: {counts['changed_review_required']}; "
        f"not found: {counts['not_listed_unverified']}; "
        f"source unavailable: {counts['source_unavailable']}.", '',
        '| Organization | Exact employer posting | Location | Board observation | Profile priority / assessment |',
        '| --- | --- | --- | --- | --- |',
    ]
    for row in result['results']:
        url = row['official_posting_url'] or row['reviewed_posting_url']
        title = f"[{row['title']}]({url})"
        if not row['official_posting_url']:
            title += ' (previously reviewed link)'
        location = row['location'].replace('|', ' / ')
        priority = row['target_priority'].replace('_', ' ')
        lines.append(
            f"| {row['organization']} | {title} | {location} | "
            f"{STATUS_LABELS[row['posting_status']]} | {priority} / {row['triage']} |"
        )
    reviewed = result['requirements_reviewed_on'] or 'unknown'
    lines += [
        '',
        '**Read this correctly:** A missing listing or unreadable feed does not establish closure. '
        f"Employer requirements were last reviewed on {reviewed}; this check does not establish "
        'that the requirements are unchanged. The portfolio is fictional. '
        'No sponsorship or eligibility claims.', '',
        f'For a concrete plan, see the [worked gap analysis]({REPO}gap-analysis/README.md).',
        '', '## Evidence and gaps', '',
    ]
    for row in result['results']:
        signals = ', '.join(
            f"{tag}: " + ', '.join(f"[sample {i}]({REPO}{path})" for i, path in enumerate(paths, 1))
            for tag, paths in row['portfolio_signals'].items()
        )
        lines += [
            f"### {row['organization']} · {row['title']}", '',
            row['employer_signal'], '',
            '- Fictional portfolio overlap: ' + (signals or 'none shown'),
            '- Gaps to review: ' + '; '.join(row['gaps']),
            f"- [Job evidence page]({REPO}jobs/{row['id']}.md) · "
            f"[Employer feed]({row['feed_url']}) · posting ID {row['source_id']}.", '',
        ]
    return '\n'.join(lines) + '\n'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=pathlib.Path, default=ROOT / 'out')
    args = parser.parse_args()
    watchlist = load('jobs/official-watchlist.json')
    result = evaluate(load(CV_PATH), watchlist['postings'], intent=load(PROFILE_PATH),
                      requirements_reviewed_on=watchlist['reviewed_on'])
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / 'live-report.json').write_text(
        json.dumps(result, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
    (args.output / 'live-digest.md').write_text(digest(result), encoding='utf-8')
    discovery = result['discovery']
    day = discovery['observed_at_utc'][:10]
    (args.output / f'discovery-{day}.json').write_text(
        json.dumps(discovery, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
    (args.output / f'discovery-{day}.md').write_text(discovery_digest(discovery), encoding='utf-8')
    outcomes = ', '.join(f'{state}={count}' for state, count in result['status_counts'].items())
    print(f"{result['observed_at_utc']}: Checked {result['checked_postings']} postings on "
          f"{result['checked_boards']} boards ({result['readable_boards']} readable); {outcomes}")


if __name__ == '__main__':
    main()
