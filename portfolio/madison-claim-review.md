# Madison-inspired claim review ledger

> Fictional Humanitarians AI internship work sample. Madison is real; Xiong did not intern or ship this to Madison. The pilot and brand claims are synthetic.

**Source workflow:** [Madison: Check copy claims](https://github.com/nikbearbrown/madison/blob/main/skills/madison/references/workflows.md#check-claims). Madison keeps the claim, its source, and the owner’s approval separate.

**Problem:** Before publishing a landing page, can a reviewer tell which statements are supported by a particular study and which overreach?

**Worked example:** The [four-claim fixture](work-samples/madison-claims.json) distinguishes a narrow supported count, a claim that generalizes from the sample to everyone, an unsupported conversion lift, and a count that disagrees with the sample. The tool returns one supported, one narrow, one remove, and one correct recommendation, with the evidence locator where available.

**Human checks:** Decide whether the evidence is appropriate for the audience, confirm its scope and permission, review wording, and sign off. The script compares structured evidence fields. It does not verify arbitrary marketing prose or publish anything.

**Run it:** `python3 scripts/internship_samples.py --check`. See [expected results](work-samples/expected.json) and [tests](../tests/test_internship_samples.py).

