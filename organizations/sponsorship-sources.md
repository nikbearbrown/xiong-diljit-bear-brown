# How to read the sponsorship evidence

> This is a reference page for a fictional tracker.

Sources checked December 10, 2026. Employer records are not estimates of a candidate’s eligibility.

- **DOL:** [FY2026 Q4 LCA disclosure](https://www.dol.gov/media/LCA_Disclosure_Data_FY2026_Q4.xlsx), SHA-256 `525a090def156e650a33797dde22bcb2307f51bf6b1b46a52ef84cb01af67c03`. Filter `VISA_CLASS` to `H-1B`; count source rows under each exact normalized `EMPLOYER_NAME` (case and surrounding whitespace only) and `CASE_STATUS`. The profile states the matched filer explicitly. The workbook is a scoped snapshot, not all-time sponsorship history. Include Certified - Withdrawn separately from Certified. Do not count H-1B1 or E-3. Case records are not counts of workers or visas. Search `JOB_TITLE` and `SOC_CODE` separately before associating any filing with a role.
- **USCIS:** [Employer Data Hub method](https://www.uscis.gov/tools/reports-and-studies/h-1b-employer-data-hub/understanding-our-h-1b-employer-data-hub) and [annual workbook archive](https://www.uscis.gov/archive/h-1b-employer-data-hub-files). First decisions on petitions are separated into initial and continuing employment. Anthropic’s published DBA variants in the checked rows share the same tax-ID suffix and San Francisco location. The specific historical years reported are not a complete series. Never sum DOL rows and USCIS decisions.
- **Recruiting policy:** Company-wide statements, historical employer records and specific requisition language are separate. An unmatched name means the evidence is unresolved, not that the organization has never sponsored. Do not assign university-wide numbers to subsidiaries, labs, or specific postings.
