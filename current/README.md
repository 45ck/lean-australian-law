# Current versions and captured Act sources

This collection separates a Register identifier match from a checked source file. The Federal Register can publish a rectification under the same registered version ID. An old text with that ID is therefore not proof that the current file is identical.

## The current-version observation

On 14 December 2026, the Versions endpoint returned **51,712** distinct records for the query `isCurrent eq true and status eq 'InForce'`. All returned records had both requested flags. The 104 pages returned the same reported total and no duplicate title IDs. This collection includes Gazette and other Register material as well as Acts and instruments. Its size is not a count of substantive laws.

The earlier [three-list observation](../events/README.md) contains 32,571 positive title IDs. Every one has a corresponding current-version observation. Their current registered identifiers compare with the historical archive as follows.

| Earlier list | Current register ID found in archive | Current register ID absent | Current version has no register ID | Total |
| --- | ---: | ---: | ---: | ---: |
| Acts | 4,206 | 447 | 146 | 4,799 |
| Legislative instruments | 21,748 | 2,291 | 128 | 24,167 |
| Notifiable instruments | 2,159 | 1,440 | 6 | 3,605 |
| Total | 28,113 | 4,178 | 280 | 32,571 |

The first column establishes an identifier match only. Historical rectification selection and equality with the current file remain unverified. The last column before the total describes an unregistered current version, not a missing network response. The latest registered predecessor is a different version and cannot fill that gap.

The [census receipt](census.json) pins every page, its observation time and its exact version rows. Observation times span several minutes. The API does not supply an atomic snapshot token. A hash detects a change to a captured response; it does not authenticate the publisher or validate a legal conclusion.

## Separate later observations

Eight current-version IDs with Act or instrument identifier shapes were outside the earlier three lists. A separate [Title lookup](additions.json) confirmed three Acts and five legislative instruments with positive flags. The three Acts are the National Health Act 1953, New International Tax Arrangements (Managed Funds and Other Measures) Act 2005, and Civil Law and Justice (Omnibus Amendments) Act 2015. The five instruments have registration timestamps on 14 December 2026.

These later observations do not explain the earlier eight-row title-list shortfall. That shortfall comprised seven absent returned rows and one returned record with a negative flag. The new records come from a later observation window and a different endpoint. The National Health Act's current compilation adds one further missing Act identifier to the acquisition selection. The other two Act identifiers already occur in the historical archive.

## Capture selection and format

The acquisition selects all **448** registered current Act version IDs that are absent from the historical archive after the supplemental lookup. This includes 185 Acts absent from the earlier title selection and 263 updated editions of already represented Acts. It does not download an old predecessor for an unregistered current version.

For each selected Act the pipeline records the returned current version and its name. It then checks document title, register ID, version start, retrospective start, document type, format, volume and rectification number. All observed volumes must be present. Where the metadata exposes more than one rectification for the same volume, the pipeline selects the greatest observed rectification number and retains that number in the fixed download URL. This is a dated observation, not a perpetual claim of latest status.

Each complete EPUB receives a byte count, SHA-256 and HTTP response time. Every ZIP member receives a separate byte count and digest. The reader follows the package spine, preserves every XHTML file byte-for-byte, and rejects missing assets, duplicate spine references, unlisted HTML, invalid UTF-8 and paths outside the package. It does not convert tables into prose or discard HTML attributes. Formula alternative text remains part of the XHTML.

The [capture manifest](capture.json) and individual `acts/` receipts make the selection and file identity reviewable. Raw source files stay in the local cache. The [text importer](pack.py) creates namespace-separated Lean `Document` definitions for each spine part. The definition IDs include the registered edition, format, document number, volume, rectification and part number. The [separate asset importer](../current_assets/README.md) handles the image bytes with an explicit binary type. Rendering and interpretation of the images are separate tasks.

