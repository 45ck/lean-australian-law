# Why a legal AI system needs checkable models

**Technical note · 14 December 2026**

## Abstract

Lean Australian Law supplies source records and executable models for selected Commonwealth and NSW legal questions. An AI application could use these tools to make its source selection, dates, premises and calculation explicit. The immediate result is a claim that can be inspected and rerun. The repository does not establish that every encoded rule represents the governing law, and it has not measured an improvement in AI accuracy. This note describes the implemented capability, a proposed integration, and the evidence needed to assess that integration.

## The problem this project addresses

Consider an assistant asked whether a provision had commenced on a particular day. A passage containing a date is not enough. The assistant must establish which enactment and edition the passage concerns, whether the date covers the requested portion, whether an exception changes the result, and which later materials may be used for the historical question. The [commencement tutorial](tutorial.md) exposes these requirements as explicit inputs.

Retrieval can supply useful authorities while an answer still misstates their effect or attributes a proposition to a source that does not support it. Magesh and colleagues observed these problems in a preregistered study of commercial legal research products. Their results concern the tested US tasks, systems and observation periods; they are not a current Australian benchmark or a result for this project. [Primary study and published record](#sources)

The engineering response here is to make selected decisions reproducible. Instead of retaining only a generated sentence, retain the source identifier, model revision, query, input facts, exact result and limitations. A reviewer can then check a particular disagreement. This is the proposed use of the repository, not a measured claim that formalisation removes every AI error.

## What the existing code provides

| Layer | Implemented capability | What remains a separate obligation |
| --- | --- | --- |
| Source identity | Edition selectors, source hashes, capture manifests and compiled-byte readback in [current](../current/README.md), [assets](../current_assets/README.md) and [whole](../whole/README.md) | Authority, completeness, latest rectification and legal operation |
| Rule inputs | Explicit provision membership, dates and evidence fields in [provisions](../provisions/README.md) and [starts](../starts/README.md) | Whether those supplied facts are correct for the question |
| Conditional evaluation | Original commencement, selected savings and retrospective rules | Full application to a person's circumstances, later changes and judicial interpretation |
| Historical identity | Effective-time and information-cutoff queries in [history](../research/README.md) | Complete point-in-time statute reconstruction and actual human knowledge |
| Evidence representation | Separate support and opposition in [Reasoning.lean](../LexAustralis/Reasoning.lean) | Establishing the premises from source text or disputed facts |
| Implementation verification | Kernel-checked theorems, axiom audits, separate Python comparisons and defect regressions | Correctness of the source-to-model translation and independent legal validation |

There is no vector database, natural-language query service, automatic statutory translator or deployed agent in this release. The supported interfaces are the separate commands listed in the [reference](reference.md). Some commands use Python alone; selected provision queries also execute Lean. Their JSON shapes and status vocabularies differ.

## How an AI application could use the tools

![Proposed AI activity: prepare a supported query, run an existing CLI, preserve the exact result or gap, then explain it with evidence.](figures/ai-use.svg)

*Figure 2. Dashed amber actions are application work still to build. The existing command capabilities are shown in teal. [Editable source and full description](figures/README.md#figure-2-a-checkable-ai-workflow).*

An application would first identify a supported question. For the original commencement example, it must supply the instrument ID and the unit's Schedule and clause membership. The `--original` flag is an assertion by the caller. It is not evidence that the unit existed in the original enactment.

The application can then run the documented command as a fixed executable and argument list. It should check the exit code and parse the expected command-specific JSON contract. A failed process is an execution failure. A returned unknown is a model result. Neither should be replaced by a confident legal conclusion. [Executable examples and type checks](examples.py)

The answer shown to the user should preserve the result's qualification. For example: “The original-commencement model returns 1 December 2017 for this identified original clause. The query does not establish that the clause remains in force or applies to your facts.” The [recorded example](examples.json) supplies the real command, selected result fields, source/data fingerprints and full-output hash.

For an integration, retain this information alongside the generated prose:

1. Repository commit, command and exact arguments.
2. Instrument, edition and portion identifiers; supplied evidence and dates.
3. Exit code and unmodified command output.
4. Referenced source records and model-specific scope limitations.
5. The application's explanation and any later reviewer decision.

This is a proposed application record, not a common response schema implemented by every CLI. The current receipts are not portable Lean proof objects for each user-facing answer. Formal proofs cover named model properties; query outputs apply the implemented model to the supplied inputs.

## Why the dates must stay separate

![Nine event queries show that a recorded retrospective start is visible only after both its effect date and information cutoff permit it.](figures/two-clocks.svg)

*Figure 3. Computed from the actual event selector. [All nine queries](figures/temporal-data.json) · [Source ledger](../research/changes.json).*

The horizontal axis asks which event has taken effect by the queried date. The vertical axis limits which recorded evidence is visible. In this example, moving the cutoff changes the available historical event while the queried effective date stays fixed. A historical research assistant needs both inputs to avoid using a later record without disclosing that choice. The cutoff is the ledger's proxy; it is not a measurement of what a person knew.

The [Coal regression](../retrospective/README.md) shows a related risk. The former implementation used an event date where a later review date was needed. Lean and Python could agree while sharing that mistaken assumption. The correction separates event, review and knowledge dates. This is why implementation agreement and legal-model review are different tasks.

## Why missing evidence must stay visible

![Four values of the evidence datatype: neither support nor opposition, support only, opposition only, or both.](figures/evidence-states.svg)

*Figure 4. A schematic of the two-bit [evidence datatype](../LexAustralis/Reasoning.lean). These are not probabilities or legal dispositions.*

In the expression model, missing support does not imply opposition. Conflicting support can also be retained instead of being collapsed into a single Boolean. This lets a model expose the premise that requires review. The separate [court evaluator](../authority/README.md) also distinguishes `not_reached` from `not_established`: a court not deciding a question is different from an argument failing within the encoded analysis.

Do not assume that every module uses this four-state representation. The original-provision evaluator uses its own three-valued membership logic, and the historical selector has a separate status vocabulary. The [reference](reference.md) documents each contract.

## What Lean proves here

One example is the expression compiler theorem:

```lean
execute f (emit t []) [] = some [eval f t]
```

[`compiler_correct`](../LexAustralis/Reasoning.lean) states that the compiled stack-machine execution matches the expression evaluator for this defined language and fact assignment. It does not state that the facts are true or that the expression is the correct interpretation of a statute. The same boundary applies to a proof that an unknown selector withholds a date: the property concerns the formal selector and its inputs.

Lean's own documentation separates a valid proof of a formal statement from whether that statement expresses the intended meaning. It also distinguishes kernel checking, compilation and axiom inspection. The project pins Lean 4.35.0; the linked upstream manual is a moving reference, not the project's toolchain specification. [Lean validation](https://lean-lang.org/doc/reference/latest/ValidatingProofs/) · [Lean compilation](https://lean-lang.org/doc/reference/latest/Elaboration-and-Compilation/)

The repository does not provide a sandbox or validation service for arbitrary, unreviewed AI-generated Lean programs. A prospective AI integration should use the reviewed command surface described above. New legal encodings need the [contribution and review process](contributing.md).

## What this could enable

| Possible application | Existing foundation | Additional work before a defensible product claim |
| --- | --- | --- |
| A legal research assistant with reproducible intermediate results | Source records, temporal queries and selected conditional models | Query routing, source retrieval, interface design, legal review and independent evaluation |
| A provision commencement workbench | Original-provision selectors and source-backed exceptions | Broader coverage, original-unit membership evidence and later amendment origins |
| Amendment comparison and review | Selected text replays, source differences and transition rules | General amendment reconstruction, continuing acquisition and complete dependency tracking |
| Review of a proposed legal calculator | Explicit rules, proof obligations and defect controls | A legally reviewed domain model, real inputs, deployment assurance and prospective validation |
| Evaluation tasks for AI reasoning | Known defects, withheld cases and recorded source boundaries | A held-out, independently labelled benchmark with controlled source access |

These are possible uses of the components. They are not deployed capabilities or evidence of commercial demand. The public repository can be used without access to the separate private research programme.

## How to test whether an AI integration helps

The next empirical claim should be narrow: does a specified integration reduce a defined error on independently labelled, held-out tasks? Freeze the source corpus, model revision, prompts and model version before comparison. Include unsupported questions, wrong editions, replaced provisions, missing facts and conflicting evidence. Give each compared system the same permitted source access.

Compare an assistant using retrieval with the same assistant using retrieval plus these structured tools. Have independent reviewers assess both correctness and source support without seeing which condition produced each answer. Keep abstentions and unanswered questions in the denominator. Report source/edition errors, wrong conditional results, unsupported assertions, appropriate abstention, execution failures, reviewer disagreement and task time separately. This is a proposed protocol; no such study has been completed here.

The [coverage chapter](coverage.md) records the present limits. A large source corpus or an exhaustive finite test is not a substitute for that evaluation.

## Sources

| Primary source | Relevance and scope |
| --- | --- |
| Magesh et al., *Hallucination-Free? Assessing the Reliability of Leading AI Legal Research Tools*, JELS 22 (2025), 216–242. [Published record](https://law.stanford.edu/publications/hallucination-free-assessing-the-reliability-of-leading-ai-legal-research-tools/) · [2024 preprint](https://arxiv.org/abs/2405.20362) | Empirical motivation for checking correctness and support from cited sources. The tested US products/tasks and observation periods do not establish a rate for current Australian systems. |
| Lean project, [Validating a Lean Proof](https://lean-lang.org/doc/reference/latest/ValidatingProofs/) and [Elaboration and Compilation](https://lean-lang.org/doc/reference/latest/Elaboration-and-Compilation/) | Defines the distinction between formal meaning, proof checking and executable compilation. Consult the pinned project toolchain for commands. |
| Merigoux, Chataing and Protzenko, *Catala: A Programming Language for the Law*, ICFP 2021. [Paper](https://arxiv.org/abs/2103.03198) · [Authors' formalisation notes](https://github.com/CatalaLang/catala/blob/master/doc/formalization/README.md) | Related work on explicit scopes, defaults and exceptions in computational laws. Its formal proof has a specified translation boundary; it is not proof that all law can be translated automatically. Catala is not integrated into this repository. |

Primary sources checked on 14 December 2026. Statements about this project's capabilities are linked to its implementation and recorded evidence above.
