# What survives an amendment or repeal?

[Transitions.lean](../LexAustralis/Transitions.lean) tests three different questions. Does a default saving protect a specified matter? Which provision fills the interval between repeal and substitution? Does an earlier injury fall within one historical transition? The caller supplies the legal characterisation of the facts. A result concerns that question alone.

## Sources and model inputs

* **Commonwealth.** [Acts Interpretation Act 1901, compilation 38, 11 December 2024, s 7](https://www.legislation.gov.au/C1901A00002/2024-12-11/2024-12-11/text/1/pdf#page=25). Section 7(1) deals with repeal of a repealing provision. Section 7(2) deals with the effects of repeal or amendment. The shared revival category collapses these two contexts. Establish the correct one before supplying the inputs.
* **NSW.** [Interpretation Act 1987 No 15, ss 29–30, p 19](https://legislation.nsw.gov.au/view/whole/pdf/inforce/2024-02-01/act-1987-015#page=19) and [continuation of s 30, p 20](https://legislation.nsw.gov.au/view/whole/pdf/inforce/2024-01-28/act-1987-015#page=20). Both links select the historical version in force from 30 October 2023 to 30 June 2024. The [1987 text as enacted](https://legislation.nsw.gov.au/acts/1987-15.pdf#page=19) has different paragraph numbering and lacks the later s 30(2)(d).
* **Historical example.** [Telstra Corporation Limited v Worthing [1999] HCA 12 at [6]–[8], PDF p 13](https://www.hcourt.gov.au/sites/default/files/eresources/2025-10-28/HCA/Telstra%20Corporation%20Limited%20v%20Worthing%20%28S68-1998%29%20%5B1999%5D%20HCA%2012.pdf#page=13). The Court describes the Workers Compensation Act 1987 (NSW), Sch 6 Pt 2 cl 1, and the earlier employer definition. This model follows that historical description.

### Savings

In `savings`, each input can be true, false or unknown. `scope` asks whether the default regime applies. `contrary` asks whether another rule displaces the default for this matter. `qualified` asks whether the matter meets the relevant statutory conditions. For instance, a claim that a right accrued is insufficient if accrual has yet to be established.

| Lean subject | Commonwealth | NSW | Narrow question |
| --- | --- | --- | --- |
| `revival` | s 7(1), (2)(a) | s 30(1)(a) | Does revival follow automatically? |
| `earlierOperation` | s 7(2)(b) | s 30(1)(b) | Is prior operation or qualifying past conduct protected? |
| `accrued` | s 7(2)(c) | s 30(1)(c) | Has the right, privilege, obligation or liability arisen? |
| `penalty` | s 7(2)(d) | s 30(1)(d) | Was a qualifying sanction incurred? |
| `proceedings` | s 7(2)(e) and closing words | s 30(1)(e) and closing words | Does the investigation, proceeding or remedy concern a protected matter? |
| `proofOfPastAct` | Outside this branch | s 30(2)(a) | Proof of an earlier act or thing |
| `savedInterest` | Outside this branch | s 30(2)(b) | Interests previously saved by the affected law |
| `amendmentOrValidation` | Outside this branch | s 30(2)(c) | An amendment or validation made by the affected law |
| `earlierSaving` | Outside this branch | s 30(2)(d) | Operation of an existing saving or transition |

`gated` checks scope first, displacement second and qualification last. A known displacement returns `specific` for separate analysis. NSW s 30(3) allows additional provisions to operate alongside the default. The mere presence of a specific provision does not establish displacement. The program leaves the extended scope of s 30(4) to the caller.

An unresolved gate returns `unknown` when reached. A failed scope or qualification returns `outside`. With all gates passed, the model returns `noRevival`, `preserved` or `outside` according to the subject. An unsupported separate Commonwealth branch does not establish the loss of protection. For example, s 7(2)(b) expressly includes amendments made by the affected Act or part. Consider that question under `earlierOperation`.

### Time boundaries

* `substitution` requires the link specified in NSW s 29. For a qualifying substitution with no override, the old provisions continue from repeal up to but excluding commencement of the replacement. On that commencement day the result changes to `replacement`. Before repeal the function returns `outside`. It does not infer the link from matching section numbers, evaluate revocation under s 29A or validate the supplied dates.
* `partTwo` uses the Part 2 commencement of 30 June 1987 described in *Worthing* at [7]. For an earlier injury, failure to meet the prior employer definition yields `oldEmployerExcluded` and missing evidence yields `unknown`. For an injury on or after commencement the earlier definition drops out of this timing question. Other controlling Schedule provisions require separate analysis. `temporallyCovered` cannot establish employment, compensation, jurisdiction or constitutional inconsistency.

## Reproduce the checks

Run from the repository root with the pinned Lean toolchain and Python.

```sh
lake build LexAustralis.Transitions LexAustralis.Library LexAustralis.Catalogue
python3 -m transitions.replay
```

[TransitionCheck.lean](../TransitionCheck.lean) emits one result per scenario. [Python](replay.py) computes an independent truth table and finite date intervals, compares every output in sequence and checks the [recorded result](evidence.json). The runner stops on the first differing, extra or missing row.

| Comparison | Enumeration | Outputs |
| --- | --- | ---: |
| Savings | 2 jurisdictions × 9 subjects × 27 fact assignments | 486 |
| Substitution | 5 query days × 5 repeal days × 5 start days × 9 fact assignments | 1,125 |
| Injury timing | 5 injury days × 5 start days × 9 fact assignments | 225 |
| Amendment transactions | 3 changes, each applied once and then repeated against the changed state | 6 |
| **Total** | **1,836 synthetic scenarios and 6 patch steps** | **1,842** |

The date examples use integers 0 through 4. They include simultaneous and reversed dates as software boundary tests. The [Lean proof audit](../TransitionAudit.lean) separately checks named results for arbitrary inputs satisfying their hypotheses, including the gap boundaries, the earlier employer test and the effect of an edit on untouched slots. The [library](../LexAustralis/Library.lean) and [catalogue](../LexAustralis/Catalogue.lean) check edition identity, decoding and catalogue key agreement. These checks cannot establish that a source is authoritative or legally applicable.

The amendment driver reads the [s 15AA receipts](../amendments/report.json) into one slot, initially empty. A before-value mismatch rejects a batch without publishing a partial result. Each stale repeat must fail and the next valid patch must succeed. Lean treats the digests as strings. The [separate reconstruction](../amendments/README.md) checks the underlying text against Commonwealth compilations. Neither the proof nor agreement on the finite examples independently validates the legal interpretation.

See the [NSW Admission Board transition](ADMISSION.md) for a separate 2026 consolidation and the [Lean text reconstruction](../amendments/README.md#independently-apply-the-edits-in-lean) for an additional check on the underlying Commonwealth strings.
