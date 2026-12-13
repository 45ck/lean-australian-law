# Check two NSW consolidations

Five of six reconstructed units match the [Legal Profession Admission Board](https://lpab.nsw.gov.au/publications-resources/legislation-and-rules.html) publications after text normalisation. **Rule 67 needs review.** The [Seventh Amendment, PDF p 2](https://lpab.nsw.gov.au/documents/rules/NSW_Admission_Board_Seventh_Amendment_Rule_2025.pdf#page=2) shows the label (4). The corresponding paragraph on [30 June 2026, p 13](https://lpab.nsw.gov.au/documents/rules/nsw_admission_board_rules_2015_30_june_2026.pdf#page=13) lacks that label. Visual inspection of both rendered pages confirmed the difference. The checker retains both hashes and rejects any other difference. It cannot determine the legal effect.

## Reproduce

Use Python 3.10 or later, curl and Poppler (tested with 25.03.0). Run from the repository root. The tests work offline. The replay downloads only missing PDFs into the ignored register cache. Omit `--fetch` for an offline replay.

```sh
python3 -m unittest amendments.new_south_wales.test_replay -v
python3 -m amendments.new_south_wales.replay --fetch
```

[Source pins](../../register/agency.json) identify all 11 PDFs by URL and SHA-256. Poppler reports an optional content group error for the Eighth Amendment and still produces text. The [replay](replay.py) verifies the source bytes, requires unique boundaries, performs the replacements and compares every [receipt](report.json). Exit zero means the recorded five matches and one discrepancy were reproduced.

## NSW Admission Board Rules 2015

The program replaces whole units of the [8 August 2024 edition](https://lpab.nsw.gov.au/content/dam/dcj/legal-professional-admission-board/documents/rules/NSW_Admission_Board_Rules_2015_as_at_8_August_2024.pdf) using the last selected substitution for each. Page numbers count from the first PDF page.

| Unit | Earlier page | Amending rule | 30 June 2026 page |
| --- | ---: | --- | ---: |
| 22 and 23 | 4 | [Eighth Amendment 2025, r 3(1)–(2)](https://lpab.nsw.gov.au/documents/rules/NSW_Admission_Board_Eighth_Amendment_Rule_2025.pdf) | 5 |
| 97(8) | 16 | Eighth Amendment r 3(3) and [erratum NSWGG-2026-229-2](https://lpab.nsw.gov.au/documents/rules/nsw_admission_board_eighth_amendment_rule_2025_erratum.pdf) | 19 |
| 116 | 19 | [Sixth Amendment 2025, r 3(1)](https://lpab.nsw.gov.au/documents/rules/NSW_Admission_Board_Sixth_Amendment_Rule_2025.pdf) | 21 |
| 67 | 12 | Seventh Amendment 2025, r 3 | 13–14 |

The comparison removes page furniture, collapses whitespace and rejoins split instances of Sub-Committee. The r 97(8) erratum concerns a strikethrough. The extracted plain text agrees before and after that correction. This check cannot verify typography.

## Public Notaries Appointment Rules

The earlier Second Schedule comes from [NSWGG-2025-246-9, r 3](https://lpab.nsw.gov.au/documents/rules/Public_Notaries_Appointment_Amendment_Fees_Rule_2025.pdf). The program substitutes [NSWGG-2026-229-10, r 3](https://lpab.nsw.gov.au/documents/rules/public_notaries_appointment_amendment_fees_rule_2026.pdf), applies both label corrections in [NSWGG-2026-252-6](https://lpab.nsw.gov.au/documents/rules/public_notaries_appointment_amendment_fees_rule_2026_erratum.pdf), then changes only the amount attached to the corrected late row under [NSWGG-2026-272-4](https://lpab.nsw.gov.au/documents/rules/public_notaries_appointment_amendment_fees_rule_2026_erratum_2.pdf).

The complete table, including eight amounts, matches [3 July 2026, p 13](https://lpab.nsw.gov.au/documents/rules/public_notaries_appointment_rules_consolidated_3_july_2026.pdf#page=13) only after both corrections. The extractor moves one right-column value past a wrapped line of its own label. A regression test detects accidental changes to other rows with the same price.

This check covers selected endpoint substitutions. It skips superseded intermediate changes and does not resolve commencement, retrospective effect, later amendments or current entitlements. Source credit goes to the State of New South Wales and the Legal Profession Admission Board. The repository contains no copies of these PDFs.
