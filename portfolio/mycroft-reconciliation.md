# Mycroft-inspired reconciliation review queue

> Fictional Humanitarians AI internship work sample. Mycroft is real; Xiong did not intern or ship this to Mycroft. All finance data below is synthetic.

**Source workflow:** [Mycroft: Subledger-to-GL Reconciliation Triage](https://github.com/nikbearbrown/Mycroft/blob/main/chapters/07-subledger-to-gl-reconciliation-triage.md). Mycroft separates finding an exception from deciding how to resolve it.

**Problem:** A neat summary can hide a missing entry or an incorrect amount. The reviewer needs to see the underlying rows and decide what the mismatch means.

**Worked example:** On the [synthetic fixture](work-samples/mycroft-reconciliation.json), account extracts for the same period total $600 and $480. The queue points to a $20 amount mismatch on I-02 and a $100 entry with no matching GL row on I-03. The $120 difference ties back to the two items. No item is treated as resolved.

**Human checks:** Confirm the sources and business context; determine whether each item is timing, error, or missing support; authorize any correction separately. The example stops on wrong period, duplicate IDs, or broken controls. It does not post entries, execute a production Mycroft recipe, or prove accounting competence.

**Run it:** `python3 scripts/internship_samples.py --check`. See [expected results](work-samples/expected.json) and [tests](../tests/test_internship_samples.py).

