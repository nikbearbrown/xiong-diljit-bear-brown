# Madison campaign results audit

> Public work-sample fixture. Xiong and the internship are fictional. This independently implemented example is inspired by a real project; it is not an upstream contribution or production result.

## What the sample does

Compare two synthetic campaign arms using conversions divided by eligible visits. Show 12/100 and 18/120, and leave the rate unknown for a third arm with no denominator. Do not infer a causal lift from the comparison.

## Evidence and reproduction

- [Upstream workflow](https://github.com/nikbearbrown/madison/blob/main/skills/madison/references/workflows.md#write-a-results-report)
- [Synthetic inputs](work-samples/madison-results.json) · [Expected outputs](work-samples/expected.json) · [Test cases](../tests/test_internship_samples.py)
- From the repository root: `python3 scripts/internship_samples.py --check`.
