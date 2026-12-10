# Mycroft control-evidence readiness checker

> Public work-sample fixture. Xiong and the internship are fictional. This independently implemented example is inspired by a real project; it is not an upstream contribution or production result.

## What the sample does

Check three synthetic controls for reporting period, reviewer identity and independent review. The expected results are one ready for review and two blocked. A reviewer still decides whether evidence is adequate.

## Evidence and reproduction

- [Upstream workflow](https://github.com/nikbearbrown/Mycroft/blob/main/chapters/11-control-evidence-completeness-checker.md)
- [Synthetic inputs](work-samples/mycroft-controls.json) · [Expected outputs](work-samples/expected.json) · [Test cases](../tests/test_internship_samples.py)
- From the repository root: `python3 scripts/internship_samples.py --check`.
