# Xiong Diljit Bear Brown · Fictional résumé, real employers

> The candidate and portfolio are fictional. Linked postings and organizations are real public sources.

Xiong is an invented early-career applied AI engineer. This public test compares a fictional résumé and portfolio with real employer postings without sending either to the employer or applying.

- [Read the match report](examples/live-digest.md) · [Machine-readable report](examples/live-report.json)
- [Real job pages](jobs/README.md) · [Real organizations](organizations/README.md) · [Career and dictionary entries](dictionary/README.md)
- [Fictional résumé](resume/README.md) · [Portfolio](portfolio/README.md) · [Search goals](profile/README.md) · [Gap analysis](gap-analysis/README.md) · [Private tracker reuse guide](dictionary/reuse-template.md)

The [scheduled read-only check](https://github.com/nikbearbrown/xiong-diljit-bear-brown/actions/workflows/demo-refresh.yml) rechecks the selected official board listings and produces a dated artifact. It does not scrape logins, contact employers, send notifications, or automatically add employers or infer closure from absence.

\`\`\`sh
python3 -m unittest discover -s tests -v
python3 scripts/check_live.py --output out
\`\`\`

The [retired synthetic board demonstration](https://github.com/nikbearbrown/xiong-diljit-bear-brown/tree/8f600317f085158409ef8093e8a48a61724729e2) is available in Git history for reference only. Synthetic input files remaining on main are isolated under tests for unit testing and are not used by the live run.

## Browse tracker profiles

- [Organizations](organizations/README.md), grouped by organization type.
- [Occupations](occupations/README.md), with narrower roles nested inside.
