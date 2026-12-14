# NSW inventory differences

The [catalogue](catalogue.tsv) assigns the earlier 257-title count difference to exact identifiers. On 14 December 2026 we retrieved the [NSW Legislation Twin](https://legislationtwin.dac.nsw.gov.au/) menu and all 13 [Cut The Red Tape departmental lists](https://cuttheredtape.au/nsw/). Both sources labelled their data 12 December 2026. The external pages share the precise timestamp 04:46 AEDT.

| Family | Twin | External list | Both | Twin only | External only |
| --- | ---: | ---: | ---: | ---: | ---: |
| Act | 904 | 882 | 861 | 43 | 21 |
| Statutory instrument | 793 | 562 | 550 | 243 | 12 |
| Environmental planning instrument | 195 | 191 | 189 | 6 | 2 |
| Total | 1,892 | 1,635 | 1,600 | 292 | 35 |

The net difference is 292 minus 35, which is 257. There are **327 disputed memberships** and **1,927 identifiers in the union**. The external pages contain 1,685 title occurrences. Joint administration explains 50 repeated occurrences across departments. The parser keeps each department association and counts each identifier once.

These results replace the earlier inability to identify individual differences in the [aggregate comparison](../register/README.md). They do not supply an authoritative count of legislation in force. The [Parliamentary Counsel's Office](https://pco.nsw.gov.au/accessing-legislation.html) identifies the NSW legislation website as the authoritative source. Its four statewide tables returned HTTP 403 in direct requests. The browser also returned HTTP 403 for the public Acts table, with a message to contact the site owner. No table content was available.

## What the differences add

All 35 external-only identifiers have a [source finding](evidence.json). Twenty-one are private Acts already in the historical archive. The [Twin's stated collection](https://data.nsw.gov.au/data-tools/nsw-legislation-twin) takes its Act list from public Acts. These private-Act differences fit that stated scope. Their archival locators establish neither their present text nor current force.

The other 14 have primary-source links. Thirteen were inspected through indexed official legislative extracts, including one opened as-made PDF. The fourteenth, Surrogacy Regulation 2026, appears in the already captured parliamentary disallowable-instrument list. Thirteen of these identifiers are absent from the previous 12,821-ID all-years discovery union, increasing that discovery union to **12,834 candidate IDs**. Surrogacy Regulation 2026 was already in the parliamentary ledger.

The 13 new candidates comprise two EPI identifiers and 11 statutory instrument identifiers. They are recorded in `new_discovery_ids` in the [receipt](receipt.json). They remain candidates for investigation. Some have material status notes.

## Findings that prevent false current-law claims

| Identifier | Source finding | Query consequence |
| --- | --- | --- |
| act-1993-031 | The [Office of Local Government](https://www.olg.nsw.gov.au/public/laws-and-regulations/public-spaces-unattended-property-laws) reports that the 2021 Act repealed the Impounding Act 1993 and commenced on 1 November 2022. | Twin membership is displayed alongside the agency repeal report. |
| act-1994-092 | The [NSW Ombudsman](https://www.ombo.nsw.gov.au/about-us/news-events/news/nsw-ombudsmans-public-interest-disclosures-act-1994-annual-report-2022-23-tabled-in-parliament) reports repeal of the 1994 Act on 1 October 2023. | This second Twin entry cannot establish current force. |
| sl-2013-0350 | The [official status page](https://legislation.nsw.gov.au/view/whole/pdf/inforce/2025-09-29/sl-2013-0350#page=1), captured by the source in October 2025, says the notice was marked spent on 26 June 2020. | The external current-list label is retained beside the spent note. |
| sl-2020-0063 | The [official status page](https://legislation.nsw.gov.au/view/whole/pdf/inforce/2025-05-05/sl-2020-0063#page=1) gives expiry at the end of 2 March 2022. | The date is an expiry note. Later amendments and savings remain unassessed. |
| sl-2020-0454 and sl-2020-0471 | The captured 2025 status pages scheduled repeal for 1 September 2026. | An old forecast is not treated as an observed repeal. |
| epi-2006-155a | The [official status note](https://legislation.nsw.gov.au/view/whole/pdf/inforce/2025-09-02/epi-2006-155a#page=1) describes a view of the standard provisions prescribed by the 2006 Order. | It retains its own ID and a relation to epi-2006-0155. Two IDs do not establish two distinct enactments. |
| sl-2020-0260 | The [as-made explanatory note](https://legislation.nsw.gov.au/view/pdf/asmade/sl-2020-260#page=1) describes tabling and disallowance conditions for effect. | Publication is not promoted to an effective date. |
| sl-2020-0504 | The [commencement clause](https://legislation.nsw.gov.au/view/whole/pdf/inforce/2024-09-09/sl-2020-0504#page=4) separates general commencement from Schedule 2. | Both dates remain visible. |
| sl-2020-0623 | The [as-made clause](https://legislation.nsw.gov.au/view/pdf/asmade/sl-2020-623#page=3) fixes 1 January 2021 as commencement, after publication on 23 October 2020. | Version and publication dates cannot replace the express commencement date. |
| sl-2022-0147 | [Clause 4](https://legislation.nsw.gov.au/view/pdf/asmade/sl-2022-147#page=2) prescribes only 23 and 24 April 2022. | Continued listing does not extend those dates. |

Every lookup returns `legal_status: unassessed`. Source findings record what the cited source says, including its date and retrieval method. They do not decide repeal savings, transitional operation, revival or application to a particular case. A historical page headed “Current version” describes currency when that source was produced. It does not establish currency on 14 December 2026.

## Use the catalogue

Run from the repository root with Python 3.11 or later. No third-party Python packages are required.

```sh
python3 -m nsw_inventory.catalogue
python3 -m nsw_inventory.catalogue --id act-1994-092
python3 -m nsw_inventory.catalogue --id sl-2013-0350
python3 -m nsw_inventory.evidence
python3 -m unittest nsw_inventory.test_catalogue -v
python3 -m nsw_inventory.red_green
```

Membership codes are `B` for both lists, `T` for Twin only, `E` for the external list only, and `-` for neither. Queries include titles, departments and findings where available. The tab-separated ledger uses separate Boolean columns for each source.

The offline check verifies ledger hashes, valid identifiers, memberships, per-department counts, evidence scope and the prior discovery union. All 14 tests passed on the final files. In isolated processes we removed the date guard and the final department-count guard. `test_mixed_timestamp` and `test_truncated_department` each failed because the expected rejection did not occur. Restoring the guards passed the same tests. [Test evidence](tests.json) binds the checks to their source files. No legal semantics or legal status is proved by these parser tests.

## Replay and collect

The raw HTML and JSON are retained only in ignored caches. The [receipt](receipt.json) pins 17 responses, including fresh start and end pages for both lists. Retaining these bytes allows full parser replay. The end reads detected no change in the source timestamps or memberships during this capture.

```sh
python3 -m nsw_inventory.catalogue --cache nsw_inventory/.cache
python3 -m nsw_inventory.evidence --cache nsw_inventory/.cache
python3 -m nsw_inventory.catalogue --cache nsw_inventory/.cache/new --fetch
```

Use a new directory for a new capture. The last command checks the new capture against the committed observation. It can fail on changed rendering bytes as well as changed data. Review differences before using `--record` to adopt a new capture. Updated Twin membership also requires review of the existing register baseline.

The parser requires all departments listed on the main page, consistent timestamps, every advertised title count, the advertised family totals, canonical official URLs and unique IDs within each department. It rejects mixed timestamps, missing final sections, foreign domains and wrong instrument families. It allows the same instrument in different departments when titles agree.

Three directly downloaded primary responses have separate hashes in the [evidence receipt](evidence_receipt.json). The legislative status findings were transcribed from indexed official extracts. Their URLs and source dates are retained, but no raw PDF hash or independent current-text verification is claimed for those extracts. The 21 private Act findings reuse the archive's version locators. No new archival text ingestion is claimed.

## Attribution

Source metadata from the NSW Data Analytics Centre, Parliamentary Counsel's Office, Parliament of NSW, NSW Ombudsman and Office of Local Government, © State of New South Wales. Departmental title lists and counts are derived from Cut The Red Tape, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), accessed 14 December 2026. We extracted identifiers, titles and department associations, reconciled them with the Twin and added source findings. Cut The Red Tape describes itself as independent and unofficial. No source HTML or PDF is redistributed.

For the latest NSW Government legislation consult [https://www.legislation.nsw.gov.au](https://www.legislation.nsw.gov.au/).
