# Reference: query commands and result contracts

**TL;DR** Use the module that matches the question. Preserve `null`, scope labels, dates and source fields in any downstream answer.

**Intent** Supply exact identifiers and evidence.  
**Being** The project exposes command-line modules that emit JSON.  
**Telos** Make a bounded result reproducible and reviewable.

This reference describes the commands exercised by [examples.py](examples.py) and recorded in [examples.json](examples.json). Start with the [tutorial](tutorial.md) for a guided sequence. Run all commands from the repository root with Python 3.11 or later.

## Runtime and evidence

| Command | Calls Lean? | Uses a live source request by default? |
| --- | --- | --- |
| `python3 -m provisions.check --id …` | Yes, for supported provision queries | No |
| `python3 -m research.history …` | No | No |
| `python3 -m current.census --id …` | No | No |
| `python3 -m current.pending --id …` | No | No |
| `python3 -m authority.benchmark --issue …` | No | No |
| `python3 docs/examples.py` | Yes; builds the provision module first | No |
| `python3 docs/examples.py --python-only` | No | No |

Lean queries require the version in [lean-toolchain](../lean-toolchain), currently **4.35.0**, and this build:

```sh
lake build LexAustralis.ProvisionsData
```

The listed examples need no historical text archive, raw source cache or upstream submodule. They read committed ledgers and rules. A current-version result means current **in the captured observation**, not a new finding about today. The [current census](../current/census.json) records response times. Hashes detect changed local inputs; they do not authenticate a publisher or prove a legal interpretation.

## Original provision commencement

Implementation: [query and runner](../provisions/check.py), [input model](../provisions/model.py), [Lean evaluator](../LexAustralis/Provisions.lean), [source manifest](../provisions/data.json).

```text
python3 -m provisions.check --id ID [--original]
    [--field NAME=VALUE ...] [--as-of YYYY-MM-DD]
```

| Input | Contract |
| --- | --- |
| `--id` | Exact profile ID, such as `act-2017-010`. This is not a title search. An unsupported ID returns a null candidate and a reason. |
| `--original` | Caller asserts established identity in the original enactment. Omission withholds the date. The flag is not evidence by itself. |
| `--field` | Repeat for each established membership fact. Names are listed below; values are exact strings. Duplicate names and unrecognised names fail validation. |
| `--as-of` | Optional comparison day. It changes the date-reached Boolean, not the candidate commencement date. It is not an evidence cut-off. |

Fields are `domain`, `part`, `division`, `section`, `subsection`, `schedule`, `clause`, `subclause`, `item`, `extent`, `paragraph` and `chapter`. Supported domains are `body` and `schedule`. A `heading` or missing domain gives an unknown result; other domain values are rejected. Omitted membership stays unknown. Published labels are literal: Privacy Part 4 Division 1 uses `part=4` and `division=1`; some other Acts publish dotted Division labels.

The evaluator requires enough supplied information to resolve every relevant selector. An unresolved selector, a blocked original unit, or conflicting selected dates withholds the result. The caller must establish that the provision exists and belongs to the supplied Part or Division. Current or substituted text cannot acquire original status merely by adding the flag.

| Main output | Meaning |
| --- | --- |
| `candidate_day` | Conditional original commencement date, or `null`. |
| `commencement_date_reached` | `true` or `false` when both dates are available; otherwise `null`. This is not a force or applicability decision. |
| `edition` | Historical archive edition used to join the profile to its commencement clause. |
| `original_unit_asserted`, `fields` | Caller-supplied assumptions returned for review. |
| `sources`, `source_note`, `limit` | Source links, translation explanation and scope limits. |

The current [coverage receipt](../provisions/evidence.json) records 175 profiles: 161 complete original source partitions and 14 partial partitions. Completeness here concerns the source's original commencement partition, conditional on unit identity and membership. It does not mean complete legal semantics. One further archive record has the Coal route below; 122 of the 298 portion records remain unsupported.

### Coal retrospective route

Implementation: [adapter](../provisions/routes.py), [existing Coal model](../retrospective/Coal.lean).

```sh
python3 -m provisions.check --id C2004A00800 --original \
  --knowledge-as-of 2002-04-04 --as-of 2002-01-01 \
  --identified --otherwise-effective
```

This ID selects a different output contract. `--knowledge-as-of` is the review/evidence cut-off. `--as-of` supplies the event day. `--identified` and `--otherwise-effective` assert the corresponding proclamation premises; missing premises remain unknown. The route returns `candidate_day`, `commonwealth_scope`, `nsw_scope` and an explicit limit.

