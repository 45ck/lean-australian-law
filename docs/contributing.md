# Reproduce checks and contribute a model

Start by identifying the claim that could fail. A useful contribution names the source, the intended rule, the cases it supports and an example that would expose an incorrect implementation.

## Set up a checkout

Use Git, Python 3.11 or later, Make and the repository's pinned Lean 4.35.0 toolchain. Clone with both Git submodules, or run `git submodule update --init` in an existing checkout. Python model checks use the standard library. Some optional source replays need separate dependencies and source caches; follow the relevant package README.

```sh
make verify
make docs-check
```

The first command runs the integrated code verification. The second checks documentation links, SVG/source fingerprints and the documented CLI examples. It is a named documentation target so a contributor can run it without rebuilding source volumes.

## Add a legal model

1. **Identify the source.** Record jurisdiction, instrument, edition, provision, source URL, retrieval or observation date and relevant file/span hashes. Keep original and amending enactments distinct.
2. **State the interpretation.** Record the input facts, time dimensions, exceptions and rules that remain outside the model. A failed source retrieval stays an access limitation.
3. **Name the output.** Define whether the model returns a date, an event state, evidence support, an issue disposition or something else. Do not call every negative output “invalid law”.
4. **Implement the smallest useful model.** Keep unsupported and missing inputs explicit. Preserve source-specific labels where the statute uses them. Record manual translation decisions.
5. **Choose a failure control.** For critical behaviour, run a named test against the defect and show the expected failure. Run the same test against the fix. The [provision regressions](../provisions/regression.json) show the pattern.
6. **Check implementation and assumptions separately.** Compare independent program formulations where useful, audit theorem dependencies and run the supported source replay. Agreement can still share an incorrect legal assumption.
7. **Update the evidence and documentation.** Link the source, commands, result, model scope and unresolved questions. Do not add professional review votes without an actual reviewer assessment.

Do not replace the full source text with a summary while claiming byte preservation. If a model is based on an excerpt, record the excerpt's boundary and why it suffices for the stated claim. The single-date parser requires a complete captured original-legislation block. [Boundary example](../provisions/README.md)

## Reproduce a source build

Bulk sources are not included in Git. The [reference](reference.md) links the exact preparation instructions and cache requirements. The current asset importer can fetch the pinned EPUB selection without asking the Register which version is current today. A new live observation is a different dataset and may require a new receipt.

```sh
make archive-rules BOOKS=local/books
make current-sources
make current-objects
```

These commands need the indicated historical archive and populated source caches. They are not part of a minimal checkout demonstration. Do not use `--record` merely to make a mismatch disappear. Inspect whether the source, selection, code or expected result changed, and retain the earlier evidence.

## Edit a figure

The architecture and activity diagrams use editable Graphviz DOT. The two model figures use Python and matplotlib. SVGs include text, titles and descriptions; the PDF contains vector pages. The [figure guide](figures/README.md) lists dependencies and commands.

```sh
make figures
make docs-check
```

The renderer binds the outputs to the source files and relevant model inputs. A changed input requires regeneration and visual review. Check at normal README width and in the PDF: labels must fit, arrows must remain clear, and a proposed component must retain its proposed label. The SVG checks do not establish WCAG conformance or replace visual inspection.

## Keep the evidence reproducible

Commit compact source selectors, hashes, model inputs, code, editable diagrams and receipts. Preserve upstream histories through their pinned submodules. The unresolved-licence upstream remains externally linked; follow [THIRD_PARTY.md](../THIRD_PARTY.md) before importing source material.

Keep old verification runs identified by their revision. Update the current summary when an executable result changes, and link the earlier record to its earlier commit. A count of tests, source records or declarations must retain its unit and scope. The [coverage reference](coverage.md) explains the project's measurement vocabulary.
