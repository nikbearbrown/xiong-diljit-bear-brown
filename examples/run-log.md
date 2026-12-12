# Tutorial run log: fictional résumé against real postings

Three consecutive, independent invocations of the [public board runner](../scripts/check_live.py) requested the same four public feeds. The fictional CV and profile were processed locally. No employer was messaged and no application was submitted.

| Run | Started (UTC) | Readable boards | Exact postings listed | Changed | Not found | Source unavailable |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 1 | 2026-12-12 19:32:36 | 4/4 | 6/6 | 0 | 0 | 0 |
| 2 | 2026-12-12 19:32:39 | 4/4 | 6/6 | 0 | 0 | 0 |
| 3 | 2026-12-12 19:32:42 | 4/4 | 6/6 | 0 | 0 | 0 |

The third run is preserved as the [human-readable digest](live-digest.md) and [structured JSON](live-report.json). The run checked [six exact postings](../jobs/README.md) from Glean, Anthropic, Ai2, and LangChain. This establishes repeatability over a short interval, not continued availability or a count of all jobs that fit. Recheck before acting.
