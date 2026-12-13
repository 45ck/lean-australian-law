# Publication dates for all 159 NSW website triggers

The [ledger](observations.tsv) links every clause that the [extractor](../starts/extract.py) classed as a NSW website publication trigger to a dated source. Publication precedes the captured version date in **76 of 159** cases. Using the version date as the trigger would change those 76 results. Ten event days agree with the [earlier PDF investigation](../dates/official.json). These observations establish an input to a conditional rule. They cannot establish the validity, current operation or application of an instrument.

## Evidence

Each tab-separated row gives the compact identifier, day, evidence type and URL. We checked these sources on 14 December 2026 Sydney time. LW means the NSW legislation website. For historical sources use the date attached to the LW notice, even when the document carrying the notice was issued later.

| Evidence type | Count | What identifies the observation |
| --- | ---: | --- |
| footer | 136 | As-made PDF publication label with year and number |
| header | 2 | As-made 2010 PDF with the number and LW date printed separately |
| record | 6 | Parliamentary paper with the instrument year, number and LW date |
| title | 5 | Parliamentary LW entry matched by title and year. The row lacks a number. |
| history | 2 | NSW legislation history entry with original publication or notification date |
| table | 2 | NSW historical in-force table with title, number and LW date |
| water | 3 | NSW published water instrument or history with LW date |
| gazette | 1 | Weekly notice of online publication |
| copy | 1 | IPART copy of the as-made instrument |
| legacy | 1 | Older NSW legislation link with a published LW date |

The [2013 Gazette, issue 42, p 1](https://gazette.nsw.gov.au/gazette/2013/4/2013-42.pdf#page=1) reports 28 March 2013 for 2013-128. The Gazette was issued on 5 April. The [later version, p 1](https://legislation.nsw.gov.au/view/whole/pdf/inforce/2025-05-21/sl-2013-0128#page=1) records the former title, Workers Compensation (Weekly Payments Indexation) Order 2013. This distinguishes the original from its later amendments. For the five title matches, review the exact entries before relying on instrument identity.

## Replay

From the root with Python 3.11 or later, run

```sh
python3 -m publication.days
python3 -m publication.days --id sl-2013-0128
python3 -m unittest publication.test_days -v
python3 -m publication.days --records publication/.cache --fetch
```

The first three commands work offline. The fourth uses curl to retrieve missing Parliament and Gazette records. Reuse the cache without the fetch flag. We inspected the 12 cited pages and rechecked all [12 full response fingerprints](records.json) locally. We read the other 147 observations through indexed official content. The [ledger digest](coverage.json) binds those transcriptions, without verifying full PDF bytes. Dates on search results and version menus were excluded.

To compare 138 as-made documents with local copies, put the PDFs in a separate directory, named by compact key such as sl-2021-0292.pdf. Run `python3 -m publication.days --pdfs local/as-made` with Poppler. This optional reader was tested on synthetic labels. Direct access to the legislation host was blocked, so we could not replay those complete files. Removing the instrument-number binding caused test_different_amendment to accept another instrument's date. The restored check passed all eight tests.

Source metadata © State of New South Wales, NSW Parliamentary Counsel's Office, Parliament of NSW and IPART. Only observations and source locators are distributed.
