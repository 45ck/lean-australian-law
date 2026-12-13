# Lean Australian Law

This project uses Lean 4 and Python to check references in Australian legislation, replay historical amendments and test selected Commonwealth–NSW conflicts. It is independent research. A proof establishes a property of the encoded model. Legal interpretation, commencement in a particular matter and the effect of transitional provisions require separate review.

## Coverage on 14 December 2026

Lean can import all **34,359 historical legislative texts** from 245 generated modules. The [commencement model](starts/README.md) recognises 5,341 candidate expressions. It supplies 5,031 conditional dates. **No claim of complete current coverage or legal correctness follows from a successful build.**

| Question | Verified result | Inspect or reproduce |
| --- | --- | --- |
| Which texts are available? | 32,143 Commonwealth and 2,216 NSW records. Every body and version key survived import. | [Build the archive](whole/README.md) · [Object receipt](whole/objects.json) |
| Which Commonwealth titles matched? | 29,447 of 32,571 observed positive IDs at title level, including five supplemental heading matches. The API reported eight more records. | [Register reconciliation](events/README.md) |
| How broad is the NSW index? | 12,821 candidate keys across dates and stages. The 1,892-item December menu is a separate observation. Four official in-force tables remain unverified. | [12,275 assented bill records](nsw_current/README.md) · [Tabling and unproclaimed reports](statewide/README.md) · [Menu](register/README.md) |
| What makes a date uncertain? | 298 clauses need a portion, 11 lack an appointment date and one has conflicting assent evidence. Another 29,018 texts have no supported expression. | [Query a date](starts/README.md) · [All withheld candidates](events/outcomes.json) |
| What about the undated NSW PDFs? | 71 published edition dates cover 50 identifiers. None fixes the date of the exact text captured for any of the 70. | [Edition evidence](editions/README.md) · [Duration counterexample](provenance/README.md) |
| Which amendments can we replay? | Three Commonwealth s 15AA changes matched. Of 31 NSW Board comparisons, 24 matched, two differ in spacing or punctuation and five require review. | [Commonwealth](amendments/README.md) · [Five NSW editions, rule 67 and fees](chronology/README.md) |
| What can the rules do? | Test all 24 start dates in one NSW tenancy amendment schedule, selected savings, later validation of past acts and 102 paired start and repeal boundaries. | [Tenancies](savings/README.md) · [Coal industry](retrospective/README.md) · [Repeals](repeals/README.md) · [Earlier examples](transitions/README.md) |
| What else was checked? | 76 bills, 41 Admission Board PDF links and seven Gazette issues. These have separate source types. | [Supplement](whole/SUPPLEMENT.md) · [Drafting cues](register/OPERATIONS.md) |

## Try two historical questions

From a local checkout with Python 3.11 or later, run

```sh
python3 -m research.history NSW/1987-015/Sch1 2000-01-01 2000-01-01
python3 -m research.history NSW/1987-015/Sch1 2022-04-13 2022-04-13
python3 -m authority.benchmark --issue nucoal-copyright
```

The [first example](research/README.md) distinguishes repeal from the later reuse of the same schedule number. The [second](authority/README.md) shows why a question the Court did not need to decide must stay separate from one it rejected.

## Earlier benchmarks

