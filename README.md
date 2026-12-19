# Xiong Diljit Bear Brown · Fictional résumé, real employers

> The candidate, work history, and portfolio are fictional. The organizations and employer postings are real public sources. This is the AI Jobs worked example, not an applicant record. Do not put a real résumé, work-authorization document, or application history in this public repo.

## Getting started

1. **Check the CV:** Read the [fictional résumé](cv/README.md) and open [`cv/resume.json`](cv/resume.json). The CV is a record of education, work history, and what the portfolio demonstrates. For your own search, import your résumé into a **private** workspace and verify the converted JSON before using it. Record only documented work authorization; do not infer it from a degree or location.
2. **Set your targets separately:** Open [`profile/profile.json`](profile/profile.json) to see Xiong’s priorities, geography, and research interests. In your private tracker, describe your target organizations, occupations, and roles to your assistant or edit your profile JSON yourself. These are goals, not CV evidence.
3. **Compare against real postings:** Start with [the real job pages](jobs/README.md). Every page links to the exact employer posting, not just the employer’s careers home page. Then read the [worked gap analysis](gap-analysis/README.md): employer requirement → work evidence → missing or unshown capability → a concrete way to test it. A proposed project is not evidence that a gap has closed.
4. **Run the example yourself:** From the repository root, run the tests and recheck the real public postings:

   ```sh
   python3 -m unittest discover -s tests -v
   python3 scripts/check_live.py --output out
   ```

   No package installation is required. Read `out/live-digest.md` for the summary and `out/live-report.json` for the structured observations. Compare with the [published example run](examples/live-digest.md), its [JSON](examples/live-report.json), and the [run log](examples/run-log.md).

### What the live run does

The [Python runner](scripts/check_live.py) checks whether six previously reviewed public postings are still listed on four employer feeds. It compares previously reviewed requirements with the fictional CV and uses the profile to label target priority. It also scans those same four approved public feeds for previously unreviewed titles that match rules tied to the fictional profile. Dated `out/discovery-YYYY-MM-DD.{json,md}` files preserve the search scope, per-board outcome, and a maximum of 20 leads, separate from the reviewed watchlist. These title-based leads do not establish eligibility, requirements, or location fit. The runner does not search every employer, reinterpret changed descriptions, or infer closure from absence. For broader discovery and a private candidate workflow, see the [AI Jobs skill](https://github.com/nikbearbrown/ai-jobs) and [private tracker reuse guide](dictionary/reuse-template.md).

The [scheduled GitHub check](https://github.com/nikbearbrown/xiong-diljit-bear-brown/actions/workflows/demo-refresh.yml) produces a dated artifact. The CV and target profile stay local to the runner. The only network requests are read-only to the public boards; no employer is messaged, no application is submitted, and no notification is sent.

## Browse tracker profiles

- [Organizations](organizations/README.md), grouped by type, including companies, nonprofits, and universities.
- [Occupations](occupations/README.md), with narrower roles nested under their parent occupation.
- [Career and dictionary entries](dictionary/README.md), [portfolio](portfolio/README.md), [PhD exploration](phd/README.md), and [application-history boundary](applications/README.md).

The [retired synthetic board demonstration](https://github.com/nikbearbrown/xiong-diljit-bear-brown/tree/8f600317f085158409ef8093e8a48a61724729e2) is available in Git history for reference only. Synthetic fixtures are used for offline tests and are not input to the live run.
