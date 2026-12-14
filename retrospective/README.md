# What can a later Act change about an earlier event?

The [Coal Industry Repeal Act 2001 (Cth), ss 2 and 4](https://www.legislation.gov.au/C2004A00800/asmade) made the start of the dissolution provision depend on a proclamation. [NSW s 3](https://legislation.nsw.gov.au/view/whole/pdf/inforce/2025-12-10/act-2001-107#page=6) defines the dissolution date by reference to the commencement of that particular federal subsection. A date for a different subsection cannot establish this one.

The [federal Validation Act, s 2](https://www.legislation.gov.au/C2004A00957/asmade/2001-12-31/text/original/pdf#page=6) received assent on **4 April 2002** and assigns **31 December 2001** to ss 3–5. [Section 4](https://www.legislation.gov.au/C2004A00957/asmade/2001-12-31/text/original/pdf#page=7) identifies the proclamation by the commencement day of 1 January 2002, signing on 20 December 2001 and absence of publication before 31 December 2001. It gives that proclamation the effect of timely publication. The model assumes the caller has verified all identifying conditions and effectiveness apart from this defect.

| Question | What the model returns |
| --- | --- |
| What could the 2002 Act establish on information available on 1 January 2002? | No date through this route. The validating Act was still in the future. |
| What date follows for the same event on the post-assent reading? | 1 January 2002 if the stated predicates hold. |
| Did the same commencement provision put s 6 into operation on 31 December? | No. Its own table row uses assent. Section 6 can address earlier conduct once operative. |
| Does validation automatically cure an unrelated defect? | No. The separate counterfactual must itself support validity. A missing premise returns unknown. |

[Section 6](https://www.legislation.gov.au/C2004A00957/asmade/2001-12-31/text/original/pdf#page=7) and [NSW Schedule 8 cl 1A](https://legislation.nsw.gov.au/view/whole/pdf/inforce/2025-07-22/act-2001-107#page=42) address acts done on the stated assumption. The [Lean functions](Coal.lean) take distinct power inputs for each legislature. The NSW route also requires evidence that the clause applies at the relevant time. For a historical query, only supply facts available by the information cutoff. The model treats assent as the earliest available date of the federal enactment. It cannot infer when a reader received it.

The output reports whether each route reaches the past act and, if so, preserves validity under the stated counterfactual. It does not adjudicate legislative power, the separate corporations power reading, property compensation, the actual proclamation, the history of the NSW insertion, conflict under s 109 or any party's rights.

## A past event and a later review

The first implementation used one day argument for two different questions. A January 2002 event reviewed after assent returned a negative Commonwealth route because the event preceded 4 April. That was inconsistent with the earlier-validity effect stated in section 6(2). Agreement with a Python model containing the same assumption did not expose the error.

`cthAt known reviewed eventDay` now separates the information cutoff, the review date and the event date. The federal route is available only when the review and information cutoff have reached assent. The event must already have occurred by both dates. Within that scope, the caller must establish that the event meets the statutory past-act definition and lies within Commonwealth power. An earlier event is not rejected merely because it predates assent. `cth known eventDay` is the ordinary case with review date equal to the information cutoff.

The regression `test_validation_reaches_earlier_act_after_assent` asks about the 1 January event using information at assent. It returned `N` against the earlier implementation and `Y` after the fix, with the same input and expected result. A separate review-before-assent query remains negative through this route. Unknown past-act or power predicates still withhold a positive result. The NSW route continues to require its own clause-applicability and power evidence.

## Reproduce

Run from the repository root.

```sh
python3 -m unittest retrospective.test_check -v
python3 -m retrospective.check
python3 -m retrospective.check --books local/books
```

The [comparison](check.py) checks eight section numbers including two invalid ones, 162 combinations for retrospective commencement and 13,122 paired jurisdiction scenarios against all Boolean completions of missing evidence. [Ten proof audits and source hashes](results.json) bind the 13,292 results. Removing the knowledge cutoff exposes a premature date at row 268. The corrected code passes the same test. The last command also checks four passages in three historical records, using zero-based character offsets. The NSW online cross-checks are separate editions.

Sources © Commonwealth of Australia and State of New South Wales. See [source licences and modifications](../THIRD_PARTY.md).