| Question | Result | Evidence |
| --- | --- | --- |
| How much NSW material is indexed? | 2,216 historical records in the selected collection. All 1,855 texts available in both sources matched. 70 PDF records lack a document date despite a dated URL. | [Data and limits](inventory/FULL.md) · [Publisher sample](inventory/README.md) |
| Can we separate an effective date from an information cutoff? | 16 recorded events across three Acts. The implementations agree on 9,009 date queries. | [History and examples](research/README.md) · [Ledger](research/changes.json) |
| How do we test constitutional arguments? | Eight annotated issues from six High Court judgments. Nine judgments and 11 citations in the graph. | [Issue model and limitations](authority/README.md) · [Graph](authority/graph.json) |
| Does compilation preserve the meaning of the rule expression? | Lean proves this for the defined expression language. Python and the Lean machine agree on 1,024 evidence combinations. | [Compiler](LexAustralis/Reasoning.lean) · [Check results](research/evidence.json) |
| Do the successful Commonwealth references in the upstream model point to the recorded provisions? | The independent Python reader checked 204,407 references across 5,302 structured titles. | [Full replay](corpus/replay.json) · [Method](corpus/README.md) |
| Do the two Commonwealth projects flag the same section pairs? | 105 shared pairs. Of these, 59 have one row per side and matching parsed designators. | [Counts](evidence/comparison.json) · [Exclusions](docs/method.md) |
| What does Lean recheck locally? | The indexed Constitution structure, the Acts Interpretation Act 1901 reference list of 64 entries, historical NSW references and a commencement rule. | [Proofs](LexAustralis.lean) · [Dependencies](evidence/axioms.json) |
| Can a NSW reference select a Commonwealth provision over a local provision with the same number? | The historical example resolves one federal reference and eleven local references. Removing the federal target gives an unknown result. | [Source spans and procedure](nsw/README.md) |
| Does the model reproduce a known commencement date? | For the original NSW s 81 and Schedule 1, it returns 1 September 1987. A replacement schedule is outside this rule. | [History and sources](nsw/HISTORY.md) · [Lean](LexAustralis/Commencement.lean) |

The Commonwealth replay checks the generated positive reference set. Its result says nothing about uncaptured references or omitted laws. The local Lean proof of Commonwealth references covers a selected subset of the upstream data. The NSW collection is a historical research corpus. It cannot establish the complete law in force today. The issue labels and legal premises came from the same reading of each judgment. They remain unreviewed.

## Start here

With Git, Python 3.11 or later, Make and Lean 4.35.0 available through Elan, run

```sh
git clone --recurse-submodules https://github.com/45ck/lean-australian-law.git
cd lean-australian-law
make verify
```

For an existing checkout run `git submodule update --init` first. The default Python checks use the standard library. Optional [NSW source replay](inventory/FULL.md) uses DuckDB and a local source cache. With the toolchain installed, `make test proofs` works without the submodules. The full comparison and replay require both pinned checkouts. The replay indexes all generated units in memory.

| Command | Purpose |
| --- | --- |
| `make test` | Run regression, boundary and mutation tests |
| `make proofs` | Compile the selected Lean modules, check axiom dependencies and compare Lean with Python on 61 rows |
| `make research` | Run the inventory, authority and time tests, audit 15 more Lean declarations and compare 10,033 rows |
| `make expanded` | Check NSW source metadata, dates, text changes, savings, admission rules and the compiled catalogue |
| `make extensions` | Run event, edition, proclamation, savings, repeal and retrospective validation comparisons |
| `make rebuild-objects` | Generate, compile and re-import 245 volumes using local source data |
| `make archive-rules` | Repeat full-text scans and historical source comparisons with the local archive and Gazette cache |
| `make archive` | Check every historical definition using [local source data](whole/README.md) |
| `make inventory-replay` | Recheck the 19 cached [publisher pages](inventory/README.md) and 1,855 identifiers offline |
| `make compare` | Verify pinned inputs and reproduce the comparison |
| `make replay` | Recompute the upstream reference check and compare its input hash and totals |
| `python3 nsw/commencement.py` | Show the historical rule output and its scope boundary |

## Upstream credit

* [Isaacus and Umar Butler’s Open Australian Legal Corpus](https://doi.org/10.57967/hf/2833) supplies the historical Commonwealth and NSW extracts via a mirror. See [mirror attribution and licence](inventory/FULL.md).

* [chaitanyarahalkar’s australia-lean](https://github.com/chaitanyarahalkar/australia-lean/tree/82e5af1d5fd1c55c742222e23c77df9c91d45eeb) supplies the CC0 kernel, the generated Commonwealth data and one comparison export.
* [l0cka’s lean-aus-law](https://github.com/l0cka/lean-aus-law/tree/d203d72efe5a38d7e363e1699e230690b8cf1ee3) supplies a second Commonwealth audit for comparison. The source stays in its own repository.

[Attribution and rights](THIRD_PARTY.md) · [Source hashes](sources.lock.json) · [Verification record](evidence/README.md)

## Author

Built by [Calvin Kennedy](https://calvinkennedy.com/?utm_source=github&utm_medium=readme&utm_campaign=lean-australian-law), an independent software developer in Newcastle, Australia. I help people finish and ship software they've already started, including apps built with AI tools.
