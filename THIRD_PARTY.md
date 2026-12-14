# Attribution and sources

This is independent research. Neither upstream author nor any government has endorsed this project.

| Source | Pinned revision | How we use it |
| --- | --- | --- |
| [chaitanyarahalkar/australia-lean](https://github.com/chaitanyarahalkar/australia-lean) | [82e5af1d](https://github.com/chaitanyarahalkar/australia-lean/tree/82e5af1d5fd1c55c742222e23c77df9c91d45eeb) | Full Git submodule, plus fourteen unchanged Lean files in `AuLaw/`. We include the [CC0 1.0 dedication](AuLaw/LICENSE). |
| [l0cka/lean-aus-law](https://github.com/l0cka/lean-aus-law) | [d203d72e](https://github.com/l0cka/lean-aus-law/tree/d203d72efe5a38d7e363e1699e230690b8cf1ee3) | External Git submodule. The comparison reads the author's pinned results locally. We found no licence grant at this revision. We include no copy of its source or result rows in the parent tree. |

Both upstreams credit [lexifina/lean-us-law](https://github.com/lexifina/lean-us-law). [Lean Canadian Law](https://github.com/richardsondx/lean-canadian-law) inspired this project. Neither is an input to this build.

## Import boundary

[The source lock](sources.lock.json) records Git commits, toolchains and SHA-256 digests. Each imported Lean file keeps its upstream path. The seven kernel modules cover structures, indices, characters, words, faults, norms and logic. The remaining seven are the Constitution structure and index, the Acts Interpretation Act 1901 structure, index and reference list, and the two additional structure shards required by those references. The root `AuLaw.lean` is our import list. The rest of the upstream collection stays in the external checkout.

The upstream CC0 dedication applies to its own work. Statutory material has separate terms. The Commonwealth source is the [Federal Register of Legislation](https://www.legislation.gov.au/help-and-resources/using-the-legislation-register/data-share-and-reuse), © Commonwealth of Australia. Upstream identifies the Commonwealth material as [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Confirm individual document exceptions before further reuse. NSW legislative material is © State of New South Wales. The [NSW notes](nsw/README.md) identify the selected passages and transformations. See the [NSW copyright notice](https://legislation.nsw.gov.au/view/pdf/asmade/sl-1996-490). This repository is unofficial.

## Updating a source

Use a separate working branch. Review changes to rights, generated code, toolchain and input schema. Inspect changes to the two Git links, compare copied paths against the new commit, regenerate the digest records, and review the before and after counts. Preserve the old revision and record unmatched cases. Never assume that a moving `latest` link identifies the version used to generate a row.

## Additional evidence

The [historical inventory](inventory/README.md) identifies records from Isaacus and Umar Butler's [Open Australian Legal Corpus](https://doi.org/10.57967/hf/2833). See the inventory for the version, transformation, attribution and NSW notice. Legislative text from the dataset is excluded. [Change events](research/README.md) cite the legislation and historical notes used to encode them. [Decision records](authority/graph.json) link directly to official High Court of Australia judgments. The issue summaries and premise assignments are project annotations. No endorsement or independent legal review is implied.

## Full archive and NSW updates

The [archive attribution](whole/README.md#provenance-and-rights) extends the historical selection to Commonwealth records in Emm9625’s OALC-subsets, revision 06e1a2bb95d54ab3445eefa4e6f2661dedad2fad. The four [data pins](whole/inputs.json) identify exact inputs. Only compact factual keys, classes, byte lengths and verification metadata enter the catalogue. Generated texts stay local.

[Parliament of NSW, the NSW Data Analytics Centre and Cut The Red Tape](register/README.md#attribution) supply dated records and aggregate counts. [Board and Gazette observations](register/AGENCY.md) and [amendment comparisons](amendments/new_south_wales/README.md) use NSW agency publications, © State of New South Wales. The [s 15AA reconstruction](amendments/README.md) uses the Federal Register of Legislation. This project derives hashes, comparisons, locators and model inputs. It excludes source PDFs, Parquet files and generated full-text volumes from version control.

## Additional records checked on 14 December 2026

* © Commonwealth of Australia, Office of Parliamentary Counsel. [Federal Register data](https://www.legislation.gov.au/help-and-resources/using-the-legislation-register/data-share-and-reuse), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We selected metadata, resolved version links and produced date, coverage and discrepancy ledgers. See [events](events/README.md) and [registrations](federal/README.md).
* © State of New South Wales. [Parliamentary assents](nsw_current/README.md), [publication dates](publication/README.md), [Parliamentary records](statewide/README.md), [Gazette notices and Board editions](chronology/README.md) are condensed observations. The project records source links and comparison results. It does not distribute the original page or PDF files. Consult [NSW legislation](https://legislation.nsw.gov.au/) for the latest information.
* The historical texts, [edition comparisons](editions/README.md), [self-repeal candidates](repeals/README.md) and [date expressions](starts/README.md) use the [pinned OALC mirror](whole/README.md#provenance-and-rights). We generated offsets, hashes and conditional rule representations. The sources do not endorse those interpretations.

## Current sources and original commencement notices

The [current Act capture](current/README.md) uses Federal Register metadata and EPUBs, © Commonwealth of Australia, Office of Parliamentary Counsel, under the source-specific reuse terms linked above. The repository contains factual selectors, source URLs, member hashes, byte counts, model code and verification receipts. The generated full XHTML and image-bearing Lean modules remain local. Source-specific exceptions still apply to the captured content.

The [NSW inventory comparison](nsw_inventory/README.md) uses the NSW Digital Twin catalogue and the independent Cut The Red Tape department inventories. The external inventory is attributed as a discovery source. Its membership is not evidence that an instrument currently operates. The [provision profiles](provisions/README.md) derive explicit scope annotations from NSW Parliamentary Counsel histories and proclamations, with primary URLs, short source passages and capture hashes.

The [original notices](appointments/README.md) use NSW Government Gazettes preserved by the National Library of Australia's Trove, NSW legislation publications, and identified copies hosted by FAO and the Law Society of NSW. The package records each host and source identity separately. It includes selected notice text and documented OCR corrections, not the source page images or full PDF files. No host or publisher has reviewed or endorsed the resulting legal model.
