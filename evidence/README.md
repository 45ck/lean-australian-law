# Verification record

Run on 14 December 2026 in a Linux workspace with Python 3.12.16. The reproducible checks run locally. There was no hosted CI or automatic publishing step.

## Latest verification on 14 December 2026

The public `make verify` passed **210 Python tests** across 12 suites. The default Lean build completed 39 jobs. The upstream replay again checked 204,407 positive references with no discrepancy. The additional checks below exercise separate properties. Their counts overlap and should not be added to obtain a number of laws proved.

| Checked property | Local result | Evidence |
| --- | --- | --- |
| All archive definitions survive compilation and import | 245 modules, 34,359 definitions, 952,865,372 bytes. SHA-256 matches the archive. | [Reader and rerun](../whole/README.md#generate-ordinary-lean-sources) |
| Commencement expressions and statutory defaults | 66,703 archive scenarios, 756 default cases, 105 express appointment cases, 13 proofs audited | [Lean dependencies and digests](../starts/evidence.json) |
| Recorded date inputs | 34,359 evaluations with no caller facts. 5,031 candidate dates | [Outcomes and unresolved keys](../events/outcomes.json) |
| NSW parliamentary signals | 2,247 outputs and four proofs | [Receipt](../statewide/proof.json) |
| NSW membership transitions | 2,187 assignments across six fields, five proofs | [Receipt](../chronology/interim.json) |
| NSW tenancy amendments | 10,160 outputs and ten proofs | [Receipt](../savings/receipt.json) |
| Duration and uncertain revocation | 10,080 answers and five proofs | [Receipt](../provenance/evidence.json) |
| Repeal timing | 3,054 comparisons and six proofs | [Receipt](../repeals/receipt.json) |
| Retrospective validation in two jurisdictions | 4,544 comparisons and seven proofs | [Receipt](../retrospective/results.json) |

The three [commencement regressions](../starts/test_regression.py) first returned unknown for a late default proclamation, missed the next-day calculation for F2019L01021 and reported 4 June 1989 for the conflicting Quorum Act record. The same tests passed after the fixes. The [retrospective test](../retrospective/test_check.py) also caught an injected look-ahead error at row 268. Source ambiguity and interpretation errors can persist even with perfect software agreement.

The optional archive runs repeated the kernel check, all start and repeal scans, tenancies, retrospective sources, the 70-record edition comparison and five Gazette comparisons. Run `make archive-rules BOOKS=local/books` after [preparing the archive](../whole/README.md) and [caching the five Gazette issues](../provenance/README.md#replay). The [44-PDF replay](../chronology/README.md) reproduced 512 observations despite extraction warnings. The full [Federal Register](../events/README.md) and registration response caches also reproduced their receipts. Raw responses contain material excluded from this repository. These replays require access to the original inputs. The ordinary verification works from the committed evidence and pinned submodules.

## Inputs

[The source manifest](../sources.lock.json) pins two Git revisions, four data files and the vendored subset. [The replay digest](../corpus/baseline.json) covers the generated positive reference inputs separately.

## Checks

| Command | Observed result | Limit |
| --- | --- | --- |
| `make test` | 25 Python tests passed in three suites. All five targeted mutations failed their named test and the corrected copies passed. | Includes a bounded comparison over 320 synthetic positions, statuses and endpoint combinations. |
| `make compare` | Both source revisions and all specified file digests matched. [Counts](comparison.json) reproduced. | The editions can differ. |
| `make replay` | [204,407 checks](../corpus/replay.json) passed. All 13 summary measurements reconciled. | Runs a separate Python predicate on the published data. |
| `lake build` | The initial 22-job local Lean 4.35.0 build succeeded. | Only the imported subset and local theorems are built. |

The first pass counted inactive units with active ones. The six resulting mismatches led to [a two-unit regression test](../corpus/test_replay.py) and a corrected count. The reader retains 29,169 inactive units when it checks targets. The remaining 170,985 units are marked in force in the upstream representation.

## Separate upstream check

In a disposable checkout of [lean-aus-law at d203d72e](https://github.com/l0cka/lean-aus-law/tree/d203d72efe5a38d7e363e1699e230690b8cf1ee3), the following checks passed using its own Lean 4.16.0 toolchain and Python with the upstream dependencies available.

```sh
PYTHONPATH=python python3 -m unittest discover -s tests
lake build AusLaw
lake env lean AusLaw/SmokeTest.lean
```

This ran 13 upstream Python tests and built the kernel and smoke examples. One upstream unused-variable warning appeared in the theory smoke test. No full Federal Register harvest or generated proof rebuild was performed. Trying the CC0 kernel on the same older compiler failed at `String.ofList`. The public project therefore pins the CC0 project's own Lean version. Keep the two builds separate.

## Proof scope

[The axiom audit](axioms.json) covers twelve named declarations. Four have no axiom dependencies. The other eight use a subset of Lean's propositional extensionality, quotient soundness and classical choice. The audit rejects unapproved axioms, missing results and changes to the recorded dependency sets. It covers the listed declarations and their dependencies, not every theorem in both submodules.

`Ref.ok` checks that a source exists and that a target is marked live. The historical NSW inventory checks presence in a named version without requiring current force. Keeping these predicates separate lets the model refer to an old commencement provision without claiming that it governs a current event.

The independent Lean and Python implementations agreed on 61 outputs. These comprise 12 historical citation addresses and the full seven-by-seven matrix of two date inputs, including unknowns. The date calculation matched the recorded commencement of the original NSW provisions. See the [historical sources and assumptions](../nsw/HISTORY.md).

## Expanded checks

The [history and evidence audit](../research/evidence.json) adds 15 named declarations to the original 12. It compares 9,009 date queries and 1,024 compiled evidence rows with Python. The [court evaluator](../authority/README.md) also checks all 243 three-valued inputs against a completion oracle. Those are a subset of the 1,024 rows. Eight annotated cases cover four findings of inconsistency, two unsuccessful arguments and two questions left undecided.

Run `make checks` for the additional Python tests, including deliberate defects that leak a future event, reverse a repeal, skip a replacement or treat an unanswered legal question as a rejection. Each named test must fail on the broken version and pass on the original. Run `make research` to include Lean. See [the NSW comparison](../inventory/FULL.md) for separate source verification and reproduction requirements.

The original Python suites ran 61 tests in total, with 25 in `make test` and 36 in `make checks`. The nine explicit mutation controls are additional. The original Lean driver compares 61 rows separately, bringing the two Lean to Python comparisons to 10,094 rows. No result here estimates the accuracy of applying the law to new facts.

## Previous combined verification

On 14 December 2026, the expanded `make verify` completed in the Linux workspace. The 38-job Lake build and 115 Python unit tests passed. The earlier 61 tests are included. The independent Commonwealth reference replay again returned zero failures across 204,407 references. The six named audits cover 54 declarations. Their recorded dependencies are within the project's axiom allowlist.

| Additional comparison | Outputs | Reproduction |
| --- | ---: | --- |
| [Savings, timing and patch replay](../transitions/evidence.json) | 1,842 | `python3 -m transitions.replay` |
| [Individual NSW records](../dates/census.json) | 2,689 | `python3 -m dates.census` |
| [NSW Admission Board](../transitions/admission.json) | 969 | `python3 -m transitions.admission` |
| [Synthetic text edits](../amendments/lean.json) | 33 | `python3 -m amendments.lean_check` |

With the original 10,094 comparisons, this gives 15,627 output comparisons. These are heterogeneous checks, including rejected inputs. They do not measure legal accuracy. A separate [official s 15AA replay](../amendments/README.md) added 33 outputs, including the same deliberate corruption patterns on historical text. The [NSW replay](../amendments/new_south_wales/README.md) reproduces the rule 67 discrepancy. Poppler gave an optional content warning for the Eighth Amendment. The receipt covers extracted text only.

The [historical kernel run](../whole/README.md) rejected the wrong type, checked 34,359 declarations and matched the complete archive hash twice. A second [source run](../whole/SUPPLEMENT.md) checked 124 NSW source records with 123 unique PDF digests. The [location scan](../whole/locations.json) indexed 1,042,909 word matches in six groups. Repeated terms, headings and irrelevant senses are included. Full reconstruction of the law from these observations remains open.

The optional source runs require the pinned external inputs. The ordinary tests rely on committed data and synthetic fixtures. No reviewer has certified the legal readings.