Storing XHTML, alternative text and image bytes in Lean does not formalise what those provisions require. It also does not prove that an EPUB agrees with the authorised PDF. The [Federal Register documentation](https://www.legislation.gov.au/acts) and the legislation itself remain the sources for legal use.

The final compiled readback checked **200 text modules and 504 XHTML definitions**, reproducing **372,300,302 framed bytes** with SHA-256 `c53ff75f727fbb4c5348f38fb30062ec1d15e312713d64394e4c4751273cdd95`. The separate image readback checked **12 modules, 1,788 assets and 16,970,894 decoded bytes**. These counts overlap the same 448 EPUBs and must not be added as separate laws.

## Unregistered current versions and amendments

Across the full version observation, **281** current records have no registered version ID. One is outside the earlier three lists. The [pending-version ledger](pending.json) pairs all 281 with their latest registered predecessors. It records **323 source-reported amendment reasons from 191 distinct amending titles**. Each pair retains the named source provisions and the two different version dates.

For example, the Register's current record for Judiciary Act 1915 has a start in 1920 and no register ID. Its latest registered predecessor is the original 1915 text. The current record cites section 3 of the Judiciary Act 1920 as an amendment reason. The query exposes this dependency and withholds a current text. It does not claim to have applied the amendment.

The ledger is a reconstruction input. Every entry states `current_text_available: false` and `amendment_application: not_reconstructed`. Reproducing the list of amendment reasons is distinct from replaying those edits, resolving savings or establishing current legal operation.

## Queries and ordinary checks

Run from the repository root with the pinned Lean toolchain on PATH. Ordinary checks use the standard Python library and the committed receipts.

```sh
python3 -m current.census
python3 -m current.census --id C1901A00002
python3 -m current.additions
python3 -m current.pending --id C1915A00004
python3 -m current.acquire
python3 -m current.check
python3 -m unittest current.test_census current.test_acquire current.test_pending -v
```

The Lean metadata model and an independent finite specification agree on all 64 flag combinations. Each of the 51,712 observed rows is checked against those results. Five audited theorems cover identifier-match preconditions, pending amendments, current/latest confusion and missing identifiers. These are properties of the metadata gate, not findings about the validity or meaning of legislation.

Named regressions reproduce three faulty classifications: accepting an old compilation because the Act title exists, ignoring pending amendments, and treating the latest registered text as current. A fourth regression drops a second EPUB spine document. Each faulty implementation fails its named test, and the final implementation passes that same test. The [check receipt](checks.json) records these outcomes and source hashes.

## Reproduce the source acquisition

Retain the original responses and headers for exact replay. The following commands read a populated cache. The text build compiles each generated module serially, imports the stored values with kernel trust level zero, and compares every emitted byte with the source frames. The import also rejects use of the historical archive's declaration namespace.

```sh
python3 -m current.census --cache current/.cache
python3 -m current.additions --cache current/.cache
python3 -m current.pending --cache current/.cache
python3 -m current.acquire --cache current/.cache
lake env python3 -m current.pack current/.cache current/.cache/lean --compile
```

Use `--fetch` to obtain absent responses. Use a fresh cache for a new observation. Source data and response timestamps can change. The check must report those differences. Review them before using `--record` to replace local expected evidence. Metadata batch filenames in the Act capture include their query hashes so a changed selection cannot reuse an old batch silently. Downloads are bounded to three concurrent requests, with size limits and retries.

For a fresh environment, first build `LexAustralis.Library` and `ObjectCheck.lean` as described in the root instructions. The [packed receipt](packed.json) records the actual final import. A passing source import does not assess a provision's existence, commencement, repeal, application, interpretation or legal validity.

The text runner makes up to four attempts after a process is killed by the operating system. It discards partial output before retrying. With `--resume`, an existing object is reused only after its complete byte readback matches the pinned source frame. This recovered a shared-memory interruption during verification. The final receipt covers every module; it does not count a skipped or interrupted import as a pass.

## Attribution

Source material © Commonwealth of Australia, Office of Parliamentary Counsel. [Federal Register data sharing and reuse terms](https://www.legislation.gov.au/help-and-resources/using-the-legislation-register/data-share-and-reuse). We selected and compared metadata, pinned source files and represented the captured content in Lean. The API is live and subject to change. The source observations and their limits must travel with any derived dataset.
