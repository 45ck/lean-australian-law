# When does a stated repeal date end the interval?

A repeal at the start of a day excludes that day. A repeal at the end of a day includes it. The [Lean model](Edge.lean) compares dates under these assumptions and leaves an unqualified “on” unresolved. It checks what follows from two expressions in a historical text. It cannot certify when an instrument was actually in force.

## Inspect an instrument

From the project root, use the pinned Lean toolchain and Python 3.11 or newer.

```sh
python3 -m repeals.check --query F2025L00039 2026-04-02
python3 -m repeals.check --query F2024L01202 2029-10-01
```

* [Migration Instruments Certificate 2025, ss 2, 4 and 5](https://www.legislation.gov.au/F2025L00039/asmade/2025-01-24/text/original/pdf#page=5) illustrates the subject problem. Section 4 names two other instruments and gives 1 April 2026 for those instruments. Section 5 sets the certificate's own repeal at the start of **2 April 2026**. The certificate's candidate interval starts on 25 January 2025 and excludes 2 April 2026. No conclusion about the two other instruments follows from this calculation.
* [ASIC Instrument 2024/620, ss 2 and 9](https://www.legislation.gov.au/F2024L01202/asmade/2024-09-24/text/original/epub/OEBPS/document_1/document_1.html) uses registration plus one day and repeal at the start of 1 October 2029. The [registration record](../federal/registrations.tsv) gives 24 September 2024. The model returns 25 September 2024 as the candidate start.
* [CASA 68/24, s 26, later compilation](https://www.legislation.gov.au/F2024L01557/2026-07-09/2026-07-09/text/original/pdf#page=16) and the [as-made explanatory statement](https://www.legislation.gov.au/F2024L01557/asmade/2024-11-29/es/original/pdf#page=19) describe an end-of-day repeal on 30 November 2027. Our historical expression has the same end date. The automated start matching did not resolve a start day. A query returns unknown.

Results describe a calendar interval. **Earlier** means before the candidate start. **Inside** includes the start but excludes the first day after the interval. **Later** includes the first excluded day. **Conflict** means the calculated end boundary precedes or equals the start. **Unknown** means at least one boundary is missing. The comparison uses local calendar days. It cannot resolve an exact time within a day.

## Scope and checks

The [extractor](extract.py) scanned all 34,359 entries in the [historical archive](../whole/README.md). It accepted one complete sentence on one line per matching edition, with optional numeric subsection labels. It requires an express date and full stop. The [ledger](clauses.tsv) contains 181 candidate sentences across 26 Commonwealth Acts, 153 Commonwealth secondary records and two NSW secondary records. In order, columns hold the zero-based catalogue index, edition key without source namespace, edge type, date, inclusive start and exclusive end offsets in Unicode characters, and SHA-256 of the matched UTF-8 sentence.

| Evidence | Result |
| --- | ---: |
| Start of a named day | 131 |
| End of a named day | 21 |
| Bare “on” withheld | 29 |
| Candidate starts available for these 181 records | 113 |
| Both a start and an explicit repeal boundary | 102 |

The [comparator](check.py) joins the [start evidence](../events/bindings.py) by catalogue position and edition. It rejects duplicate positions and a mismatched key. It evaluates 15 date scenarios per candidate including absent and reversed starts, plus three more checks around each of the 113 start dates. All **3,054 comparisons** agreed. The [receipt](receipt.json) includes axiom checks on six Lean proofs. The interval theorem characterises membership for arbitrary natural-number ordinals. Python validates actual calendar dates.

```sh
python3 -m unittest repeals.test_check -v
python3 -m repeals.check
python3 -m repeals.check --books local/books
```

The first two commands work offline from the repository. The third checks all archive entry digests and recomputes the ledger. The following fault probe makes Lean treat end-of-day wording as start-of-day wording. The named test failed on the last included day, then passed with the switch removed.

```sh
REPEAL_MUTANT=flip python3 -m unittest repeals.test_check.RepealTests.test_last_day_survives
```

An early scan also picked up two individual regulations in F2024C01027. The narrower grammar excludes the lower-case singular “regulation” form. The regression test preserves that boundary. Capitalisation and phrasing are imperfect evidence of scope. Embedded text, amendment instructions, other repeal powers, subsequent changes and omitted clauses require review. Check [savings](../transitions/README.md) separately before drawing conclusions about surviving rights, obligations or proceedings.

Source attribution and reuse terms are in the [archive notices](../whole/README.md#provenance-and-rights). Only derived metadata, source locators and fingerprints accompany the implementation.
