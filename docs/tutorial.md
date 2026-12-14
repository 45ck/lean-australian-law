# Tutorial: ask five bounded legal research questions

**TL;DR** These commands return recorded evidence and selected model results as JSON. They do not turn arbitrary legal text into executable law.

**Intent** Ask a precise question with an identified source and date.  
**Being** The repository has separate CLIs for commencement, history, version metadata and annotated court issues.  
**Telos** Keep the answer, source and unresolved conditions together.

## Before you start

Run commands from the repository root. Use Python 3.11 or later. The provision examples also need the pinned Lean 4.35.0 toolchain on `PATH`:

```sh
lake build LexAustralis.ProvisionsData
```

The examples use committed metadata and rules. They do not need the full historical archive, source caches or upstream submodules. The history, current-metadata and court commands below do not call Lean. See the [command reference](reference.md) for exact input and output contracts.

## 1. Ask when an expressly excluded clause commenced

Ask about original Schedule 4 clause 2 of the NSW Motor Accident Injuries Act 2017:

```sh
python3 -m provisions.check --id act-2017-010 --original \
  --field domain=schedule --field schedule=4 --field clause=2 \
  --as-of 2017-12-01
```

Selected output:

```json
{
  "original_unit_asserted": true,
  "candidate_day": "2017-12-01",
  "commencement_date_reached": true
}
```

The [first proclamation](https://legislation.nsw.gov.au/view/pdf/asmade/sl-2017-497#page=1) excludes that clause. The [remaining-provisions proclamation](https://legislation.nsw.gov.au/view/pdf/asmade/sl-2017-638#page=1) supplies the later date. The [profile and source manifest](../provisions/data.json) records the translation. The JSON also returns the archived edition, supplied fields, source URL, explanation and limits.

Repeat the command with `--as-of 2017-11-30`. The candidate remains `2017-12-01`; `commencement_date_reached` becomes `false`. That Boolean compares dates. It does not establish present legal force or application to a case.

Now remove `--original`, leaving the other arguments unchanged. Both result fields become `null`. The flag asserts that the queried unit existed in the original enactment and that its identity is established. The CLI cannot establish those facts for you. Removing `--field clause=2` also returns `null`: Schedule 4 contains units with different start dates. These are required evidence boundaries, demonstrated in the [recorded examples](examples.json).

## 2. Keep Part and Division labels literal

For original Privacy and Personal Information Protection Act 1998 section 34, supply Part 4 and Division 1 as separate fields:

```sh
python3 -m provisions.check --id act-1998-133 --original \
  --field domain=body --field part=4 --field division=1 \
  --field section=34 --as-of 1999-02-01
```

The observed candidate is `1999-02-01`, with the date reached. Do not replace `division=1` with an invented `division=4.1`. The selector compares published labels literally. The caller must establish the supplied membership; the program does not infer a section's Part from its number. See the [selector contract and sources](../provisions/README.md#selector-contract).

## 3. Distinguish a retired schedule from reuse of its number

These Python-only commands query the NSW Interpretation Act 1987 event ledger:

```sh
python3 -m research.history NSW/1987-015/Sch1 2000-01-01 2000-01-01
python3 -m research.history NSW/1987-015/Sch1 2022-04-13 2022-04-13
```

The positional dates mean **effective day**, then **information cut-off**.

| Query day | Observed `state` | `event.id` | `event.kind` |
| --- | --- | --- | --- |
| 2000-01-01 | `repealed` | `retired-schedule` | `repeal` |
| 2022-04-13 | `version_recorded` | `new-schedule` | `insert` |

The address `Sch1` is reused. The selected event identifies the later insertion separately. The [16-event ledger](../research/changes.json) and its [source explanation](../research/README.md#source-ledger) cover historical metadata, not the full text or savings. A query for `2023-01-01` returns `outside_scope` because this source's recorded coverage ends on `2022-12-21`.

To see why the two dates matter, run:

```sh
python3 -m research.history C2011A00129/Sch3-Pt1 2011-02-22 2011-11-02
python3 -m research.history C2011A00129/Sch3-Pt1 2011-02-22 2011-11-03
```

The first returns `no_visible_event`. The second returns `commencement_recorded`, with effective date `2011-02-22` and recorded knowledge date `2011-11-03`. The cut-off uses the ledger's source-availability proxy. It is not a claim about what a person actually knew.

## 4. Inspect a pending current version

```sh
python3 -m current.census --id C1915A00004
python3 -m current.pending --id C1915A00004
```

These commands read the captured Federal Register observation of 14 December 2026. They do not make a new web request. For the Judiciary Act 1915, the recorded fields are:

| Field | Observed value |
| --- | --- |
| Current `registerId` | `null` |
| Current version `start` | `1920-10-30T00:00:00` |
| `assessment` | `unregistered_current` |
| Latest registered predecessor `start` | `1915-05-01T00:00:00` |
| Predecessor `isCurrent` | `false` |
| `current_text_available` | `false` |
| `amendment_application` | `not_reconstructed` |

The pending record names Judiciary Act 1920 section 3 as an amendment reason. It does not apply that amendment. An AI can use this result to identify a reconstruction task. It must preserve the missing current text instead of presenting the predecessor as current. The [metadata receipt](../current/census.json), [pending ledger](../current/pending.json) and [version explanation](../current/README.md#unregistered-current-versions-and-amendments) give the evidence and limits.

## 5. Preserve a court question that was not reached

```sh
python3 -m authority.benchmark --issue nucoal-copyright --as-of 2015-04-15
```

Selected output:

```json
{
  "result": "not_reached",
  "cite": "[2015] HCA 13",
  "pin": "[52]–[53], [55]",
  "sensitive_to_removal": ["live"]
}
```

The [annotation](../authority/issues.json) records that the agreed facts did not establish the asserted copyright or ownership. It points to the [official judgment](https://www.hcourt.gov.au/sites/default/files/eresources/2015/HCA/13.pdf#page=32). `not_reached` preserves that procedural limit; it does not report a rejection on the merits.

Change the cut-off to `2015-04-14`. The result becomes `unknown`, with reason `decision after cutoff`. The CLI replays manually encoded premises. It does not read a new dispute, assess later treatment, or predict a judgment. See the [court model](../authority/README.md).

## Reproduce the observations

```sh
python3 docs/examples.py
```

The script builds the provision module, executes **16 actual CLI queries**, checks selected dates and unknown-result boundaries, and compares complete output hashes with [examples.json](examples.json). Seven queries call Lean. To run the nine Python-only examples:

```sh
python3 docs/examples.py --python-only
```

The receipt records exact arguments, selected output fields, environment details, source-code hashes and data-manifest hashes. A control shows that the checker rejects integer `1` in place of JSON `true`, and `0` in place of `false`. The script also checks Coal validation immediately before and on the recorded validation-evidence date; a candidate date does not supply the missing Commonwealth or NSW power evidence. The [fresh-checkout regression](../provisions/regression.json) confirms that the Coal adapter and isolated provision runs need no repository cache directory.

An AI with repository and process access can run these same commands, parse the JSON, and explain the result with its source and limits. Automatic legal-text translation, a hosted API and an autonomous legal agent are not implemented by these examples. See [the reference](reference.md#use-from-an-ai-tool-runner) for the available integration boundary.
