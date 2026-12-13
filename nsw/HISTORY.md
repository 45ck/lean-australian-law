# When did the original NSW provisions commence?

The [Interpretation Act 1987 (NSW) as enacted, s 2(4)](https://legislation.nsw.gov.au/acts/1987-15.pdf#page=5) selects the later of two dates for **the original s 81 and the original Schedule 1**. The same reference appears in [the historical edition](https://legislation.nsw.gov.au/view/whole/pdf/inforce/2024-10-10/act-1987-015#page=7).

| Input to the model | Date | Source |
| --- | --- | --- |
| NSW appointment under s 2(2) | 1 September 1987 | [NSW legislative history, original legislation](https://legislation.nsw.gov.au/view/pdf/inforce/current/act-1987-015/lh#page=3), Gazette No 136, p 4809 |
| Commonwealth proclamation date of effect under [s 2(2)](https://www.legislation.gov.au/C2004A02993/asmade/1984-01-22/text/original/pdf#page=3) | 1 May 1987 | [Federal Register, C2024C00760, endnote 3](https://www.legislation.gov.au/C1948A00083/1987-12-18/1987-12-18/text/original/pdf#page=53), Gazette S68. See also [Koroitamana v Commonwealth, footnote 31](https://www.hcourt.gov.au/sites/default/files/eresources/2006/HCA/28.pdf#page=20) |

The computed day is **1 September 1987**. The separate entry for s 81 and Schedule 1 in the NSW history records that date. The NSW history supplies both the first input and this comparison, so the sources are partly shared. We used the official histories and did not inspect the two original Gazette scans. Register path dates and Gazette publication dates are not model inputs.

## Why identity matters

[The history of s 81](https://legislation.nsw.gov.au/view/pdf/inforce/current/act-1987-015/lh#page=16) records repeal by 1999 No 85, Schedule 4. [The history of Schedule 1](https://legislation.nsw.gov.au/view/pdf/inforce/current/act-1987-015/lh#page=17) also records that repeal and a separate insertion by 2022 No 8, Schedule 5.6[2]. The replacement has a different identity. Applying the 1987 rule by number alone would give it the wrong date.

## Check the implementation

From the root run `python3 nsw/commencement.py` and `make proofs`. The Python function distinguishes missing inputs from an out-of-scope provision. Lean uses `Option Nat` for availability and a separate provision constructor to mark the replacement. Python converts Gregorian dates to day numbers. The Lean proof covers the ordering rule for arbitrary natural numbers. The translation from legislation into this function is a research interpretation. This example does not decide whether a provision applies to an individual.
