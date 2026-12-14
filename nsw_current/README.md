# NSW assent records across all listed years

The [Parliament of NSW listing](https://www.parliament.nsw.gov.au/parliamentary-business/bills/assented-bills) returned **12,275 distinct bill records** across 25 pages on 14 December 2026 Sydney time. We matched all 258 observations from the [2024–26 search](../register/README.md) on number, year, bill ID and date.

| Observation | Count |
| --- | ---: |
| Bills labelled Government / Private | 11,658 / 617 |
| No Act number in the listing | 1,421 |
| No assent day in the listing | 4,445 |
| Distinct Act year and number pairs | 10,762 |
| Pairs attached to multiple bills | 92 |
| Pairs attached to exactly one bill | 10,670 |
| Unique pairs outside the [previous 3,252-ID index](../statewide/README.md) | 9,569 |
| Combined candidate instrument keys across all years | 12,821 |

This is the union produced by this module. The later [inventory reconciliation](../nsw_inventory/README.md) adds 13 identifiers, giving a broader discovery union of 12,834. Neither count establishes statewide in-force coverage.

The new keys follow the archive's zero-padding convention. A unique parliamentary pair supplies a **candidate key**. It does not guarantee a matching legislation website identifier, particularly for early years. Bill types are Parliament's labels. This historical index cannot establish how many Acts are in force. That question still requires dated authoritative [NSW tables](../register/README.md#compare-authoritative-tables-when-available).

## Two date conflicts

Of the parliamentary entries, 79 show different Act and assent years. The automated join uses 6,819 unique numbered entries with a matching year and a calendar-checked date. Two further dates come from images of the enacted legislation. Both Acts expressly commence on assent in section 2. We retained both contrary listing records in the ledger.

| Act | Parliamentary listing | Printed assent and independent locator |
| --- | --- | --- |
| Constitution (Fixed Term Parliaments) Special Provisions Act 1991 No 70 | [18 May 1992](https://www.parliament.nsw.gov.au/parliamentary-business/bills/bill-details?billId=17361) | [17 December 1991, PDF pp 37–38](https://files.parliament.nsw.gov.au/fileapi/ParlFiles/GetArtifact?serverRelativeUrl=%2Fhistoricbills%2Ffiles%2F17361%2FVarious%20Versions%201.pdf#page=37). The [1991 annual table, p 18](https://legislation.nsw.gov.au/archive/Mat/mat1991.pdf#page=18) lists the same date. |
| Tamworth Tourist Information Centre Act 1992, a private Act | [8 December 1993](https://www.parliament.nsw.gov.au/parliamentary-business/bills/bill-details?billId=17897) | [8 December 1992, PDF pp 3–4](https://files.parliament.nsw.gov.au/fileapi/ParlFiles/GetArtifact?serverRelativeUrl=%2Fhistoricbills%2Ffiles%2F17897%2FVarious%20Versions%202.pdf#page=3). The [authorised version, pp 1 and 4](https://legislation.nsw.gov.au/view/whole/pdf/inforce/2025-10-01/act-1992-tti#page=4) gives the same version start and the rule. |

We inspected both printed assent lines and verified the scan hashes and text. The conditional calculation prefers these primary texts for these two records only. There is no general rule here for settling source conflicts. The 6,821 dated observations include 666 keys in the historical archive, covering all 78 extracted NSW assent triggers. We have not independently checked every other parliamentary day against the printed Act. Titles can change after enactment.

## Reproduce

Run from the repository root with Python 3.11 or later.

```sh
python3 -m nsw_current.assents
python3 -m nsw_current.assents --id act-1991-070
python3 -m unittest nsw_current.test_assents -v
python3 -m nsw_current.assents --cache nsw_current/.cache --fetch
```

Only the last command requires curl and Poppler. Use a fresh cache for a new observation. Omit the fetch flag for a local replay. The [receipt](receipt.json) pins each response, the titles in order, both scans and the tab-separated ledger chunks. Each ledger row gives the bill ID, Government or Private initial, candidate Act key and listing day. A dash indicates missing data. Row order follows the search results. A changed raw HTML fingerprint raises a warning because rendering can change. A different title sequence, page order, rank, count, identifier, category, scan or date fails replay. Inspect source changes before using the record option.

All 11 tests passed. With the unique-number check removed, test_duplicate_even_without_date incorrectly accepted the first bill's date. Restoring the check passed the same test. The [reader](assents.py) exposes verified() and links() for the date and source URL attached to each eligible key. A date is an observation of assent. A later version, different provision or person can be subject to different commencement or application rules.

Source metadata © State of New South Wales, Parliament of NSW and NSW Parliamentary Counsel's Office. The repository stores derived observations and hashes. No source page or scan is redistributed.
