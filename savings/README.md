# Which NSW tenancy rules survived the change?

The [Lean model](Tenancies.lean) separates the four commencement days of the Residential Tenancies Amendment Act 2024 No 75. For example, the amendment to s 41 started on 31 October 2024. The repeal of s 42 and the saving for certain agreements both started on 13 December 2024. Using assent as the cutoff for that saving would lose agreements entered in the intervening weeks.

This is a historical research model. Its last observation date is **30 September 2025**. It does not tell a tenant how much to pay, validate a notice, resolve a dispute or establish liability.

## Ask a question

Use Python 3.11 or later and the project's Lean toolchain. These examples run the [query interface](query.py) against Lean. The first argument after each question is the observation date. Supply a local calendar date for an event or a quoted question mark for missing evidence. Boolean inputs use yes, no or a quoted question mark.

```sh
python3 -m savings.query rent 2024-12-13 2024-12-12 short yes no
python3 -m savings.query notice 2025-05-19 2025-05-18 no
python3 -m savings.query terms 2025-05-19 '?'
```

| Question | Additional arguments, in order | Meaning of the example |
| --- | --- | --- |
| rent | Date entered, term, increase during the fixed term, agreement specifies increased amount or calculation method | The old s 42 route survives for this example. The increase fails the s 42(1) condition. |
| notice | Date the notice was given, whether given under former ss 84–87 | The notice falls outside the narrower saving in cl 36(1). The two broader protections in cl 36(2) and (3) still apply in this model. |
| terms | Whether a qualifying landlord's consent to the pet was in force immediately before Division 8 commenced | The amended payment and pet rules reach existing agreements. The consent status remains unknown. |

A false result rules out only the indicated route. A null result means missing evidence. The program rejects a known event after the observation date. It declines to evaluate the rent comparison before 13 December 2024 and the other two comparisons before 19 May 2025. A missing date assumes an event occurred by the observation date. The caller must establish that a relevant agreement or notice exists, and that the Act covers it. Use the date the agreement was **entered**, which can differ from the date of occupation.

* The term labels short and long mean fixed terms of less than two years and at least two years respectively. Periodic is a separate category. The interface accepts periodic, short, long and ?. Exactly two years falls outside the cl 34 exclusion. The model does not determine how to measure a disputed term.
* The rent comparison reports the cl 34(1) route to amended s 41, whether former s 42 survives, the cl 34(3) bar to combining agreements and the conditional former s 42(1) prohibition. A negative prohibition does not authorise an increase. The model does not decide annual limits, written notice, Tribunal orders, expiry or whether other provisions apply to an excluded agreement.
* The separate Lean function `joinUnder41` tests s 41(2) subject to cl 34(3). Supply the first agreement's exclusion status and a subsequent agreement entered on or after 13 December. Check the premises, renewal or replacement, landlord, shared tenant and immediate occupancy. A failed condition rules out this route alone.
* For cl 36, use the legal day the notice was given. A later termination day is irrelevant to this comparison. For cls 33 and 35, the question is whether agreement age alone prevents application. Separate regulations, consent validity, payment methods, exceptions and other later amendments need separate review.

## Follow the authority

Section 2 of the [amending Act](https://legislation.nsw.gov.au/view/html/inforce/current/act-2024-075#page=3) and the [official legislative history, p 3](https://legislation.nsw.gov.au/view/pdf/inforce/2024-05-31/act-2010-042/lh#page=3) identify these starts for Schedule 1. The history PDF is a separate amendment list. Its listed events extend beyond the date in its URL.

| Day | Schedule 1 items | Authority |
| --- | --- | --- |
| 31 October 2024 | 5, 7, 20, 21 | Assent and s 2(a) |
| 13 December 2024 | 8, 24 | [2024 No 624](https://legislation.nsw.gov.au/view/pdf/asmade/sl-2024-624#page=1) |
| 19 May 2025 | 1–4, 6, 9–19, 23 | [2025 No 138](https://legislation.nsw.gov.au/view/pdf/asmade/sl-2025-138#page=1), published on 2 April |
| 1 July 2025 | 22 | Section 2(b) and the official history, which records the default date |

Item 24 inserts Schedule 2 Part 10 of the principal Act. Clause 32 identifies the amending Act. Clauses 33–36 address items 6, 7–8, 2–4 and 9, and 12 and 17–18 respectively. The [consolidation, pp 168–169](https://legislation.nsw.gov.au/view/whole/pdf/inforce/2025-09-30/act-2010-042#page=168) supplies clause numbers. Read [s 41(2), pp 36–37](https://legislation.nsw.gov.au/view/whole/pdf/inforce/2025-09-30/act-2010-042#page=36) alongside [former s 42(1), p 36](https://legislation.nsw.gov.au/view/whole/pdf/inforce/2024-12-05/act-2010-042#page=36). The [Fair Trading guide](https://www.nsw.gov.au/housing-and-construction/rules/when-and-how-rent-can-be-increased) discusses fixed terms before 13 December. Its summary does not determine how these provisions interact in an individual case.

## Replay and challenge

```sh
python3 -m unittest savings.test_check -v
python3 -m savings.check
python3 -m savings.check --books local/books
```

The [receipt](receipt.json) binds the Lean file, output stream, [passage record](passages.json) and dependencies of ten theorems. All 10,160 rows agreed with the [Python oracle](check.py). This includes 24 item dates, two invalid indices, 8,640 rent scenarios, 720 notice scenarios, 45 agreement scope scenarios and 729 pair comparisons. Unknown Boolean inputs in the rent and pair tables are checked by enumerating completions. The proof of schedule coverage establishes that every index 1–24 has a date. Source interpretation remains a matter for review.

This mutation test reverses the amount or method condition in a temporary Lean copy. The fourth rent field changes from 1 to 0 in the first example. The named test failed as expected. Without the switch it passed.

```sh
TENANCY_MUTANT=invert-specification python3 -m unittest savings.test_check.TenancyTests.test_saved_fixed_term_requires_amount_or_method
```

The optional books check uses the [local archive](../whole/README.md). We compared seven inserted passages under items 7 and 24 against both the 13 December archive and the September consolidation. All seven matched after collapsing whitespace. The archive also had a repeal marker for s 42. The [extractor](evidence.py) verifies the whole archive entry and records zero-based character ranges with exclusive end offsets. These checks cover the selected text, excluding editorial numbering, page furniture and the s 41(1B) repeal marker.

For independent passage replay, supply `--samples path/to/samples.json`. Prepare two ordered string arrays named instruction and consolidation from the respective NSW PDFs. Each array contains s 41(1A), s 41(2) with their subsection numbers, then clauses 32 to 36 including their headings but excluding clause numbers. Include all internal paragraph labels. The former42 field holds former s 42(1) including its subsection number. The original comparison used web-extracted passages. It cannot certify full PDF identity or intermediate versions.

Official source material © State of New South Wales. Only the model, metadata and fingerprints are distributed. See the [archive rights notice](../whole/README.md#provenance-and-rights).
