# Architecture and assurance

The repository has two related jobs: preserve selected legal source material, and evaluate selected interpretations of that material. The first does not establish the second. Both require a recorded source and a stated scope.

![C4 container view of source acquisition, formal rule inputs, local checks and query results.](figures/architecture.svg)

*Figure 1. Implemented local applications and file stores. [Editable DOT source](figures/architecture.dot) · [Print-ready vector pack](figures/figures.pdf).*

## Source data and executable rules

The acquisition programs select sources, record version and document selectors, and preserve their bytes. The current-source pipeline checks every EPUB spine member and image against a manifest. The generated text and binary assets use different Lean types. Object readback checks that the compiled definitions reproduce the pinned source. [Text pipeline](../current/README.md) · [Image pipeline](../current_assets/README.md)

Legal models are a separate input. Contributors encode rule scope, dates, exceptions and evidential requirements. The original-provision model, for example, evaluates explicit Part, Division, section, Schedule and clause selectors. The caller must establish that the queried unit existed in the original enactment and has the supplied membership. A later insertion with the same label needs its own origin. [Selector contract](../provisions/README.md#selector-contract)

Query commands load the supported data and models. Some query paths evaluate Python; selected paths compile or execute Lean. This is a local command suite, not a continuously running service. Bulk source downloads, generated volumes and compiled objects are outside ordinary version control. Compact manifests, annotations, code and verification records are committed. [Command and runtime reference](reference.md)

## A map of the implementation

| Concern | Main paths | Observable output |
| --- | --- | --- |
| Historical corpus and source preservation | `whole/`, `inventory/`, `ObjectCheck.lean` | Source catalogues, import and byte-comparison receipts |
| Current Commonwealth source observations | `current/`, `current_assets/`, `events/` | Current-version classifications, pinned EPUB members and missing-version records |
| NSW discovery and dates | `nsw_inventory/`, `nsw_current/`, `statewide/`, `appointments/`, `publication/` | Separate source observations, candidate dates and conflicts |
| Original commencement | `starts/`, `provisions/`, `LexAustralis/Start.lean`, `LexAustralis/Provisions.lean` | Conditional dates or withheld results |
| Time, amendments and transitions | `research/history.py`, `amendments/`, `savings/`, `repeals/`, `retrospective/` | Historical event selection and selected change/transition results |
| Evidence and constitutional questions | `authority/`, `LexAustralis/Reasoning.lean` | Explicit premises, dispositions, traces and model proofs |
| Verification | `evidence/`, package-specific receipts and `Makefile` | Reproduction commands, test results, axiom audits and defect evidence |

## The assurance obligations

| Question | Existing check | What that check cannot establish |
| --- | --- | --- |
| Is this the recorded source? | Version keys, selectors, hashes and pinned revisions | Authority or legal effect merely from a matching hash |
| Was the selected container preserved? | Page, member, spine and image checks; complete object readback | An omitted source outside the selection |
| Does the program follow the encoded model? | Formal theorems, axiom audits, separate implementations and regressions | Correctness of an interpretation shared by both implementations |
| Does the model represent the governing law for this question? | Source passages and explicit translation notes enable review | Independent legal approval; none has been completed |
| Does an AI application use the result correctly? | Runnable command examples and documented output contracts | End-to-end AI accuracy; no deployed integration has been evaluated |

These obligations are related, but one passing check does not discharge another. For example, a byte-perfect current Act capture cannot prove that the right transitional rule was selected for a historical dispute.

## Five places a claim can fail

**Inventory to current law.** A catalogue's membership or an API status flag does not establish a complete current text. A register ID can survive a rectification. The [census](../current/README.md) therefore reports identifier presence separately from checked file equality. An unregistered current version remains distinct from its registered predecessor.

**Source to date.** Assent, publication, registration, compilation and commencement are different events. Bind a date to the correct edition, trigger and scope. Preserve disagreements. The [notice package](../appointments/README.md) retains a publication/appointment conflict instead of silently selecting a day.

**Container to complete capture.** A successful download may still omit a page, EPUB spine part or referenced image. The [capture checks](../current/test_acquire.py) and [asset checks](../current_assets/test_assets.py) reject these failures.

**Compiled object to preserved source.** Importing a similarly named declaration is not enough. The reader checks namespace, ownership, count and complete bytes. Partial output from an interrupted process is discarded. [Historical reader](../whole/README.md) · [Current readback](../current/README.md)

**Model result to legal conclusion.** A supplied `--original` flag, Part membership or power premise is an input, not a legal finding. Unknown evidence, unresolved scope and a question not reached by a court have distinct meanings. A checked compiler theorem cannot settle those facts. [AI use and limits](ai.md)

## What counts as a proof, test or measurement?

A **Lean proof** establishes a named proposition under its definitions and axiom dependencies. A **model check** explores the states permitted by a specified finite model and bound. A **software test** exercises concrete inputs. A **source comparison** checks identified records or bytes. A **legal review** assesses the controlling sources, interpretation and application. The verification report names which of these occurred for each result.

The four figures are documentation artifacts. Figure 3 plots actual selector outputs; the other figures describe architecture, a proposed workflow and a datatype. None supplies new legal validation. Their [build manifest](figures/build.json) pins inputs and exports.
