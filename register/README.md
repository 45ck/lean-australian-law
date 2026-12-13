# NSW legislation indexed in December 2026

On 14 December 2026 (Sydney), the [NSW Government Legislation Twin](https://legislationtwin.dac.nsw.gov.au/) labelled its instrument data **12 December 2026**. Its three search menus agreed on [1,892 distinct instrument IDs](ids.txt) after excluding 7,075 gazette options. We compared exact instrument IDs with the [2,216 historical records](../inventory/FULL.md) after removing their version prefixes. An ID match establishes neither an edition match nor current legal force.

| Instrument | Twin | Historical | Both | Twin only | Historical only |
|---|---:|---:|---:|---:|---:|
| Act | 904 | 1,418 | 848 | 56 | 570 |
| Statutory instrument | 793 | 602 | 599 | 194 | 3 |
| Environmental planning instrument | 195 | 196 | 193 | 2 | 3 |
| Total | 1,892 | 2,216 | 1,640 | 252 | 576 |

The [Data Analytics Centre](https://data.nsw.gov.au/data-tools/nsw-legislation-twin) describes daily refreshes from NSW public Acts and statutory and environmental planning instruments. Its search lists do not supply the effective periods or individual version histories. Private Acts are outside the stated Act collection. We used only IDs and the stated update date from the [public menu data](https://legislationtwin.dac.nsw.gov.au/_dash-layout). We did not use generated summaries.

**There is a material discrepancy.** [Cut The Red Tape](https://cuttheredtape.au/data/) reported 882 Acts, 562 statutory instruments and 191 environmental planning instruments at 04:46 Sydney time on 12 December 2026. Its total of 1,635 is 257 lower than the Twin option count. The [aggregate series](https://cuttheredtape.au/data/nsw.json) gives no item IDs for this comparison. The two sources can differ in scope, date rules and timing. We cannot assign the gap to specific titles. The [official NSW legislation site](https://pco.nsw.gov.au/accessing-legislation.html) remains the authority. Direct requests for the Acts table and sitemap returned HTTP 403 from this workspace. The Twin is a discovery source.

## Assent is a separate observation

[Parliament's assented bills](https://www.parliament.nsw.gov.au/parliamentary-business/bills/assented-bills) gave 96 results for Act year 2024, 86 for 2025 and 76 for 2026 across ten pages. The [258-row file](assents.tsv) records Act ID, assent date and Parliament bill ID. All 37 Twin Act IDs bearing those years appear among the assents. The remaining 221 assent records have no Twin match. The lists serve different purposes. An amending Act can affect a provision in a different instrument. Do not infer commencement or repeal from either list.

For example, [Parliament records Act 75 of 2026](https://www.parliament.nsw.gov.au/parliamentary-business/bills/bill-details?billId=18949) as assented to on 26 November 2026. The program reports that event and leaves legal status unassessed.

[Bill text checks](RECENT.md) cover all 76 records with Act year 2026. They preserve two cases in which the first page lacked the usual passage heading.

## Reproduce

From the repository root, with Python 3.11 or later, run

```sh
python3 register/reconcile.py
python3 register/reconcile.py --id act-2026-075
python3 -m unittest discover -s register -v
```

The default run rebuilds the comparison from the committed lists and checks both fingerprints. [Snapshot](snapshot.json) records the source URLs, response byte lengths and SHA-256 hashes. With the original response bytes stored by input filename, `python3 register/reconcile.py --replay register/.cache` repeats the full parse and checks the receipts. The snapshot replay passed for the 12 source responses. A test that removes the final page failed when we disabled the pagination check. The same test passed with the check enabled.

To collect a new observation with curl available, run `python3 register/reconcile.py --capture register/.cache/new`. This downloads the public menu, the three fixed Act years and the external counts. Use a new directory each time. Compare the resulting files before adopting any change. Official web pages can change between requests, including their rendering dates and transient links. Exact byte hashes therefore need a retained local cache for repeatability. Extend the Act year list for later cohorts. No source pages are distributed here.

## Compare authoritative tables when available

Save the four official NSW HTML in-force tables for the same point in time under an ignored directory with filenames `pubactsif.html`, `pvtactsif.html`, `siif.html` and `epiif.html`. Record the date and source URLs with the saved copies. Run `python3 register/tables.py register/.cache/tables`. The parser recognises instrument links in the format used by the [OALC NSW reader](https://github.com/umarbutler/open-australian-legal-corpus-creator/blob/main/src/oalc_creator/scrapers/nsw_legislation.py). It checks family and source, deduplicates links, rejects empty inputs and reports unmatched IDs. It cannot verify the origin, common date or completeness of saved pages. This adapter has synthetic tests only. A changed official page format needs inspection.

## Attribution

Source observations from the NSW Data Analytics Centre and Parliament of New South Wales, © State of New South Wales. This independent comparison extracts identifiers and event dates. Aggregate figures from Cut The Red Tape, NSW series, 12 December 2026, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We calculated differences from its totals. See [OALC and mirror attribution](../inventory/FULL.md) for the historical inputs. Sourced from the New South Wales Legislation website through the Legislation Twin as observed 14 December 2026. For the latest information on New South Wales Government legislation please go to [https://www.legislation.nsw.gov.au](https://www.legislation.nsw.gov.au).

## Further checks

* [Drafting and transition terms in the 76 bill PDFs](OPERATIONS.md)
* [Admission Board rules and Resources Regulator Gazettes](AGENCY.md)
* [Reconstruction against two 2026 NSW editions](../amendments/new_south_wales/README.md)
* [Separate Lean records for 124 NSW source links](../whole/SUPPLEMENT.md)
* [Query the combined NSW index](../dates/README.md#check-individual-instruments-in-lean)
