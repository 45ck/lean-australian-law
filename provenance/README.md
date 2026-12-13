# Can the collection date show that a rule was still in force?

**No.** The [Essential Services Proclamation 2022, clauses 2 and 6](https://legislation.nsw.gov.au/view/pdf/asmade/sl-2022-260#page=2) started on website publication, 30 May 2022. It specified 30 days subject to earlier revocation. The archive locator is 10 March 2025, **1,015 days** later. On either counting assumption below, the original period had elapsed. This result does not decide the effect of later instruments.

[Section 8(4)–(6) of the Essential Services Act 1988](https://legislation.nsw.gov.au/view/whole/pdf/inforce/2023-12-05/act-1988-041#page=7), in the historical version covering May 2022, addresses delayed commencement, the 30-day limit and subsequent variation or revocation. [Section 36(1) of the Interpretation Act 1987](https://legislation.nsw.gov.au/view/whole/pdf/inforce/2021-05-01/act-1987-015#page=31) illustrates exclusion of the first day. That link is an earlier edition. We leave the applicable counting rule open.

[Lean](Duration.lean) tests the original term conditional on a valid proclamation, its effective day and any revocation by the query day. The inclusive count ends on 28 June and the exclusive count on 29 June. An unsettled count returns unknown on 29 June unless revocation already excludes that day. The model does not decide validity, later amendments, intra-day timing or the existence of regulations.

[Python](check.py) enumerates all completions of unknown facts for 32 proposed terms, 35 query days, three counting choices and three revocation states. All 10,080 answers agreed. Five proof dependency audits passed. Treating missing revocation evidence as no revocation made test_missing_revocation incorrectly return Y and fail. Restoring the check passed all seven tests.

## How close is the stored text to the original?

The [receipt](evidence.json) binds five Gazette PDFs and compares eight as-made pagesets for which the earlier [source reader](../editions/README.md) returned every numbered line. Each comparison counts distinct overlapping windows of 12 lowercase ASCII alphanumeric tokens. Page furniture, clause numbers, line order and OCR errors can change the counts. Shared windows indicate overlap only.

* [Air Transport Order 2018, Gazette p 609](https://gazette.nsw.gov.au/gazette/2018/2/2018-18.pdf#page=4). The text from clause 1 through clause 5 matches the archived wording after collapsing whitespace. The publication layout and introductory material differ.
* [Essential Services Proclamation, both pages](https://legislation.nsw.gov.au/view/pdf/asmade/sl-2022-260#page=1). All 62 extracted lines agree after collapsing whitespace and correcting six missing clause numbers, an apostrophe, three stray marks and one misread letter in the archive. The edits were selected after reading both texts. This demonstrates a reproducible alignment and provides no independent prediction of the original.

Neither comparison identifies the exact PDF bytes returned to the collector. All 70 source dates remain unknown. See the [event ledger](../dates/README.md) and [licence and attribution](../inventory/FULL.md).

## Replay

Run the first two commands offline from the repository root. The third requires the [historical archive](../whole/README.md), curl and Poppler. Omit the fetch option for later runs. The last command also requires the original transient line samples described in the [edition procedure](../editions/README.md), with key, total and lines retained. Without them, the eight as-made source comparisons cannot be repeated directly. The archive replay still checks the corrected proclamation against its pinned digest.

```sh
python3 -m unittest provenance.test_check -v
python3 -m provenance.check
python3 -m provenance.check --books local/books --fetch
python3 -m provenance.check --books local/books --references editions/.cache
```

Source material © State of New South Wales. We publish derived measurements and fingerprints. Sourced from the New South Wales Legislation website at 10 March 2025 for the historical records. For the latest information on New South Wales Government legislation please go to [https://www.legislation.nsw.gov.au](https://www.legislation.nsw.gov.au).
