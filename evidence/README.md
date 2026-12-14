# Verification record

Run on 14 December 2026 in a Linux workspace with Python 3.12.16. The reproducible checks run locally. There was no hosted CI or automatic publishing step.

## Documentation and fresh-checkout release on 14 December 2026

The integrated `make verify` passed **305 Python test executions across 13 suite invocations**, the Lean builds and audits, the model comparisons and the upstream replay of **204,407 positive references with zero discrepancies**. The new `make docs-check` target also runs all **16 documented CLI examples**, including seven that execute Lean. The [complete output](documentation-verify-2026-12-14.txt) and [run manifest](documentation.json) identify the commands, environment, input hashes and limits. These counts measure different checks; they are not a count of legally correct provisions.

The tutorial exposed a fresh-checkout failure: the Coal adapter and isolated provision runner required an untracked repository cache directory to exist. Both now use system temporary directories. The [named regression](../provisions/regression.json) fails on the old directory requirement and passes on the fix. This is the fifth provision defect control. The executable tutorial also rejects an integer where a JSON boolean is expected; its [record](../docs/examples.json) includes the observed failure of ordinary Python equality and the passing strict JSON comparison.

The [documentation check](../docs/check.py) verifies local Markdown destinations, heading anchors and non-empty image descriptions. The [final documentation replay](documentation-check-2026-12-14.txt) records the results after the figure corrections. The [figure manifest](../docs/figures/build.json) binds four standalone SVGs, a four-page vector PDF and nine temporal-query results to their source inputs. All four PDF pages were visually inspected; a missing execution-error arrow label was corrected before the final documentation replay. These checks do not establish full accessibility conformance, source authenticity, legal correctness or an improvement in AI performance.

The [AI technical note](../docs/ai.md) distinguishes implemented commands from proposed AI integration. The [coverage report](../docs/coverage.md) preserves the measured source scope and the open work. No new source corpus build or independent professional legal review is claimed by this documentation release.

## Current-source and provision release on 14 December 2026

