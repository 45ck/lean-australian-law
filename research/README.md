# What changed, and when could we have known?

For a historical question, supply both an effective date and an information cutoff. The first asks which event took effect by that day. The second limits the materials the model may use. These are separate inputs even when their values coincide.

```sh
python3 -m research.history C2011A00129/Sch3-Pt1 2011-02-22 2011-11-02
python3 -m research.history C2011A00129/Sch3-Pt1 2011-02-22 2011-11-03
python3 -m research.history NSW/1987-015/Sch1 2000-01-01 2000-01-01
python3 -m research.history NSW/1987-015/Sch1 2022-04-13 2022-04-13
```

The first query has no visible event. Moving the cutoff by one day reveals a commencement backdated to February. The NSW queries return a repeal and a distinct insertion. The earlier Schedule 1 stays retired. Querying beyond the recorded coverage date gives `outside_scope`.

## Source ledger

[16 events](changes.json) describe the identity of a provision or its recorded commencement. The cutoff is a research proxy using assent or, for the appointed NSW start, the Gazette date. It does not measure when anyone first learned of the change. The ledger records neither a person's circumstances nor the full statute text.

| Authority | Question checked | Limit |
| --- | --- | --- |
| [NSW Interpretation Act 1987, history p 3](https://legislation.nsw.gov.au/view/pdf/inforce/2022-12-21/act-1987-015/lh#page=3), [p 11](https://legislation.nsw.gov.au/view/pdf/inforce/current/act-1987-015/lh#page=11), [p 4](https://legislation.nsw.gov.au/view/pdf/inforce/current/act-1987-015/lh#page=4), [p 17](https://legislation.nsw.gov.au/view/pdf/inforce/2022-12-21/act-1987-015/lh#page=17) | Original Schedule 1, repeal by 1999 No 85 Sch 4, insertion by 2022 No 8 Sch 5.6[2]. See the [1987 calculation](../nsw/HISTORY.md). | Schedule identity through 21 December 2022. The links marked current can change. |
| [Commonwealth Acts Interpretation Act 1901, endnotes 3 and 4](https://www.legislation.gov.au/C1901A00002/2024-12-11/2024-12-11/text/original/epub/OEBPS/document_1/document_1.html) | Addition of s 15AA in 1981, amendment in 1984, substitution in 2011, addition of s 15AB in 1984. Compare [the earlier compilation](https://www.legislation.gov.au/C1901A00002/1981-06-12/1981-06-12/text/original/pdf#page=14). | Event identity through 11 December 2024. The application provisions of the amending Acts require separate study. |
| [Tax Laws Amendment (2011 Measures No. 6) Act 2011, s 2(1)](https://www.legislation.gov.au/C2011A00129/asmade/2011-02-22/text/original/pdf#page=6) | Nine commencement table entries, including the reported outcome of the condition in item 4 and retrospective item 5. | Table as made through its last stated commencement date. The model takes the resolved date and does not evaluate a hypothetical failure of the condition. |

[Python](history.py) rejects duplicate identities, ambiguous same-day order and inconsistent operation sequences. It selects the latest eligible event by date. [Lean](../LexAustralis/Temporal.lean) scans newest first, keeping a repeal as an explicit marker. The input adapter establishes order. Lean proves that any selected event is present and eligible. Inserting a future, unseen or unrelated head cannot change the result. An eligible head overrides the tail, including on repeal.

A receipt includes the query, source, event, limitation and a digest of the whole input. Recompute it with `verify(data, receipt)` against a trusted loaded ledger. Editing the query or source requires another review. The digest detects a change to the supplied ledger. It cannot establish that a transcription was correct.

## How the issue model works

[Lean](../LexAustralis/Reasoning.lean) records support and opposition separately. Neither bit means missing evidence. Both bits mean conflicting evidence. A missing exception cannot be assumed false. Conjunction needs both supports, while opposition to either conjunct is sufficient. Merging sources retains each side of a disagreement.

The [section 109 benchmark](../authority/README.md) asks whether a live issue has an applicable Commonwealth rule and either direct impairment or both an exhaustive federal scheme and overlap. That formula is a small, reviewable abstraction. The judgments supply the characterisations. An issue the Court did not reach stays separate from an unsuccessful argument.

The compiler accepts atomic claims, negation, conjunction, disjunction and evidence merging. The proof covers every expression, fact assignment, starting stack and instruction continuation in this language. The stack machine explicitly fails on underflow. The correctness theorem excludes that failure for a compiled expression run alone. The irrelevance theorem lets an absent premise change arbitrarily without changing the result. These guarantees concern the specified language. A mistranslated statute can still compile correctly.

## Try to break the result

```sh
make research
```

The [check](check.py) audits 15 declarations, compiles expressions and compares 1,024 combinations against a separate Python bit calculation. The 243 rows without competing evidence also use the court benchmark evaluator, whose tests check every complete extension. For time, the runner combines the day before, on and after each distinct effective date and information cutoff across all keys and an absent key. Those 9,009 comparisons exercise the selection function, including dates beyond the public query window. They measure implementation agreement. They are not 9,009 legal determinations.

[Reproduction record](evidence.json) · [Lean driver](../ResearchCheck.lean) · [Three historical fault injections](control.py) · [Court disposition fault](../authority/control.py)