The recorded example returns candidate `2002-01-01` but both scope fields remain `null`: the CLI has not supplied the separate past-act and power evidence. Moving the cut-off to `2002-04-03` withholds the candidate. The model's pre-validation `commonwealth_scope: false` means that validation route is unavailable at that cut-off; it is not a finding that the past act was unlawful. There are no CLI flags here for all Commonwealth and NSW power premises. See [retrospective documentation](../retrospective/README.md) before using the lower-level model.

## Historical event selection

Implementation and ledger: [history.py](../research/history.py), [changes.json](../research/changes.json).

```text
python3 -m research.history KEY EFFECTIVE KNOWN
```

Both dates must be canonical `YYYY-MM-DD`. `KEY` is an exact ledger address, for example `NSW/1987-015/Sch1`. The selection is the latest event for that key with `effective` and `known` dates no later than the supplied dates. Recorded source coverage also limits the effective day.

| `state` | Meaning |
| --- | --- |
| `outside_scope` | No supported key/source or the effective day exceeds recorded source coverage. |
| `no_visible_event` | The key is supported, but no event meets both date limits. |
| `repealed` | The selected event is a recorded repeal. |
| `commencement_recorded` | The selected event records commencement. |
| `version_recorded` | The selected event is an insertion, amendment or replacement. |

The output includes `event`, `source`, both query dates, a ledger digest and a limitation. Inspect `event.id` and `event.kind` when an address is reused. These are historical metadata states; they do not decide savings or application to facts. `known` is a source-availability proxy in the ledger, not personal knowledge.

## Current version metadata and pending amendments

Implementation: [census.py](../current/census.py), [pending.py](../current/pending.py). Source receipts: [census](../current/census.json), [pending ledger](../current/pending.json).

```text
python3 -m current.census [--id TITLE_OR_REGISTER_ID]
python3 -m current.pending [--id TITLE_ID]
```

`current.census` accepts an exact title or registered version ID. It returns a `records` array; no match gives an empty array. With no ID, it returns aggregate metadata counts. Each matching row includes the captured source flags and a derived `assessment`:

| Assessment | Meaning in the metadata gate |
| --- | --- |
| `filter_conflict` | The row does not have both the requested current and in-force flags. |
| `unregistered_current` | The current row has no registered version ID. |
| `unincorporated_amendments` | A registered row reports pending amendments. |
| `current_not_latest` | The current row is not the latest registered row. |
| `register_id_present` | The registered ID occurs in the historical archive. |
| `register_id_absent` | The registered ID does not occur in that archive. |

Classification follows the order shown in [assessment](../current/census.py). For example, an unregistered current row can also report pending amendments. An ID match does not verify rectification number, source-file equality or legal operation. The output explicitly reports those limits.

