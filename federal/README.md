# Federal Register observations

The [registration ledger](registrations.tsv) covers all **2,020** historical records for which the [commencement extractor](../starts/extract.py) selected registration day or the following day. It supplies a date for the underlying title. It does not determine whether the extracted clause applies to a particular provision, amendment or person.

* 1,977 register IDs already identify an as-made title. For the remaining 43, the reader joins the compilation's register ID to its title ID using the official Versions endpoint. It then reads that title's asMadeRegisteredAt field. The date of the compilation itself would answer a different question.
* The ledger's ordinal is zero-based in the [Lean catalogue](../LexAustralis/Catalogue.lean). The date preserves the day in the published API field without shifting it to another time zone. All 2,020 titles have dates. Making day and registration day differ in 1,848 records.
* For instance, compilation F2006C00182 points to F2005L03858. The title's registration date is 1 December 2005. The compilation was registered on 19 April 2006. A deliberate defect returning the compilation key instead of the title key failed test_original. The restored reader passed all five tests.

## Separate current totals

Between 10:30:18 and 10:30:46 Sydney time on 14 December 2026, the API returned the following counts of titles with isInForce true. These are three successive observations. A later request can produce different results. The counts say nothing about the current force of a specific section or the completeness of the historical extracts.

| Register collection | Title count |
| --- | ---: |
| Act | 4,799 |
| LegislativeInstrument | 24,175 |
| NotifiableInstrument | 3,605 |

## Reproduce

Run from the root with Python 3.11 or later. The first two commands use only the committed data. The third needs curl and retrieves missing inputs with a delay between requests. A fresh directory preserves previous observations.

```sh
python3 -m unittest discover -s federal -v
python3 federal/verify.py
python3 federal/verify.py --cache federal/.cache --fetch
python3 federal/verify.py --cache federal/.cache
```

[The reader](verify.py) requests 15 bounded title batches, one compilation lookup, one linked title batch and three count responses. [The receipt](register.json) binds query URLs and source responses by SHA-256. It also records the API response times in UTC for the three totals. Offline source replay needs those exact responses and headers. A live refresh reports changes to source fingerprints or counts separately and rejects a different registration ledger. Review all changes before using the record option to replace the receipt.

Source © Commonwealth of Australia, Office of Parliamentary Counsel, [Federal Register of Legislation](https://www.legislation.gov.au/help-and-resources/using-the-legislation-register/data-share-and-reuse), [public schema](https://api.prod.legislation.gov.au/swagger/v1/swagger.json), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). This independent project selects dates, joins IDs and reports counts.
