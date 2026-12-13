# How the Admission Board transition works in this model

The [30 June 2026 consolidation, pp 20–21](https://lpab.nsw.gov.au/documents/rules/nsw_admission_board_rules_2015_30_june_2026.pdf#page=20) supplies the inputs to [Admission.lean](../LexAustralis/Admission.lean). We model each numbered rule of Part 13 and the adjacent rule 116. The [published source hash](../register/agency.json) identifies the exact PDF. These are research interpretations of those provisions in isolation.

| Rule | Question | What the result leaves open |
| --- | --- | --- |
| 113A(1)–(2) | Does prior office continue, and who has the qualified transition duty? | The listed groups are the two committees, five subordinate bodies and Executive Officer specified there. The Board is included in the duty separately. The model assumes prior status under the specified rules and leaves practicability and compliance unevaluated. |
| 114(1) | Does a student’s pass under one of the four named earlier regimes trigger corresponding credit? | A separate mapping must identify the corresponding subject. Failure of this test does not prevent another basis for credit. |
| 114(2) | Did a student pass Preliminary or receive credit for it before 1 May 1993? | A positive result records Legal Institutions plus one unspecified rule 53(b) exam. It never selects a particular exam or maps Legal Institutions to a modern name. See [rules 53–54, pp 10–11](https://lpab.nsw.gov.au/documents/rules/nsw_admission_board_rules_2015_30_june_2026.pdf#page=10). |
| 115(1)–(2) | Does the person consider they suffered special prejudice caused by the transition? Was a decision recorded on an application under this rule? | A basis to apply is distinct from the Board’s discretionary action. No decision is inferred. Conditional, unconditional, declined, pending and missing are separate. |
| 116(1)–(3) | Must a form be published? Do the supplied online steps satisfy this form requirement? Is a required original still outstanding? | Payment or suitable arrangements cannot replace missing information. A missing required original remains a separate obstacle even when the online step succeeds. Rule 117 and other conditions need separate checks. |

For 113A the model groups wording variants of the 2005 rules under the supplied prior-status predicate. For 114(2) supply a valid calendar date encoded as YYYYMMDD and tied to the qualifying event. Use separate evaluations for separate records. For 116, the no-fee input means no fee is prescribed. A waiver, conflicting evidence or a contested arrangement needs prior assessment. Passing a condition cannot decide admission or registration.

## Verification

```sh
lake build LexAustralis.Admission
python3 -m transitions.admission
```

The [Python comparator](admission.py) evaluates all ordinary Boolean assignments for missing facts. It reports a definite result only when all completions agree. The [Lean implementation](../AdmissionCheck.lean) uses three-valued operations. The test checks 30 office and duty rows, 45 corresponding-credit rows, 108 Preliminary rows, 45 discretion rows and 741 form-related rows. All [969 results](admission.json) matched. These rows are enumerated examples of the model, with no observed applicants or statistical accuracy claim.

The [axiom audit](../AdmissionAudit.lean) covers six declarations. Replacing the strict date comparison with an inclusive comparison broke the cutoff proof. Restoring the original compiled successfully. The smallest positive example that exposes the change has student status, a pass and a date of 1 May 1993. The correct model does not award the special credit on that day.
