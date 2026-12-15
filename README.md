# Lean Australian Law

**Traceable sources. Executable rules. Checkable results.**

Lean Australian Law is a research library for Commonwealth and NSW legislation. It preserves selected source texts, expresses selected legal rules as programs, and checks properties of those programs with Lean and Python. Its purpose is to make a legal claim's source, dates, assumptions and calculation available for inspection.

**Status:** the source and model checks run. Complete current coverage, the legal meaning of every provision, and independent professional validation remain open. [Coverage and limits](docs/coverage.md)

[Why this matters for AI](docs/ai.md) · [Run the tutorial](docs/tutorial.md) · [Architecture](docs/architecture.md) · [Command reference](docs/reference.md) · [Verification](evidence/README.md) · [Vector figure pack](docs/figures/figures.pdf)

![Architecture: source capture and rule translation feed separate data and model checks before supported query results.](docs/figures/architecture.svg)

*Figure 1. The implemented local system. Source-to-model translation remains a separate legal-review obligation. [Editable source and caption](docs/figures/README.md#figure-1-source-model-and-result).*

## Why this is useful for AI

An AI assistant that answers a legal question needs more than a relevant passage. It must identify the applicable edition, distinguish the relevant dates, check exceptions and state the facts on which its answer depends. This project makes selected parts of that work executable and repeatable. A proposed answer can be checked against explicit model inputs, and missing evidence can remain visible. [Design and evidence](docs/ai.md)

An integration can use the existing command-line tools to ask a supported question and retain its exact result, source references and limits. **There is no deployed AI assistant, general legal-language compiler or unified service API here.** The [AI workflow](docs/ai.md#how-an-ai-application-could-use-the-tools) marks that application work as proposed. The project has not measured an improvement in AI accuracy, hallucination rate or professional time.

| An AI application could support | What works now | Essential limit |
| --- | --- | --- |
| Source and edition checks | Captured identifiers, version fields, source hashes and byte readback | An identifier match alone does not establish equal text or current legal force |
| Commencement questions | Conditional original-provision dates, exceptions and missing-input handling | Original-unit identity and membership are supplied facts |
| Historical research | Separate effective dates and information cutoffs; distinct reused provision identities | The event ledger is selected metadata, not complete historical law |
| Amendment review | Selected text-edit replays, savings conditions and discrepancy ledgers | General amendment reconstruction is incomplete |
| Constitutional research | Explicit premises and separate outcomes for inconsistency not established or a question not reached | Eight annotated issues are a research sample, not predictions for new disputes |

[Worked examples](docs/tutorial.md) show each distinction with actual commands. [The AI technical note](docs/ai.md) explains the design, related research and the evaluation still needed.

## Start here

You need Git, Python 3.11 or later, Make, and the pinned **Lean 4.35.0** toolchain available through Elan.

```sh
git clone --recurse-submodules https://github.com/45ck/lean-australian-law.git
cd lean-australian-law
lake build LexAustralis.ProvisionsData
python3 -m provisions.check --id act-2017-010 --original \
  --field domain=schedule --field schedule=4 --field clause=2 \
  --as-of 2017-12-01
```

The model returns a candidate original commencement date of **1 December 2017** for Motor Accident Injuries Act 2017 Schedule 4 clause 2. This example preserves an express exception to the earlier stage. Removing `--original` withholds the date. The flag asserts original-unit identity; the program cannot establish that assertion for the caller. [Sources, inputs and full output](docs/tutorial.md)

A Python-only example shows why a later Schedule 1 does not revive the earlier one:

```sh
python3 -m research.history NSW/1987-015/Sch1 2000-01-01 2000-01-01
python3 -m research.history NSW/1987-015/Sch1 2022-04-13 2022-04-13
```

## What is preserved and checked?

The measurements below describe different objects. They must not be added as a count of laws proved.

| Measurement | Recorded result | Evidence |
| --- | ---: | --- |
| Historical source texts imported from compiled Lean modules | 34,359 texts / 245 modules | [Archive receipt](whole/objects.json) |
| Additional captured current Act editions | 448 editions / 504 XHTML parts / 200 modules | [Text readback](current/packed.json) |
| Image bytes preserved for those editions | 1,788 assets / 12 modules | [Asset readback](current_assets/proof.json) |
| Conditional original commencement profiles | 175 profiles, plus one delegated Coal handler | [Scope and comparison receipt](provisions/evidence.json) |
| Lean–Python provision comparisons | 103,031 outputs / 17 audited proofs | [Verification](provisions/README.md) |
| Positive Commonwealth reference replay | 204,407 checks | [Replay receipt](corpus/replay.json) |
| Independent professional reviews | 0 | [Validation boundary](docs/coverage.md) |

Generated full-text Lean volumes, downloaded EPUB/PDF files and build objects stay in local caches. The repository contains their generators, pinned selectors, hashes and receipts. [Reproduction and source requirements](docs/reference.md)

## Read the documentation by purpose

| Your purpose | Start here |
| --- | --- |
| Understand the project and its AI use | [AI technical note](docs/ai.md) |
| Learn by running real examples | [Tutorial](docs/tutorial.md) |
| Select a command and understand its output | [Reference](docs/reference.md) |
| Understand the architecture and proof boundary | [Architecture and assurance](docs/architecture.md) |
| Inspect every coverage measurement and open gap | [Coverage](docs/coverage.md) |
| Reproduce checks or add a model | [Contributor guide](docs/contributing.md) |
| Reuse or edit a figure | [SVGs, PDF and editable sources](docs/figures/README.md) |
| Inspect the original upstream comparison | [Comparison method](docs/method.md) |

## Verify the checkout

```sh
make verify
make docs-check
```

The core checks use Python's standard library and the pinned Lean toolchain. `make verify` also needs both upstream submodules; initialise an existing checkout with `git submodule update --init`. Source replays and full source-object builds need the separate local inputs described in the [command reference](docs/reference.md). Figure regeneration has optional rendering dependencies; checking the committed figures does not.

[The verification record](evidence/README.md) distinguishes kernel-checked proofs, bounded model checks, software tests, source comparisons and legal review. The [full coverage chapter](docs/coverage.md) retains the unresolved statewide tables, undated PDFs, pending amendments and unsupported provision records.

## Upstream credit

* [Isaacus and Umar Butler’s Open Australian Legal Corpus](https://doi.org/10.57967/hf/2833) supplies the historical Commonwealth and NSW extracts via a mirror. See [mirror attribution and licence](inventory/FULL.md).

* [chaitanyarahalkar’s australia-lean](https://github.com/chaitanyarahalkar/australia-lean/tree/82e5af1d5fd1c55c742222e23c77df9c91d45eeb) supplies the CC0 kernel, the generated Commonwealth data and one comparison export.
* [l0cka’s lean-aus-law](https://github.com/l0cka/lean-aus-law/tree/d203d72efe5a38d7e363e1699e230690b8cf1ee3) supplies a second Commonwealth audit for comparison. The source stays in its own repository.
* The [Federal Register](current/README.md#attribution), [NSW Parliamentary Counsel and Parliament](nsw_inventory/README.md), and [Gazette notices preserved by Trove](appointments/README.md) supply the additional primary-source observations. The external Cut The Red Tape inventory is a discovery comparison, not an authority on legal force.

[Attribution and rights](THIRD_PARTY.md) · [Source hashes](sources.lock.json) · [Verification record](evidence/README.md)

## Author

Built by [Calvin Kennedy](https://calvinkennedy.com/?utm_source=github&utm_medium=readme&utm_campaign=lean-australian-law), an independent software developer in Newcastle, Australia. I help people finish and ship software they've already started, including apps built with AI tools.

## Research purpose

This project separates two questions. **What explains the behaviour, and where does that explanation fail?** A reproducible finding, including a null result, has scientific value even without an immediate application.

**Who benefits, and who can retain that value?** Follow the evidence across industries. Treat software as one possible tool. Demand for it can grow, shift to a service or disappear. The evidence can justify changing the business model or pursuing no opportunity.

A proof can expose ambiguity in a rule while leaving the historical source unresolved. Record both outcomes and compare automated reconstruction with expert review.

## Emergent properties

**Can individually correct amendments produce an incorrect consolidated rule?** [DISC-001 · #2](https://github.com/45ck/lean-australian-law/issues/2) is an open research question. Permute commencement and cross-reference order in small fixtures. Compare the composed text with independently checked dated editions.

Use a detected conflict to prioritise source review. Preserve unknowns and require legal review before reliance. See the [discovery protocol](emergence/README.md) and [evidence register](emergence/register.json).
