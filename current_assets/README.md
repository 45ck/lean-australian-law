# Binary EPUB images in Lean

This importer preserves the recorded EPUB image bytes as **`BinaryAssets.Asset`** values. The asset type is separate from the law-text `Document` type. Each asset contains its title ID, register ID, document selectors, exact member path, MIME type, byte count, SHA-256 and an explicitly tagged base64 payload.

The source relation retains `uniqueTypeNumber`, `volumeNumber` and `rectificationVersionNumber`. An image from another volume, rectification, edition or member path fails comparison, even if its bytes happen to match.

The [type](CapturedAsset.lean), [generator and verifier](pack.py) and [compiled-value reader](ImportAssets.lean) are editable source files. Source images are represented by base64 because arbitrary binary bytes are not UTF-8 text. The reader exports the values stored in compiled Lean modules. Python then decodes the exported payloads and compares their lengths, hashes and every byte with the original ZIP members. Expected image payloads are not supplied to the Lean importer.

## Verified capture

The final run passed on Linux x86-64 with Lean 4.35.0. The [build evidence](proof.json) pins the capture, generated source manifest, asset type, importer and toolchain.

| Check | Verified result |
| --- | ---: |
| Act editions | 448 |
| Captured EPUBs | 448 |
| Image member values | 1,788 |
| Decoded image bytes | 16,970,894 |
| Compiled and imported modules | 12 |
| Largest source module | 2,096,923 bytes |
| Source-module bound | 2,097,152 bytes |

Every imported value matched its original member bytes and exact source identity. Repeated image content retains each separate source occurrence. The run establishes preservation for these captured inputs.

## Build and check

Run from the repository root with Python 3.11 or later and the project's Lean 4.35.0 toolchain on `PATH`. The pinned [`current` capture](../current/capture.json) must be complete and agree with `current.acquire.selection()`.

```sh
python3 -m current_assets.pack current/.cache current_assets/.cache/build --compile
python3 -m current_assets.red_green
python3 -m unittest current_assets.test_assets -v
```

The first command checks the committed [build evidence](proof.json). To record a deliberately reviewed new capture, append `--record`. The acquisition reader runs once per build. The capture fingerprint is checked before and after that read. ZIP hashes, the full member table and declared-image lists are rechecked before generation.

To reconstruct missing ZIPs in a separate cache, use the exact document selectors in the committed receipt. This does not query which edition is current on the download day.

```sh
python3 -m current_assets.pack current_assets/.cache/epubs current_assets/.cache/build --fetch --compile
```

The download helper from `current.acquire` checks each container and length. This importer also requires the captured ZIP hash. Later HTTP dates do not replace the original observation date. A changed or unavailable source file stops the rebuild.

Generated Lean source, objects, the per-image index and object hashes stay in the chosen build directory. The default source-module bound is 2 MiB, including the module wrapper. Compilation and import are serial. If one image cannot fit, generation stops; `--module-bytes` can set a larger explicit bound. The [build evidence](proof.json) records the chosen bound and the largest generated module.

## Failure checks

The [12-test suite](test_assets.py) covers dropped, changed, duplicated and extra images; wrong source IDs; wrong document identity; changed ZIPs; dropped image receipt entries; explicit and canonical encoding; duplicate JSON fields; and bounded generation.

Three isolated versions of the verifier have the count, byte and identity guards removed in turn. Their named tests must fail because an expected rejection did not occur. The unchanged verifier must then pass all 12 tests. [Test evidence](tests.json) pins the source files used by those runs. Run `python3 -m current_assets.red_green --record` only after reviewing an intended implementation change.

## Scope

This check preserves every image member named in each captured OPF manifest and image receipt. It also preserves the exact link back to the original EPUB document and member. XHTML remains in the separate current-text build, including its image references and alternative text. Other asset classes, such as CSS and fonts, remain covered by the EPUB member receipts rather than this image importer.

Lean checks the typed asset declarations. The compiled-value comparison tests byte identity. Neither operation proves that an image renders correctly, that its alternative text is complete, that a formula has been interpreted correctly, or that a legal rule is valid or applicable. No OCR or visual interpretation is performed.

Source image metadata and bytes originate from the Australian Government Federal Register of Legislation. The source URLs and attribution remain in the [`current` capture receipts](../current/acts/). This folder distributes the importer and its evidence. Generated image payloads remain in the chosen local build directory.
