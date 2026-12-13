# Read the historical legislation in Lean

The kernel checked **34,359 complete extracted text records** as individual values of [Document](../LexAustralis/Library.lean) using Lean 4.35.0. A record carries a jurisdiction, class, source version ID and UTF-8 text. A definition stores the words. A theorem about an obligation requires a separate interpretation of those words. See [substitution and savings](../transitions/README.md) for examples of that additional work.

| Historical selection | Primary | Secondary | Total | UTF-8 body bytes |
| --- | ---: | ---: | ---: | ---: |
| Commonwealth | 4,661 | 27,482 | 32,143 | 733,772,426 |
| New South Wales | 1,418 | 798 | 2,216 | 217,277,926 |
| Total | 6,079 | 28,280 | 34,359 | 951,050,352 |

The selection excludes 213 Norfolk Island records, judicial decisions and other jurisdictions. Counts refer to the chosen mirror. A missing row says nothing about repeal. Extraction can lose notes, tables, maps, formatting and diagrams. A version identifier can include the collection day. See the [70 PDF exceptions](../dates/README.md) and the [separate 124 NSW sources](SUPPLEMENT.md).

## Rebuild from source

Use Python 3.11 or later, curl, the pinned Lean toolchain and several GB of free disk. Run these commands at the repository root. The first extraction downloads four pinned Parquet files. Later extractions can omit the fetch flag. Only use source records on terms that permit your proposed use.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install pyarrow==20.0.0
.venv/bin/python -m whole.pack local/books --fetch
make archive
python3 -m whole.library local/books --find 'Acts Interpretation Act 1901'
python3 -m whole.library local/books --emit local/one --id federal_register_of_legislation:C2024C00838
lake env lean local/one/V00000.lean
```

[The packer](pack.py) verifies each input length and digest, requires a unique version ID, checks the jurisdiction, class and source, and compares every NSW ID with the historical inventory. The index gives a title, offset, length and body digest for every record. The [archive receipt](books.json) binds that index and the 952,865,372 framed bytes. The [compiled catalogue](../LexAustralis/Catalogue.lean) contains nine pages of keys, classes and lengths. It contains no legislative bodies.

[Books.lean](../Books.lean) rejects missing, extra or reordered editions, invalid source identifiers, invalid sizes and malformed UTF-8. The kernel run attempts an incorrect type on the first record and requires rejection. It builds a closed definition named by its byte offset for each document, checks the declaration in a base environment with trust level zero, reads it back and discards that extended environment. Records cannot depend on previously checked records. [Python](library.py) verifies the exact counts, byte length and SHA-256 of the re-emitted archive. Digest comparison also catches a same-length change to a body. Run the Python entry point for the integrity check. The Lean reader alone does not verify the digest.

## Generate ordinary Lean sources

```sh
python3 -m whole.library local/books --emit local/Volumes
lake env python3 -m whole.compile local/Volumes local/objects --jobs 1
```

Both steps completed for all [245 modules](modules.json) on 14 December 2026. Use one worker to reduce memory pressure. After compilation, run the import check with the same directories.

```sh
lake env python3 -m whole.objects local/books local/Volumes local/objects
```

For a full rebuild, run `make rebuild-objects` from the repository root. The [importer](../ObjectCheck.lean) opens the generated objects, verifies the module of origin, reads all 34,359 definitions and reconstructs the framed archive. The [reader](objects.py) checks the manifest, every source hash, the recorded edition order and declaration addresses. The reconstructed [digest](objects.json) and byte length must match the packed input. The object fingerprints stay with the local build.

The successful full compilation took 449.9 seconds in the original workspace. Earlier parallel compilation had exceeded memory. Imports with batches of 40 and 28 reproduced all 952,865,372 bytes. A later 20-module replay was interrupted. The new default starts with eight modules and splits a group after a SIGKILL, discarding all partial bytes from that attempt. It propagates other failures and stops if a single module cannot be read. An eight-module replay split one interrupted batch and reproduced the full digest. Time and memory vary by machine.

## Locate possible amendment and timing provisions

```sh
python3 -m whole.locate local/books
python3 -m whole.locate local/books --id federal_register_of_legislation:C2024C00838
```

The [scanner](locate.py) checked every edition against six lists of English terms. [Results](locations.json) record occurrence counts, distinct records with matches per category and a digest of the ordered spans. The transition group covers 5,874 Commonwealth and 1,282 NSW records, with 72,073 occurrences in total. The narrower retrospectivity group covers 274 and 32 records. Groups overlap.

The second command gives category, matched word in lower case, inclusive start and exclusive end. Offsets count UTF-8 bytes within that edition. The search uses ASCII case folding and ASCII identifier boundaries. A heading, a financial saving and an operative saving can all match. A clause can preserve rights without using any listed term. Use the result to find text for reading, never to determine a party's rights. The [bill scanner](../register/OPERATIONS.md) uses different patterns and character positions within pages.

## Provenance and rights

The four [pinned inputs](inputs.json) come from Emm9625's [OALC-subsets](https://huggingface.co/datasets/Emm9625/OALC-subsets/tree/06e1a2bb95d54ab3445eefa4e6f2661dedad2fad), a mirror of Isaacus and Umar Butler's [Open Australian Legal Corpus](https://doi.org/10.57967/hf/2833). See the [source licence](https://huggingface.co/datasets/isaacus/open-australian-legal-corpus/blob/ef45e3fec41a960919a31149eee6dab9aa39f725/LICENCE.md), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) and [third-party notices](../THIRD_PARTY.md). We selected two jurisdictions, compacted identifiers, computed hashes and generated typed records locally. The mirror is one source of extracts. Its digest does not establish the accuracy or current status of the material.

Commonwealth legislation © Commonwealth of Australia, [Federal Register of Legislation](https://www.legislation.gov.au/). NSW legislation © State of New South Wales. Sourced from the New South Wales Legislation website at 10 March 2025. For the latest information on New South Wales Government legislation please go to [https://www.legislation.nsw.gov.au](https://www.legislation.nsw.gov.au).