`current.pending` returns the captured current row, its latest registered predecessor, reported amendment reasons, `current_text_available` and `amendment_application`. An unrecorded pending title returns JSON `null`; that does not establish that the title has no pending amendments. With no ID, the command returns aggregate counts. The ledger exposes dependencies and does not execute edits. The [source-acquisition guide](../current/README.md#reproduce-the-source-acquisition) documents explicit cache/fetch operations; ordinary queries do not update the observation.

## Annotated court issues

Implementation and inputs: [benchmark.py](../authority/benchmark.py), [issues.json](../authority/issues.json), [graph.json](../authority/graph.json).

```text
python3 -m authority.benchmark --issue ISSUE [--as-of YYYY-MM-DD]
python3 -m authority.benchmark --trace DECISION [--kind KIND ...]
    [--as-of YYYY-MM-DD]
python3 -m authority.benchmark --check
```

Issue and decision names are exact annotation keys, such as `nucoal-copyright` and `duncan`. Without `--as-of`, the query uses the graph's recorded observation date. A cut-off before the decision returns `unknown`; it does not reconstruct the legislation in force at the cut-off.

| `result` | Meaning within the encoded historical issue |
| --- | --- |
| `not_reached` | The recorded question did not require determination on those facts. |
| `not_established` | The supplied premises do not establish the encoded inconsistency argument. |
| `inconsistent` | The supplied premises satisfy the model's direct or field-inconsistency route. |
| `unknown` | The issue is unrecorded, the decision is after the cut-off, or the premises are insufficient. Inspect `reason` when present. |

Successful issue replay includes the citation, pinpoint, judgment URL, manual annotation, effective inputs and `sensitive_to_removal`. The last field lists individual known premises whose removal changes the encoded result. It is not an explanation of every legal cause. Citation tracing returns one shortest recorded path per reachable decision; edge kinds distinguish principles, comparisons, companion matters, history and submissions. Missing paths do not establish absence from the wider case law. The [authority guide](../authority/README.md) states the sample and review limits.

## Use from an AI tool runner

Implemented now: a process can invoke an exact CLI argument list and parse JSON. For example, after the Lean build:

```python
import json
import subprocess

argv = ["python3", "-m", "provisions.check", "--id", "act-2017-010",
        "--original", "--field", "domain=schedule", "--field", "schedule=4",
        "--field", "clause=2", "--as-of", "2017-12-01"]
result = json.loads(subprocess.check_output(argv, text=True))
```

Run this from the repository root. An AI can use the returned evidence to explain a supported date, request missing membership facts, distinguish a reused address, identify an unbuilt current version, or retain a court's `not_reached` outcome. Keep the source, query assumptions and limitations in the answer. A `null` or `unknown` is a result to preserve, not a prompt to guess a date or legal outcome.

A stable hosted API, automatic natural-language source translation and autonomous legal interpretation would require additional work. The internal Python functions are implementation details, not a documented service contract. Compiled source text and image assets do not supply executable semantics for every law.

## Replay the documentation

```sh
python3 docs/examples.py
python3 docs/examples.py --python-only
```

The first command runs all 16 recorded examples; the second runs nine Python-only examples. The script checks explicit material outcomes, exact command arguments apart from the interpreter location, complete stdout/stderr hashes, and pinned local source/data hashes. It compares JSON values with their types preserved: integer `1` cannot satisfy expected `true`. A recorded control fails with ordinary Python equality and passes with the strict comparison, including nested values. The script ignores environment-specific interpreter paths when comparing a replay. Each CLI also checks its referenced data pages. This is an observed example receipt, not an exhaustive proof suite.

The [fresh-checkout regression](../provisions/regression.json) records the old failure when a repository temporary directory was absent and the fixed Coal and isolated-program runs. Both use system temporary directories. It does not require or create a raw source cache.

Use `python3 docs/examples.py --record` only after reviewing intentional code, data or expectation changes. It rewrites `docs/examples.json` after all examples pass. The focused proof and regression commands remain in the [provision package](../provisions/README.md#run), [research package](../research/README.md#try-to-break-the-result) and [authority package](../authority/README.md#run-from-the-repository-root).

## Build and verification targets

The [Makefile](../Makefile) is the executable definition. Source-cache targets are separate from ordinary verification.

| Command | Purpose | Extra inputs |
| --- | --- | --- |
| `make verify` | All ordinary integrated code checks | Lean and both pinned upstream submodules |
| `make test` | Core Python tests and defect controls | Python |
| `make proofs` | Selected Lean modules, axiom audit and 61 cross-check rows | Lean |
| `make research` | Inventory, authority and temporal/evidence models | Lean and committed data |
| `make expanded` | Metadata, dates, text edits, transitions and catalogue | Lean and relevant pinned sources |
| `make extensions` | Event, edition, proclamation, savings, repeal and retrospective checks | Lean and committed data |
| `make continuation` | Current-source receipts, inventories, notices and provision selectors | Lean and committed data |
| `make compare` | Pinned upstream comparison | Both upstream submodules |
| `make replay` | Positive Commonwealth reference replay | `upstream/australia-lean` |
| `make docs-check` | Local links, figure fingerprints and actual tutorial commands | Lean; no source cache or renderer needed |
| `make figures` | Regenerate SVGs and vector PDF | Graphviz, matplotlib and PyMuPDF |
| `make archive-rules BOOKS=local/books` | Historical source scans and selected source comparisons | Historical archive, Gazette/PDF and provision capture caches |
| `make archive BOOKS=local/books` | Check all historical declarations | [Prepared historical source data](../whole/README.md) |
| `make rebuild-objects BOOKS=local/books JOBS=1` | Generate, compile and re-import the historical modules | Prepared archive; substantial local storage |
| `make current-sources` | Replay current-source acquisition receipts | Populated `current/.cache` |
| `make current-objects` | Compile and import all captured XHTML and images | Pinned EPUBs in `current/.cache` |
| `make inventory-replay` | Replay the original publisher sample and identifier comparison | [Inventory inputs](../inventory/README.md) |

For current source preparation, see the [acquisition guide](../current/README.md#reproduce-the-source-acquisition) and [asset importer](../current_assets/README.md). For the 245-module historical build, see [whole/README.md](../whole/README.md). Full sources and generated volumes are local artifacts; the normal Git checkout contains their generators, metadata and receipts.
