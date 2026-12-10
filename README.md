# Xiong Diljit Bear Brown · Job Search Demo

[Browse the complete entry map](dictionary/README.md) · [Reuse this tracker template](dictionary/reuse-template.md)

> Fictional demonstration. All records on this page are synthetic.

Xiong Diljit Bear Brown is a made-up job seeker. This is a public example of an **AI Jobs tracker**, not a real résumé, a live board, or anyone’s application history.

Xiong wants to become an applied AI engineer who can explain how AI works, design interfaces for inspecting it, and measure how it changes people’s work. Model evaluation is the first-choice path. The tracker separates the kinds of work Xiong wants, the organizations that offer it, individual job postings, and what happened after applying.

| Start here | What you can inspect |
| --- | --- |
| [Fictional résumé](resume/README.md) · [Portfolio](portfolio/README.md) | Background, project evidence, and what Xiong still needs to demonstrate |
| [Organizations](organizations/README.md) | Who does the work, and where they recruit |
| [Occupations](occupations/README.md) · [Roles](roles/README.md) | A broad career versus a specific kind of work |
| [Job postings](jobs/README.md) | Individual requisitions, evidence and next steps |
| [PhD paths](phd/README.md) | Graduate study, separate from paid employment |
| [Courses](courses/README.md) · [Gap analysis](gap-analysis/README.md) | What Xiong can already show and what to practice next |
| [Applications](applications/README.md) | An interview after silence, a rejection, and a saved job with no application |

## Watch it run

The [Daily fictional refresh](https://github.com/nikbearbrown/xiong-diljit-bear-brown/actions/workflows/demo-refresh.yml) replays an invented feed once a day and on demand. Open a run summary to see simulated new listings, explicit closures, unverified listings, and application stages. Run artifacts include a readable digest and JSON report. No tokens, live job boards, application submissions, or outbound notifications are needed.

Try the same thing locally:

```sh
python3 -m unittest discover -s tests -v
python3 scripts/refresh.py --scenario-day 2 --output out
```

Read the [generated example](examples/daily-digest.md), [scenario inputs](fixtures/scenario.json), or [fictional application events](applications/history.example.json). For a real search, use the [AI Jobs skill](https://github.com/nikbearbrown/ai-jobs/blob/main/skills/personal-job-search/SKILL.md) and its [private tracker template](https://github.com/nikbearbrown/ai-jobs/blob/main/docs/private-tracker-template.md). Keep real résumés, outcomes and authorization details out of public repos.