These results were published in [revision 2441fe5](https://github.com/45ck/lean-australian-law/commit/2441fe5ad8ee42680cffeb9447155585e09f0dbf). Its integrated `make verify` passed **304 Python test executions across 13 suite invocations**, the Lean builds, axiom audits and separate model comparisons. The upstream replay checked **204,407 positive references with zero discrepancies**. The [complete command output](verify-2026-12-14.txt) and [run manifest](continuation.json) record the checks. Repeated bounded cases and different kinds of comparisons are separate measures; their sum is not a count of laws proved.

| Checked property | Final local result | Evidence |
| --- | --- | --- |
| Current Act text survives compilation and import | 448 EPUBs, 504 XHTML definitions, 200 Lean modules; 372,300,302 framed bytes reproduced | [Capture](../current/capture.json) · [Readback](../current/packed.json) |
| Image bytes and source identity survive import | 1,788 assets in 12 Lean modules; 16,970,894 decoded bytes reproduced | [Typed assets and proof](../current_assets/proof.json) |
| Current-version metadata is classified consistently | 51,712 observed records, all 64 finite flag combinations and five audited proofs | [Model receipt](../current/checks.json) |
| Unregistered versions are kept separate from predecessors | 281 pairs; 323 amendment reasons from 191 distinct amending titles | [Pending-version ledger](../current/pending.json) |
| NSW inventory differences remain visible | 1,927-ID union, 327 membership differences and 13 new discovery IDs | [Inventory receipt](../nsw_inventory/receipt.json) · [Source findings](../nsw_inventory/evidence.json) |
| Original commencement notices bind to the correct editions | Eleven notices located, ten bound; 48 Lean queries; two numbered publication copies and one identity crosswalk | [Notice evidence](../appointments/evidence.json) |
| Original provision selectors respect scope and exclusions | 175 profiles, 266 rules, 103,031 Lean–Python comparisons, 96 source fixtures, 17 audited proofs | [Receipt](../provisions/evidence.json) · [Research attempts](../provisions/attempts.json) |
| Retrospective validation distinguishes event, review and knowledge dates | 13,292 comparisons and ten audited proofs | [Receipt](../retrospective/results.json) · [Observed old-code failure](../retrospective/regression.json) |

The final integrated event ledger returns **5,041 conditional candidate dates** before provision selection. Of 298 portion-dependent records, 175 have profiles and one uses the existing Coal handler. The profiles include 161 complete original source partitions and 14 partial partitions. The remaining 122 have no executable handler. A complete original partition assumes the unit existed in the original Act and has the supplied membership; it does not establish later amendment origin or current force.

The [four provision regressions](https://github.com/45ck/lean-australian-law/blob/2441fe5ad8ee42680cffeb9447155585e09f0dbf/provisions/regression.json) expose a dropped express exception, a heading treated as a body provision, an invented Division label and a truncated original-history block. Each defective implementation failed its named test, and the same test passed on the final implementation. All 110 automatically classified single-date histories now have complete captured Original legislation → Amending legislation boundaries. The [image regressions](../current_assets/tests.json) separately reject a lost image, changed bytes and wrong source identity. The current-source regressions reject title-level substitution for an edition, ignored pending amendments, latest/current confusion and a dropped second spine document.

The Coal test first ran against published revision `a47e82db375b452a8e256b3f683fc20ddd5198be`. It returned a negative result for the conditional reach of validation to an earlier act after assent. The fixed model returns the expected positive result when the past-act and Commonwealth-power predicates are supplied as true. The model still withholds unsupported predicates. This is a verified correction to the encoded rule, not a finding that any actual act is legally valid.

The final `make archive-rules BOOKS=../books` also passed. It replayed the historical scans, selected source comparisons, all thirteen new notice/publication edition joins, four source PDF hashes and the provision capture checks. Its [complete output](archive-rules-2026-12-14.txt) is separate from the ordinary offline suite. The current text and image receipts above record the complete compiled-source readbacks performed for this release.

The historical 245-module archive remains a separate collection. The new text and image imports do not establish agreement with authorised PDFs, legal meaning or current application. Four authoritative NSW statewide tables remain inaccessible, all 70 captured PDF compilation dates remain unknown, pending amendments are not fully reconstructed, and **zero independent professional reviewers** have assessed these models.

## Earlier verification on 14 December 2026

These results belong to [revision a47e82d](https://github.com/45ck/lean-australian-law/commit/a47e82db375b452a8e256b3f683fc20ddd5198be). Later results above supersede the two changed measurements linked below.

The public `make verify` passed **210 Python tests** across 12 suites. The default Lean build completed 39 jobs. The upstream replay again checked 204,407 positive references with no discrepancy. The additional checks below exercise separate properties. Their counts overlap and should not be added to obtain a number of laws proved.

| Checked property | Local result | Evidence |
| --- | --- | --- |
| All archive definitions survive compilation and import | 245 modules, 34,359 definitions, 952,865,372 bytes. SHA-256 matches the archive. | [Reader and rerun](../whole/README.md#generate-ordinary-lean-sources) |
| Commencement expressions and statutory defaults | 66,703 archive scenarios, 756 default cases, 105 express appointment cases, 13 proofs audited | [Lean dependencies and digests](../starts/evidence.json) |
| Recorded date inputs | 34,359 evaluations with no caller facts. 5,031 candidate dates | [Earlier outcomes](https://github.com/45ck/lean-australian-law/blob/a47e82db375b452a8e256b3f683fc20ddd5198be/events/outcomes.json) |
| NSW parliamentary signals | 2,247 outputs and four proofs | [Receipt](../statewide/proof.json) |
| NSW membership transitions | 2,187 assignments across six fields, five proofs | [Receipt](../chronology/interim.json) |
| NSW tenancy amendments | 10,160 outputs and ten proofs | [Receipt](../savings/receipt.json) |
| Duration and uncertain revocation | 10,080 answers and five proofs | [Receipt](../provenance/evidence.json) |
| Repeal timing | 3,054 comparisons and six proofs | [Receipt](../repeals/receipt.json) |
| Retrospective validation in two jurisdictions | 4,544 comparisons and seven proofs | [Earlier receipt](https://github.com/45ck/lean-australian-law/blob/a47e82db375b452a8e256b3f683fc20ddd5198be/retrospective/results.json) |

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
