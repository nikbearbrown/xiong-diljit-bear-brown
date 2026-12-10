# Mycroft accounts-payable aging workbench

> Public work-sample fixture. Xiong and the internship are fictional. This independently implemented example is inspired by a real project; it is not an upstream contribution or production result.

## What the sample does

Bucket four synthetic invoices from an explicit as-of date; surface one same-vendor, same-amount pair within seven days. A reviewer decides whether the pair is truly a duplicate. Nothing sends a message or changes a payment.

## Evidence and reproduction

- [Upstream workflow](https://github.com/nikbearbrown/Mycroft/blob/main/chapters/12-ap-ar-exception-and-aging-workbench.md)
- [Synthetic inputs](work-samples/mycroft-aging.json) · [Expected outputs](work-samples/expected.json) · [Test cases](../tests/test_internship_samples.py)
- From the repository root: `python3 scripts/internship_samples.py --check`.
