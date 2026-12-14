# How much of the register did we actually see?

On 14 December 2026 (Sydney), **32,571 title IDs** had a positive status flag in the three observed Federal Register lists. This is eight fewer than the reported total. A lookup that used the API filter alone would accept a record the same response marked false.

| Collection | Reported | Distinct positive rows | Matched to archive by ID or Versions | Extra at that stage |
| --- | ---: | ---: | ---: | ---: |
| Act | 4,799 | 4,799 | 4,609 | 190 |
| Legislative instrument | 24,175 | 24,167 | 22,633 | 1,534 |
| Notifiable instrument | 3,605 | 3,605 | 2,200 | 1,405 |
| Total | 32,579 | 32,571 | 29,442 | 3,129 |

## What the differences mean

The [reader](titles.py) compared the historical archive with ordered pages of up to 500 records, requesting 67 title pages and 28 compilation batches. The [receipt](titles.json) records each page's response time, digest, query digest and number of rows returned. The collection spans several minutes. It cannot establish a single atomic snapshot, the applicable edition, present operation of a particular provision or a complete legal corpus.

Six legislative instrument pages returned fewer records than requested before the final page. The shortfalls were 1, 2, 1, 1, 1 and 1 at offsets 5,000, 8,500, 9,500, 18,000, 20,500 and 21,000. Advancing by 499 on the first short page brought back its last record again. We used fixed offsets and rejected repeats. The eighth difference is [F2026L00773](https://www.legislation.gov.au/F2026L00773/versions), returned by the positive filter with isInForce false. A [second lookup](exceptions.json) recorded a repeal status from 1 November 2026. We excluded that ID. The cause of the other seven differences remains unknown.

Of 3,469 archived compilation IDs, 3,464 linked through the Versions endpoint. A second request for the five missing records returned an empty array. For those five we separately matched each archived heading's Act name, year and number to a unique Register title in the list. This raises title-level matches to **29,447**. Another **3,124** positive IDs fell outside the mapped selection. The [supplemental matches](exceptions.json) leave the five edition links unverified. An unmatched record alone cannot establish its legal status.

The later [current-version census](../current/README.md) tests a different question. It checks current registered identifiers, pending unregistered versions and selected source files. It found 28,113 current register IDs in the archive among these 32,571 titles. That result establishes identifier presence only; equal rectification and source text remain separate checks. Later observations of eight additional IDs do not resolve this earlier list's eight-row shortfall.

## Which event did the rule ask for?

The [bindings](bindings.py) retain the original edition in each Lean query. The program combines these observations.

* [Registration](../federal/README.md) supplies 2,020 dates, including 43 historical compilation-to-title joins. It never uses a later registration of the compilation for this trigger.
* [Making and assent](making.tsv) cover 965 Acts and five instruments. We treat makingDate as a candidate for the underlying Act's assent date and, for instruments, its making day. Of 869 extracted assent labels, 868 agree and one conflicts. For 96 Act records the day relies on metadata alone.
* [NSW assents](../nsw_current/README.md) cover the 78 relevant clauses. The [publication ledger](../publication/README.md) covers 159. The query marks five title-and-year matches that require stronger identification.
* [Appointment observations](appointments.tsv) cover seven Commonwealth and twelve NSW single-day clauses. These are manual readings of published histories, including historical endnotes in the [archive](../whole/README.md). A history can identify an operative day and its Gazette reference. We have not verified every original proclamation. A separate ledger records [the unresolved cases](outcomes.json).

The [original-notice package](../appointments/README.md) recovered eleven missing notices and safely binds ten to the exact captured editions. The Wagga Wagga notice is withheld because the observed Gazette publication follows the appointed day. Two numbered source copies corroborate publication dates; a third record adds an instrument-number crosswalk only. These new observations are appended to the earlier evidence, so weak matches and disagreements remain visible.

The refreshed ledger supplies **5,041 candidate dates**, comprising 1,786 fixed and 3,255 relative dates. It withholds 298 portion-dependent records, the Wagga Wagga appointment and the Quorum Act conflict. The [provision model](../provisions/README.md) separately handles 175 of the portion records, plus one delegated Coal route. A returned original commencement date depends on the original unit's identity and membership; it does not establish current application.

## Why one Commonwealth record returns unknown

For the House of Representatives (Quorum) Act 1989, [the printed assent on PDF p 5](https://www.legislation.gov.au/C2004A03790/asmade/1989-06-02/text/original/pdf#page=5) gives 3 June. [The Register details](https://www.legislation.gov.au/C2004A03790/asmade/details) and [Gazette GN 22, PDF p 7](https://www.legislation.gov.au/files/gazettes/historic/1989/1989GN22.pdf#page=7) give 2 June for Act 42. Section 2 uses the following day. The two readings yield 4 June and 3 June respectively. The model retains the conflict. Counting the Gazette and the metadata as two independent votes would assume that they have different origins. The two document SHA-256 values were:

```text
1af3bed1e7b9012dacb044068a4f678abcdc57e6d775a6fe82ebf6954c1f587d  Act
de34ff9ace6cc8353f5bb63dfb356835571489ac154c710b24703e845d47e3c4  Gazette
```

## Reproduce

From the root, run the offline checks with the [toolchain and prerequisites](../README.md#start-here).

```sh
python3 -m events.titles
python3 -m events.reconcile
python3 -m events.bindings
python3 -m unittest events.test_events starts.test_regression -v
```

For exact source replay supply the original HTTP responses and headers. The last command also checks the [local archive](../whole/README.md). A fresh capture into a new directory with --fetch will have different response times and may return different data. The receipt comparison detects these differences. Review them before replacing a receipt. The separate --record switch writes new local expected data.

```sh
python3 -m events.source events/.cache
python3 -m events.titles --cache events/.cache
python3 -m events.reconcile --cache events/.cache --books local/books
```

Commonwealth metadata © Commonwealth of Australia, Office of Parliamentary Counsel, [Federal Register API and reuse terms](https://www.legislation.gov.au/help-and-resources/using-the-legislation-register/data-share-and-reuse). We selected records, counted identifiers, reconciled titles and computed dates. NSW source metadata © State of New South Wales. Consult [NSW legislation](https://legislation.nsw.gov.au/) and the [Federal Register](https://www.legislation.gov.au/) for authoritative material.
