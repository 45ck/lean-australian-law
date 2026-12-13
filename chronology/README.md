# NSW Admission Board Rules 2015 across five editions

The [full NSW Government Gazette No 351, pp 47–48](https://gazette.nsw.gov.au/gazette/2025/8/2025-8_351-gazette.pdf#page=47) and the [Board’s separately posted amendment](https://lpab.nsw.gov.au/documents/rules/NSW_Admission_Board_Seventh_Amendment_Rule_2025.pdf#page=2) both number the guidelines paragraph **67(4)**. The publication date was 29 August 2025. The amendment specifies commencement on publication in the Gazette.

The [1 July 2025 edition](https://lpab.nsw.gov.au/documents/rules/NSW_Admission_Board_Rules_2015_-_1_July_2025.pdf#page=13) included a numbered paragraph under the previous wording. In the [30 January 2026](https://lpab.nsw.gov.au/documents/rules/NSW_Admission_Board_Rules_2015_-_30_January_2026.pdf#page=13) and [30 June 2026](https://lpab.nsw.gov.au/documents/rules/nsw_admission_board_rules_2015_30_june_2026.pdf#page=13) editions, removing only the (4) label from the gazetted substitution reproduces the entire normalised rule. Use the gazetted label to locate the amendment. Keep the later editions as printed.

This resolves the source comparison. Validity, current applicability and the legal consequences of a missing label require separate assessment. In particular, [Legal Profession Uniform Law Application Act 2014, s 21A(4)–(6), October 2025 edition](https://legislation.nsw.gov.au/view/whole/pdf/inforce/2025-10-02/act-2014-016#page=23) addresses consistency, publication in two places and the application of procedural requirements. The checks do not establish first website publication time, all later changes, tabling or disallowance.

## Reproduce

From the project root, use Python 3.11+, Lean 4.35.0, curl and Poppler pdftotext. The first two checks use committed files only. The third retrieves missing PDFs. Omit the fetch option on subsequent local runs.

```sh
python3 -m unittest chronology.test_replay -v
python3 -m chronology.interim
python3 -m chronology.replay --fetch
python3 -m chronology.replay --rule 67
python3 -m chronology.replay --rule SchThird
```

The [source list](sources.json) supplements the [Board pins](../register/agency.json). We checked 44 PDFs, including 14 whole Gazette issues. The 22 paired Board notices matched their full Gazette counterparts after removing notice footers, collapsing whitespace and rejoining a split hyphenated term. The Gazette supplies one additional amendment. Text extraction reported optional content and form bounding box errors. The comparisons cannot certify typography or image content. A named test, test_only_label_removed, failed when a modified checker accepted a changed paragraph and passed after restoration.

## What changed

[The ledger](history.tsv) records a starting page, comparison with the previous observation and SHA-256 of each unit's normalised text. [The reader](data.py) skips contents before rule 1, page furniture, separate Part headings, historical annotations and status information. It groups printed ranges of repealed rules. The parser covers 512 observations across five PDFs, including six schedule blocks per PDF. The dates below identify the editions. They cannot substitute for commencement dates.

| Edition | Units | Same as prior | Added | Spacing only | Other changes |
| --- | ---: | ---: | ---: | ---: | ---: |
| 17 July 2015 correction | 101 | — | — | — | — |
| 8 August 2024 | 102 | 89 | 1 | 0 | 12 |
| 1 July 2025 | 103 | 82 | 1 | 2 | 18 |
| 30 January 2026 | 103 | 95 | 0 | 0 | 8 |
| 30 June 2026 | 103 | 102 | 0 | 0 | 1 |

The [edit replay](amendments.py) uses hand-translated instructions and operands from identified notices. [Results](report.json) compare 31 rule or subrule edits with their later endpoints. Each trial row holds the starting page, comparison, reconstructed hash and observed hash. A successful run reproduces the recorded disagreements. It cannot establish that every intervening amendment has been found. The 2024 trials cover rules 23A, 59(1), 60(1), 61, 66A and 67(3) including its note.

* **24 matched** after the stated normalisation. The July 2025 rule 97 comparison varies in spacing and rule 67 in terminal punctuation.
* **Five require review.** In July 2025 rule 8 retains a conjunction, rule 23 lacks the instructed heading, rule 29 has a table-order difference and uses a different age expression, and rule 113A varies the name of the former rules. The fifth is January 2026 rule 67. Some differences can reflect drafting, omitted sources or extraction. The model does not declare the publisher wrong.
* For the prior rule 67, the replay applies the [December 2024 substitution](https://gazette.nsw.gov.au/gazette/2024/12/2024-12_493-gazette.pdf#page=25), [January correction](https://gazette.nsw.gov.au/gazette/2025/1/2025-1_8-gazette.pdf#page=26) and [April 2025 edit](https://gazette.nsw.gov.au/gazette/2025/4/2025-4_163-gazette.pdf#page=3) before the August substitution. The subsequent comparison starts from the observed July text.

## Fee discrepancies

The [25 July 2025 Gazette, p 3](https://gazette.nsw.gov.au/gazette/2025/7/2025-7_305-gazette.pdf#page=3) lists $1,230 for subject enrolment. The [30 January 2026 PDF, p 22](https://lpab.nsw.gov.au/documents/rules/NSW_Admission_Board_Rules_2015_-_30_January_2026.pdf#page=22) shows $1,089 under an earlier schedule date. The checker includes the [January fee addition](https://gazette.nsw.gov.au/gazette/2026/1/2026-1_11-gazette.pdf#page=10). Other differences include an additional $110 token and a $360/260 versus $350/260 pair. All 31 amount tokens agreed in the June 2026 comparison. Matching tokens cannot establish row alignment, applicable periods or amounts payable.

The [16 October substitution](https://gazette.nsw.gov.au/gazette/2026/10/2026-10_433-gazette.pdf#page=13) postdates the June PDF. The [30 October correction](https://gazette.nsw.gov.au/gazette/2026/10/2026-10_448-gazette.pdf#page=2) changes two named amounts and removes one fee row. The code checks the derived schedule separately. No later consolidation was used to confirm it.

## Interim membership

[Rules 4–6 of the Tenth Amendment, pp 8–9](https://gazette.nsw.gov.au/gazette/2026/1/2026-1_11-gazette.pdf#page=8) create separate temporal questions. The [June correction, p 4](https://gazette.nsw.gov.au/gazette/2026/6/2026-6_229-gazette.pdf#page=4) identifies this title and these pages, but its notice ID ends in 2. The Tenth Amendment footer ends in 4. The replay preserves the discrepancy.

[Lean](Interim.lean) evaluates the Director's loss of ex-officio status, the initial committee nomination window, the time before receipt of the first nomination, continued membership of an eligible Chair nominee, the Presiding Member's nomination window and continuation of previously valid nominees until the Board appoints. The predicates require the caller to establish a valid nomination, notification where required and the relevant events. They do not resolve conflicting facts, decide actual appointments or model other grounds for leaving office.

The [Python comparator](interim.py) evaluates each Boolean completion of unknown facts. All [2,187 assignments](interim.json) agreed across six fields. Five proof dependency checks passed. These are software checks on one conditional interpretation.

Source credit goes to the State of New South Wales, the Parliamentary Counsel's Office and the Legal Profession Admission Board. Only derived observations, locators, hashes and implementation files are included. See the [official index](https://lpab.nsw.gov.au/publications-resources/legislation-and-rules.html).
