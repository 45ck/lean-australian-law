# NSW parliamentary evidence

Parliament links to **563 additional statutory instrument IDs** outside the [earlier union](../dates/README.md#check-individual-instruments-in-lean). That brings the combined discovery index to **3,252 NSW IDs** across dates and publication stages. It counts identifiers that researchers can investigate. A tabled amendment can later expire. Its absence from a current menu may be entirely correct.

The four public Act, private Act, statutory instrument and environmental planning instrument tables remain unverified. The [Parliamentary Counsel's Office](https://pco.nsw.gov.au/accessing-legislation.html) identifies the NSW legislation website as authoritative. The [table reconciliation](../register/README.md#compare-authoritative-tables-when-available) needs those source tables to establish statewide coverage.

## Parliamentary instrument records

The [Parliament of NSW](https://www.parliament.nsw.gov.au/parliamentary-business/disallowable-instruments) listed 1,047 records in the five filters on 14 December 2026 Sydney time. The [reader](parliament.py) followed all 38 pages, verified reported counts and sequential ranks, and required distinct record keys.

| Filter | Rows |
| --- | ---: |
| 2023 | 185 |
| 2024 | 227 |
| 2025 | 316 |
| 2026 | 241 |
| Not yet tabled | 78 |

[Ledger](instruments.tsv) fields give the parliamentary record key, linked target and each House's observed tabling date and status. LA means Legislative Assembly. LC means Legislative Council. Status D means disallowed, E denotes an expired disallowance period, G denotes notice given, N denotes a notice deadline and T means awaiting tabling. A date attached to N is the recorded deadline. The 49 bare N labels lack a deadline. A dash marks an absent field.

* Of 734 valid links to as-made statutory instruments, 733 have distinct year and number pairs. The service lists sl-2023-0400 twice under different keys. The reader pads the number to four digits. Of these 733 identifiers, 170 occur in the December search menu and 76 in the historical collection.
* Another 302 links identify a Gazette issue. Multiple instruments can share one issue. Three external links and eight unrecognised targets remain outside the statutory instrument count.
* Six D labels occur on five rows. The program keeps both Houses' positions, including one record with a tabling date and a pending label. A D label alone cannot identify the affected provisions or establish the current text.

## Unproclaimed legislation

[Parliament's search results](https://www.parliament.nsw.gov.au/parliamentary-business/tabled-papers?query=unproclaimed) supplied 11 report records dated in 2026. Ten had attachments. [Paper 212407](https://www.parliament.nsw.gov.au/parliamentary-business/tabled-papers-details?id=212407&ref=20611) had no attached report at collection. The [source receipts](unproclaimed.json) retain each chamber, source PDF and fingerprint. The Assembly and Council use distinct reporting processes and the Assembly labels refer to 90 days after assent.

[The grid](unproclaimed.tsv) records 834 entries for 100 distinct titles. P and W mean partially and wholly uncommenced in the named report. The number gives the heading's PDF page. A dash means that title was absent from that report. A question mark means the entire report was unavailable. The [10 November report](https://files.parliament.nsw.gov.au/fileapi/ParlFiles/GetArtifact?serverRelativeUrl=%2Ftp%2Ffiles%2F212472%2FTabling%20LC%2010%20November%202026.pdf) listed 73 partial and seven whole entries. The [parser](unproclaimed.py) reads the heading, leaving individual uncommenced provisions for inspection. None of these cells establishes status on another day.

Ten title matches are marked as candidates. For this comparison only, the reader replaces the trailing Bill label and year in the [2026 parliamentary titles](../register/recent.json) with Act and the year of assent, then requires a unique exact match. Review the actual Act and dates before relying on any association.

## Reproduce

From the repository root, run the offline checks with Python 3.11 or later and the project Lean toolchain.

```sh
python3 -m unittest discover -s statewide -v
python3 statewide/parliament.py
python3 statewide/unproclaimed.py
python3 statewide/prove.py
```

[Lean](Signals.lean) and [Python](prove.py) agreed on 1,047 chamber classifications, 1,100 report cells and 100 queries for 14 December, a day absent from the reports. [Four proofs](proof.json) check the either-House flag, exact day matching, rejection of backfilling and retention of missing reports. The proofs concern the model given its inputs. Disabling the missing document check caused test_missing_report to fail on a false absence. Restoring the check passed all nine tests.

To re-extract with curl and Poppler (tested with pdftotext 25.03.0), use a fresh directory. Omit the fetch flag for replay. The final command displays a local title and source link by target or parliamentary record key. Public searches can change. The [instrument receipt](instruments.json) binds the ordered rows, labels and links. A change to page bytes raises a warning even when the parsed data still agrees. Replacing pins requires separate source review.

```sh
python3 statewide/parliament.py --cache statewide/.cache --fetch
python3 statewide/unproclaimed.py --cache statewide/.cache --fetch
python3 statewide/parliament.py --cache statewide/.cache --detail sl-2023-0400
```

Source metadata © State of New South Wales, Parliament of NSW and NSW Parliamentary Counsel's Office. This project compacts observations and compares identifiers. No source PDF or downloaded HTML is redistributed. For current law consult the [NSW legislation website](https://legislation.nsw.gov.au/).
